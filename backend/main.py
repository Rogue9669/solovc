"""SoloVC Full-Stack Live Web App — FastAPI Backend, Shared DB Sync, Auth & PWA Server."""

from __future__ import annotations

import json
import re
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.config import ROOT_DIR
from backend.database import (
    archive_active_opportunities,
    clear_deep_dive_queue,
    delete_opportunity,
    get_all_settings,
    get_dashboard_stats,
    get_opportunity,
    get_signal,
    init_db,
    list_deep_dive_queue,
    list_opportunities,
    list_scrape_runs,
    list_signals,
    mark_signal_status,
    remove_deep_dive_queue_key,
    save_opportunity,
    toggle_deep_dive_queue,
    update_opportunity_fields,
    update_settings,
)
from backend.scheduler import (
    get_scheduler_status,
    start_scheduler,
    stop_scheduler,
    sync_scheduler_from_settings,
)
from backend.scrapers.last30days import is_last30days_installed
from backend.scrapers.orchestrator import get_scout_runtime_status, run_scout_pipeline
from backend.security import (
    SESSION_COOKIE_NAME,
    SESSION_TTL_SECONDS,
    apply_security_headers,
    auth_is_required,
    client_ip,
    constant_time_equals,
    create_session_cookie_value,
    get_access_token,
    get_allowed_origins,
    is_production,
    is_request_authenticated,
    login_limiter,
    require_auth,
    validate_public_url,
)
from backend.vetting.engine import vet_opportunity
from backend.vetting.plain_english import (
    build_plain_english_guide,
    classify_market_scope,
    get_built_repo_label,
)
from backend.vetting.rubric import render_memo_markdown
from backend.vetting.seed_portfolio import seed_initial_portfolio_if_empty

FRONTEND_DIR = ROOT_DIR / "frontend"
VALID_STAGES = {"inbox", "shortlisted", "diligence", "building", "passed", "archived"}

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
    "<rect width='32' height='32' rx='6' fill='#182C46'/>"
    "<text x='50%' y='55%' dominant-baseline='middle' text-anchor='middle' "
    "fill='white' font-family='Georgia,serif' font-size='15' font-weight='600'>SV</text>"
    "</svg>"
)


def _enrich_opportunity(opp: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(opp)
    enriched["plain_english"] = build_plain_english_guide(enriched)
    enriched["market_scope"] = classify_market_scope(enriched)
    enriched["built_repo"] = get_built_repo_label(enriched.get("title", ""))
    return enriched


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    seed_initial_portfolio_if_empty()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="SoloVC — Live Synced Deal Sourcing & VC Committee Web App",
    version="2.0.0",
    lifespan=lifespan,
    docs_url=None if is_production() else "/docs",
    redoc_url=None if is_production() else "/redoc",
    openapi_url=None if is_production() else "/openapi.json",
)

allowed_origins = get_allowed_origins()
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "Authorization", "X-SoloVC-Token"],
    )


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    return apply_security_headers(response, request)


# ---- Request Schemas ----
class LoginRequest(BaseModel):
    passcode: str = Field(..., min_length=1, max_length=256)


class SubmitIdeaRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=180)
    description: str = Field(..., min_length=10, max_length=6000)
    url: str | None = None
    edge_profile: str | None = Field(default=None, max_length=80)


class UpdateOpportunityRequest(BaseModel):
    pipeline_stage: Literal["inbox", "shortlisted", "diligence", "building", "passed", "archived"] | None = None
    user_notes: str | None = Field(default=None, max_length=10000)
    checklist: list[dict[str, Any]] | None = None


class ArchiveActiveRequest(BaseModel):
    include_shortlisted: bool = False


class QueueToggleRequest(BaseModel):
    key: str = Field(..., min_length=1, max_length=120)
    type: Literal["opportunity", "signal"] = "opportunity"
    title: str = Field(..., min_length=1, max_length=300)
    extra: str = Field(default="", max_length=400)


class RunScoutRequest(BaseModel):
    auto_vet_limit: int | None = Field(default=None, ge=0, le=10)
    async_mode: bool = False


class SettingsUpdateRequest(BaseModel):
    scheduler_enabled: bool | None = None
    scheduler_interval_hours: int | None = Field(default=None, ge=1, le=168)
    auto_vet_top_n: int | None = Field(default=None, ge=0, le=10)
    llm_provider: Literal["local", "gemini", "openai", "anthropic", "ollama"] | None = None
    llm_model: str | None = Field(default=None, max_length=120)
    llm_api_key: str | None = Field(default=None, max_length=300)
    ollama_base_url: str | None = Field(default=None, max_length=300)
    sources: dict[str, bool] | None = None
    custom_queries: list[str] | None = None
    subreddits: list[str] | None = None


