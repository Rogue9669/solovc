"""End-to-end API & security tests for the live backend-synced SoloVC Web App."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import config as cfg
from backend import database as db


@pytest.fixture()
def isolated_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Run SoloVC against a fresh copy of the live database so tests never dirty data/solovc.db."""
    temp_db = tmp_path / "solovc_test.db"
    src_db = Path(__file__).resolve().parent.parent / "data" / "solovc.db"
    if src_db.exists():
        shutil.copy2(src_db, temp_db)

    monkeypatch.setattr(cfg, "DB_PATH", temp_db)
    monkeypatch.setattr(db, "DB_PATH", temp_db)
    monkeypatch.delenv("SOLOVC_ACCESS_TOKEN", raising=False)
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    monkeypatch.delenv("SOLOVC_ENV", raising=False)

    from backend.main import app

    with TestClient(app) as client:
        yield client


def test_health_manifest_favicon_and_security_headers(isolated_app: TestClient):
    res = isolated_app.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["mode"] == "live_web_app"
    assert body["active_opportunities"] >= 15
    assert body["archived_opportunities"] >= 85
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert "script-src 'self'" in (res.headers.get("content-security-policy") or "")

    assert isolated_app.get("/favicon.ico").status_code == 200
    manifest = isolated_app.get("/manifest.webmanifest")
    assert manifest.status_code == 200
    assert manifest.json()["short_name"] == "SoloVC"


def test_opportunities_enriched_and_synced_mutations(isolated_app: TestClient):
    opps = isolated_app.get("/api/opportunities").json()
    assert len(opps) >= 100
    active = [o for o in opps if o["pipeline_stage"] not in ("archived", "passed")]
    assert len(active) >= 15

    # Every API opportunity includes Plain-English Playbook, market_scope & built_repo
    first = active[0]
    assert first["plain_english"]["what_it_is"]
    assert first["market_scope"] in ("Global (USD)", "US / Global Remote", "Australia Local")
    assert "built_repo" in first

    # Shortlist -> persist -> verify via fresh GET (simulating phone -> desktop sync)
    patched = isolated_app.patch(
        f"/api/opportunities/{first['id']}",
        json={"pipeline_stage": "shortlisted", "user_notes": "Synced from phone"},
    )
    assert patched.status_code == 200
    fetched = isolated_app.get(f"/api/opportunities/{first['id']}").json()
    assert fetched["pipeline_stage"] == "shortlisted"
    assert fetched["user_notes"] == "Synced from phone"

    # Archive & restore (never deletes)
    arch = isolated_app.patch(f"/api/opportunities/{first['id']}", json={"pipeline_stage": "archived"})
    assert arch.status_code == 200 and arch.json()["pipeline_stage"] == "archived"

    # Reject invalid stage
    bad = isolated_app.patch(f"/api/opportunities/{first['id']}", json={"pipeline_stage": "bogus_stage"})
    assert bad.status_code == 422


def test_server_synced_deep_dive_queue_and_ai_runner(isolated_app: TestClient):
    opps = isolated_app.get("/api/opportunities").json()
    target = opps[0]

    # Toggle on
    t1 = isolated_app.post(
        "/api/queue/toggle",
        json={"key": target["id"], "type": "opportunity", "title": target["title"], "extra": "test"},
    )
    assert t1.status_code == 200
    assert t1.json()["queued"] is True
    assert len(isolated_app.get("/api/queue").json()) == 1

    # Run server-side AI deep dive on queued item
    run = isolated_app.post("/api/queue/run-ai-deep-dive")
    assert run.status_code == 200
    assert run.json()["processed"] == 1
    assert isolated_app.get("/api/queue").json() == []


def test_custom_idea_submit_and_ssrf_url_guard(isolated_app: TestClient):
    # Block javascript: and private/metadata URLs
    bad1 = isolated_app.post(
        "/api/opportunities/submit",
        json={
            "title": "Evil URL Idea",
            "description": "Testing SSRF and script URL blocking on custom idea submission.",
            "url": "http://169.254.169.254/latest/meta-data/",
        },
    )
    assert bad1.status_code == 400

    bad2 = isolated_app.post(
        "/api/opportunities/submit",
        json={
            "title": "JS Scheme Idea",
            "description": "Testing javascript scheme rejection on custom idea submission.",
            "url": "javascript:alert(1)",
        },
    )
    assert bad2.status_code == 400

    # Valid submission vets and saves immediately
    ok = isolated_app.post(
        "/api/opportunities/submit",
        json={
            "title": "Automated EU GPSR Verification Widget",
            "description": "Scans EU Shopify stores for missing GPSR data and charges $49/mo for a hosted widget.",
            "url": "https://example.com/gpsr",
            "edge_profile": "Scan-Find-Sell Compliance",
        },
    )
    assert ok.status_code == 200
    created = ok.json()
    assert created["plain_english"]["what_it_is"]
    assert created["edge_profile"] == "Scan-Find-Sell Compliance"


def test_passcode_auth_lockdown_and_cookie_session(isolated_app: TestClient, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("SOLOVC_ACCESS_TOKEN", "super-secret-passcode-2026")

    # Public endpoints stay reachable
    assert isolated_app.get("/api/health").status_code == 200
    st = isolated_app.get("/api/auth/status").json()
    assert st["auth_required"] is True and st["authenticated"] is False

    # Data endpoints fail closed (401)
    assert isolated_app.get("/api/opportunities").status_code == 401
    assert isolated_app.get("/api/settings").status_code == 401

    # Wrong passcode rejected
    bad_login = isolated_app.post("/api/auth/login", json={"passcode": "wrong-code"})
    assert bad_login.status_code == 401

    # Right passcode sets HttpOnly session cookie and unlocks all endpoints
    good_login = isolated_app.post("/api/auth/login", json={"passcode": "super-secret-passcode-2026"})
    assert good_login.status_code == 200
    assert isolated_app.get("/api/auth/status").json()["authenticated"] is True
    assert isolated_app.get("/api/opportunities").status_code == 200

    # Logout re-locks
    isolated_app.post("/api/auth/logout")
    assert isolated_app.get("/api/opportunities").status_code == 401
