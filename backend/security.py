"""Security, optional passcode session auth, SSRF guard, and response headers for SoloVC Web App."""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import os
import secrets
import socket
import time
from collections import defaultdict, deque
from typing import Callable
from urllib.parse import urlparse

from fastapi import HTTPException, Request, Response

SESSION_COOKIE_NAME = "solovc_session"
SESSION_TTL_SECONDS = 60 * 60 * 24 * 30  # 30 days for convenient mobile/desktop use
_DEV_FALLBACK_SIGNING_KEY = secrets.token_hex(32)


def is_production() -> bool:
    env = (os.getenv("ENVIRONMENT") or os.getenv("SOLOVC_ENV") or "").strip().lower()
    return env in {"prod", "production"}


def get_access_token() -> str:
    return (os.getenv("SOLOVC_ACCESS_TOKEN") or "").strip()


def auth_is_required() -> bool:
    return bool(get_access_token()) or is_production()


def _signing_key() -> bytes:
    configured = (os.getenv("SOLOVC_SESSION_SECRET") or get_access_token() or "").strip()
    if configured:
        return hashlib.sha256(f"solovc-session-v1:{configured}".encode("utf-8")).digest()
    return _DEV_FALLBACK_SIGNING_KEY.encode("utf-8")


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def create_session_cookie_value() -> str:
    issued_at = str(int(time.time()))
    nonce = secrets.token_hex(12)
    payload = f"{issued_at}.{nonce}"
    sig = hmac.new(_signing_key(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_session_cookie_value(raw: str | None) -> bool:
    if not raw:
        return False
    parts = raw.split(".")
    if len(parts) != 3:
        return False
    issued_str, nonce, provided_sig = parts
    if not issued_str.isdigit() or len(nonce) < 8:
        return False
    age = int(time.time()) - int(issued_str)
    if age < -60 or age > SESSION_TTL_SECONDS:
        return False
    expected = hmac.new(
        _signing_key(), f"{issued_str}.{nonce}".encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return constant_time_equals(provided_sig, expected)


class LoginRateLimiter:
    """In-memory sliding-window brute-force limiter with bounded key eviction."""

    def __init__(self, max_attempts: int = 10, window_seconds: int = 300, max_keys: int = 2000) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self._failures: dict[str, deque[float]] = defaultdict(deque)

    def _prune(self, key: str, now: float) -> None:
        q = self._failures.get(key)
        if not q:
            return
        cutoff = now - self.window_seconds
        while q and q[0] < cutoff:
            q.popleft()
        if not q:
            self._failures.pop(key, None)

    def check_allowed(self, key: str) -> None:
        now = time.monotonic()
        self._prune(key, now)
        q = self._failures.get(key)
        if q and len(q) >= self.max_attempts:
            raise HTTPException(
                status_code=429,
                detail="Too many failed login attempts. Please wait 5 minutes and try again.",
                headers={"Retry-After": str(self.window_seconds)},
            )

    def record_failure(self, key: str) -> None:
        now = time.monotonic()
        if len(self._failures) >= self.max_keys:
            oldest = next(iter(self._failures))
            self._failures.pop(oldest, None)
        self._prune(key, now)
        self._failures[key].append(now)

    def clear(self, key: str) -> None:
        self._failures.pop(key, None)


login_limiter = LoginRateLimiter()


def client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()[:64]
    return (request.client.host if request.client else "unknown")[:64]


def is_request_authenticated(request: Request) -> bool:
    if not auth_is_required():
        return True
    token = get_access_token()
    if not token:
        # Fail closed in production when SOLOVC_ACCESS_TOKEN is unset
        return False

    # 1. Cookie session
    if verify_session_cookie_value(request.cookies.get(SESSION_COOKIE_NAME)):
        return True

    # 2. Header token (X-SoloVC-Token or Authorization: Bearer ...)
    header_tok = (request.headers.get("x-solovc-token") or "").strip()
    if not header_tok:
        auth = (request.headers.get("authorization") or "").strip()
        if auth.lower().startswith("bearer "):
            header_tok = auth[7:].strip()
    if header_tok and constant_time_equals(header_tok, token):
        return True
    return False


def require_auth(request: Request) -> None:
    if not auth_is_required():
        return
    if not get_access_token():
        raise HTTPException(
            status_code=503,
            detail="Server misconfigured: SOLOVC_ACCESS_TOKEN must be set in production.",
        )
    if not is_request_authenticated(request):
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Sign in with your SoloVC passcode.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def validate_public_url(url: str | None) -> str | None:
    """Reject javascript:/file:/internal/private URLs on user submissions."""
    if url is None:
        return None
    cleaned = url.strip()
    if not cleaned:
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
    if not parsed.hostname or parsed.username or parsed.password:
        raise HTTPException(status_code=400, detail="Invalid URL host or embedded credentials")
    host = parsed.hostname.lower().strip("[]")
    if host in {"localhost", "metadata.google.internal"} or host.endswith((".local", ".internal")):
        raise HTTPException(status_code=400, detail="Private/local URLs are not permitted")
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global:
            raise HTTPException(status_code=400, detail="Non-public IP URLs are not permitted")
    except ValueError:
        # Hostname — ensure it isn't a numeric/octal IP bypass
        try:
            infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
            for info in infos:
                addr = ipaddress.ip_address(info[4][0])
                if not addr.is_global:
                    raise HTTPException(status_code=400, detail="URL resolves to a private IP")
        except socket.gaierror:
            # Offline/sandbox DNS is fine for saving a bookmark URL as long as host is syntactically public
            pass
    return cleaned


def apply_security_headers(response: Response, request: Request) -> Response:
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com data:; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'",
    )
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "private, no-store"
    return response


def get_allowed_origins() -> list[str]:
    raw = (os.getenv("SOLOVC_ALLOWED_ORIGINS") or "").strip()
    if raw:
        origins = [o.strip() for o in raw.split(",") if o.strip()]
        if is_production() and "*" in origins:
            return []
        return origins
    return [] if is_production() else ["http://localhost:8000", "http://127.0.0.1:8000"]