# ---- Public Health, PWA & Auth ----
@app.get("/api/health")
async def api_health() -> dict[str, Any]:
    stats = get_dashboard_stats()
    sched = get_scheduler_status()
    return {
        "status": "ok",
        "version": "2.0.0",
        "mode": "live_web_app",
        "auth_required": auth_is_required(),
        "total_opportunities": stats["total_opportunities"],
        "active_opportunities": stats["active_count"],
        "archived_opportunities": stats["archived_count"],
        "scheduler_enabled": sched.get("enabled", False),
    }


@app.get("/api/auth/status")
async def api_auth_status(request: Request) -> dict[str, Any]:
    required = auth_is_required()
    authenticated = is_request_authenticated(request)
    return {
        "auth_required": required,
        "authenticated": authenticated,
        "misconfigured": required and not bool(get_access_token()),
    }


@app.post("/api/auth/login")
async def api_auth_login(req: LoginRequest, request: Request, response: Response) -> dict[str, Any]:
    if not auth_is_required():
        return {"authenticated": True, "auth_required": False}
    expected = get_access_token()
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="SOLOVC_ACCESS_TOKEN is not configured on the server.",
        )
    ip = client_ip(request)
    login_limiter.check_allowed(ip)
    if not constant_time_equals(req.passcode.strip(), expected):
        login_limiter.record_failure(ip)
        raise HTTPException(status_code=401, detail="Invalid passcode.")
    login_limiter.clear(ip)
    cookie_val = create_session_cookie_value()
    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=cookie_val,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        samesite="lax",
        secure=is_https or is_production(),
        path="/",
    )
    return {"authenticated": True, "auth_required": True}


@app.post("/api/auth/logout")
async def api_auth_logout(response: Response) -> dict[str, Any]:
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"authenticated": False}


# ---- Overview ----
@app.get("/api/overview", dependencies=[Depends(require_auth)])
async def api_overview() -> dict[str, Any]:
    stats = get_dashboard_stats()
    sched = get_scheduler_status()
    runtime = get_scout_runtime_status()
    settings = get_all_settings()
    return {
        "stats": stats,
        "scheduler": sched,
        "runtime": runtime,
        "queue": list_deep_dive_queue(),
        "last30days_installed": is_last30days_installed(),
        "llm_provider": settings.get("llm_provider", "local"),
        "llm_model": settings.get("llm_model", ""),
        "llm_configured": bool(
            settings.get("llm_provider") == "ollama"
            or (settings.get("llm_provider") in ("openai", "anthropic", "gemini") and settings.get("llm_api_key"))
        ),
    }


# ---- Opportunities & VC Memos ----
@app.get("/api/opportunities", dependencies=[Depends(require_auth)])
async def api_list_opportunities(
    sort_by: str = Query(default="velocity"),
    scale_tier: str | None = Query(default=None),
    verdict: str | None = Query(default=None),
    stage: str | None = Query(default=None),
    search: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    opps = list_opportunities(
        sort_by=sort_by,
        scale_tier=scale_tier,
        verdict=verdict,
        stage=stage,
        search=search,
    )
    return [_enrich_opportunity(o) for o in opps]


@app.get("/api/opportunities/{opp_id}", dependencies=[Depends(require_auth)])
async def api_get_opportunity(opp_id: str) -> dict[str, Any]:
    opp = get_opportunity(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return _enrich_opportunity(opp)


@app.post("/api/opportunities/submit", dependencies=[Depends(require_auth)])
async def api_submit_idea(req: SubmitIdeaRequest) -> dict[str, Any]:
    safe_url = validate_public_url(req.url)
    signals = []
    if safe_url:
        signals.append(
            {
                "id": "user_url",
                "source": "manual_submission",
                "title": req.title,
                "url": safe_url,
                "pain_score": 85.0,
            }
        )
    opp_data = await vet_opportunity(
        idea_text=f"{req.title}\n\n{req.description}" + (f"\nReference URL: {safe_url}" if safe_url else ""),
        title_hint=req.title,
        source_signals=signals,
    )
    if req.edge_profile:
        opp_data["edge_profile"] = req.edge_profile
    opp_data["pipeline_stage"] = "inbox"
    return _enrich_opportunity(save_opportunity(opp_data))


@app.post("/api/opportunities/archive-active", dependencies=[Depends(require_auth)])
async def api_archive_active(req: ArchiveActiveRequest) -> dict[str, Any]:
    archived = archive_active_opportunities(include_shortlisted=req.include_shortlisted)
    return {"archived_count": archived, "stats": get_dashboard_stats()}


@app.patch("/api/opportunities/{opp_id}", dependencies=[Depends(require_auth)])
async def api_update_opportunity(opp_id: str, req: UpdateOpportunityRequest) -> dict[str, Any]:
    if req.pipeline_stage is not None and req.pipeline_stage not in VALID_STAGES:
        raise HTTPException(status_code=400, detail="Invalid pipeline_stage")
    updated = update_opportunity_fields(
        opp_id,
        pipeline_stage=req.pipeline_stage,
        user_notes=req.user_notes,
        checklist=req.checklist,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return _enrich_opportunity(updated)


@app.post("/api/opportunities/{opp_id}/revet", dependencies=[Depends(require_auth)])
async def api_revet_opportunity(opp_id: str) -> dict[str, Any]:
    existing = get_opportunity(opp_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    memo_summary = existing.get("memo", {}).get("executive_summary", "")
    opp_data = await vet_opportunity(
        idea_text=f"{existing['title']}\n{existing['tagline']}\n\n{memo_summary}",
        title_hint=existing["title"],
        source_signals=existing.get("source_signals", []),
    )
    opp_data["id"] = existing["id"]
    opp_data["slug"] = existing["slug"]
    opp_data["pipeline_stage"] = existing["pipeline_stage"]
    opp_data["user_notes"] = existing["user_notes"]
    opp_data["edge_profile"] = existing.get("edge_profile", opp_data.get("edge_profile", "B2B & Compliance"))
    opp_data["diligence_depth"] = "deep_vc"
    return _enrich_opportunity(save_opportunity(opp_data))


@app.delete("/api/opportunities/{opp_id}", dependencies=[Depends(require_auth)])
async def api_delete_opportunity(opp_id: str) -> dict[str, Any]:
    ok = delete_opportunity(opp_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return {"deleted": True, "id": opp_id}


@app.get("/api/opportunities/{opp_id}/export.md", response_class=PlainTextResponse, dependencies=[Depends(require_auth)])
async def api_export_opportunity_md(opp_id: str) -> PlainTextResponse:
    opp = get_opportunity(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    enriched = _enrich_opportunity(opp)
    md = render_memo_markdown(enriched)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "-", str(enriched.get("slug") or opp_id))[:80]
    return PlainTextResponse(
        content=md,
        headers={"Content-Disposition": f'attachment; filename="{safe_name}-vc-memo.md"'},
    )


# ---- Server-Synced Deep-Dive Queue ----
@app.get("/api/queue", dependencies=[Depends(require_auth)])
async def api_get_queue() -> list[dict[str, Any]]:
    return list_deep_dive_queue()


@app.post("/api/queue/toggle", dependencies=[Depends(require_auth)])
async def api_toggle_queue(req: QueueToggleRequest) -> dict[str, Any]:
    queued, items = toggle_deep_dive_queue(
        key=req.key,
        item_type=req.type,
        title=req.title,
        extra=req.extra,
    )
    return {"queued": queued, "items": items}


@app.delete("/api/queue", dependencies=[Depends(require_auth)])
async def api_clear_queue() -> dict[str, Any]:
    cleared = clear_deep_dive_queue()
    return {"cleared": cleared, "items": []}


@app.post("/api/queue/run-ai-deep-dive", dependencies=[Depends(require_auth)])
async def api_run_queue_ai_deep_dive() -> dict[str, Any]:
    """Run server-side VC deep-dive re-vetting across all queued opportunities & signals."""
    items = list_deep_dive_queue()
    if not items:
        return {"processed": 0, "results": [], "items": []}
    results: list[dict[str, Any]] = []
    for item in items[:5]:  # Cap per click to keep latency snappy
        key = item["key"]
        item_type = item["type"]
        if item_type == "signal":
            sig = get_signal(key)
            if sig:
                opp_data = await vet_opportunity(
                    idea_text=f"{sig['title']}\n\n{sig['snippet']}\nURL: {sig['url']}",
                    title_hint=sig["title"],
                    source_signals=[
                        {
                            "id": sig["id"],
                            "source": sig["source"],
                            "title": sig["title"],
                            "url": sig["url"],
                            "pain_score": sig["pain_score"],
                        }
                    ],
                )
                opp_data["diligence_depth"] = "deep_vc"
                saved = save_opportunity(opp_data)
                mark_signal_status(key, "vetted", saved["id"])
                results.append({"id": saved["id"], "title": saved["title"], "verdict": saved["verdict"]})
            remove_deep_dive_queue_key(key)
        else:
            existing = get_opportunity(key)
            if existing:
                memo_summary = existing.get("memo", {}).get("executive_summary", "")
                opp_data = await vet_opportunity(
                    idea_text=f"{existing['title']}\n{existing['tagline']}\n\n{memo_summary}",
                    title_hint=existing["title"],
                    source_signals=existing.get("source_signals", []),
                )
                opp_data["id"] = existing["id"]
                opp_data["slug"] = existing["slug"]
                opp_data["pipeline_stage"] = existing["pipeline_stage"]
                opp_data["user_notes"] = existing["user_notes"]
                opp_data["edge_profile"] = existing.get("edge_profile", opp_data.get("edge_profile", "B2B & Compliance"))
                opp_data["diligence_depth"] = "deep_vc"
                saved = save_opportunity(opp_data)
                results.append({"id": saved["id"], "title": saved["title"], "verdict": saved["verdict"]})
            remove_deep_dive_queue_key(key)
    return {"processed": len(results), "results": results, "items": list_deep_dive_queue()}


# ---- Live Online Signals Inbox ----
@app.get("/api/signals", dependencies=[Depends(require_auth)])
async def api_list_signals(
    source: str | None = Query(default=None),
    status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=220, ge=1, le=400),
) -> list[dict[str, Any]]:
    return list_signals(source=source, status=status, search=search, limit=limit)


@app.post("/api/signals/{signal_id}/vet", dependencies=[Depends(require_auth)])
async def api_vet_signal(signal_id: str) -> dict[str, Any]:
    sig = get_signal(signal_id)
    if not sig:
        raise HTTPException(status_code=404, detail="Signal not found")
    opp_data = await vet_opportunity(
        idea_text=f"{sig['title']}\n\n{sig['snippet']}\nURL: {sig['url']}",
        title_hint=sig["title"],
        source_signals=[
            {
                "id": sig["id"],
                "source": sig["source"],
                "title": sig["title"],
                "url": sig["url"],
                "pain_score": sig["pain_score"],
            }
        ],
    )
    opp_data["diligence_depth"] = "deep_vc"
    saved = save_opportunity(opp_data)
    mark_signal_status(signal_id, "vetted", saved["id"])
    return _enrich_opportunity(saved)


@app.post("/api/signals/{signal_id}/dismiss", dependencies=[Depends(require_auth)])
async def api_dismiss_signal(signal_id: str) -> dict[str, Any]:
    sig = get_signal(signal_id)
    if not sig:
        raise HTTPException(status_code=404, detail="Signal not found")
    mark_signal_status(signal_id, "dismissed")
    return {"id": signal_id, "status": "dismissed"}


# ---- Scout Runs & Scheduler ----
@app.post("/api/scout/run", dependencies=[Depends(require_auth)])
async def api_run_scout(req: RunScoutRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    if req.async_mode:
        background_tasks.add_task(run_scout_pipeline, "manual", req.auto_vet_limit)
        return {"status": "started", "runtime": get_scout_runtime_status()}
    return await run_scout_pipeline(trigger_type="manual", auto_vet_limit=req.auto_vet_limit)


@app.get("/api/scout/runs", dependencies=[Depends(require_auth)])
async def api_list_runs(limit: int = Query(default=25, ge=1, le=100)) -> list[dict[str, Any]]:
    return list_scrape_runs(limit=limit)


# ---- Settings ----
@app.get("/api/settings", dependencies=[Depends(require_auth)])
async def api_get_settings() -> dict[str, Any]:
    s = get_all_settings()
    masked = dict(s)
    key = masked.get("llm_api_key") or ""
    masked["llm_api_key_set"] = bool(key)
    masked["llm_api_key"] = f"{key[:4]}...{key[-4:]}" if len(key) > 10 else ("***" if key else "")
    masked["last30days_installed"] = is_last30days_installed()
    masked["scheduler"] = get_scheduler_status()
    return masked


@app.put("/api/settings", dependencies=[Depends(require_auth)])
async def api_update_settings(req: SettingsUpdateRequest) -> dict[str, Any]:
    payload = req.model_dump(exclude_none=True)
    if "llm_api_key" in payload:
        val = str(payload["llm_api_key"]).strip()
        if "..." in val or val == "***":
            payload.pop("llm_api_key")
    update_settings(payload)
    sched = sync_scheduler_from_settings()
    res = await api_get_settings()
    res["scheduler"] = sched
    return res


# ---- PWA Manifest, Favicon & Frontend Static Serving ----
@app.get("/favicon.ico")
async def serve_favicon() -> Response:
    return Response(content=FAVICON_SVG, media_type="image/svg+xml")


@app.get("/manifest.webmanifest")
async def serve_manifest() -> JSONResponse:
    return JSONResponse(
        content={
            "name": "SoloVC — Solo+AI Opportunity Radar & VC Desk",
            "short_name": "SoloVC",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#F6F5F1",
            "theme_color": "#182C46",
            "description": "Live backend-synced solo+AI business opportunity radar, Plain-English playbooks, and VC diligence terminal.",
            "icons": [
                {
                    "src": "/favicon.ico",
                    "sizes": "any",
                    "type": "image/svg+xml",
                    "purpose": "any maskable",
                }
            ],
        },
        media_type="application/manifest+json",
    )


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def serve_index() -> FileResponse:
    return FileResponse(str(FRONTEND_DIR / "index.html"))
