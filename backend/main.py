"""SoloVC FastAPI application, REST API, background scheduler lifecycle, and frontend server."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.config import ROOT_DIR
from backend.database import (
    delete_opportunity,
    get_all_settings,
    get_dashboard_stats,
    get_opportunity,
    get_signal,
    init_db,
    list_opportunities,
    list_scrape_runs,
    list_signals,
    mark_signal_status,
    save_opportunity,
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
from backend.vetting.engine import vet_opportunity
from backend.vetting.rubric import render_memo_markdown
from backend.vetting.seed_portfolio import seed_initial_portfolio_if_empty

FRONTEND_DIR = ROOT_DIR / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    seed_initial_portfolio_if_empty()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="SoloVC — Autonomous Solo+AI Deal Sourcing & VC Vetting Terminal",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- Request Schemas ----
class SubmitIdeaRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    description: str = Field(..., min_length=10, max_length=6000)
    url: str | None = None


class UpdateOpportunityRequest(BaseModel):
    pipeline_stage: str | None = None
    user_notes: str | None = None
    checklist: list[dict[str, Any]] | None = None


class RunScoutRequest(BaseModel):
    auto_vet_limit: int | None = Field(default=None, ge=0, le=10)
    async_mode: bool = False


class SettingsUpdateRequest(BaseModel):
    scheduler_enabled: bool | None = None
    scheduler_interval_hours: int | None = Field(default=None, ge=1, le=168)
    auto_vet_top_n: int | None = Field(default=None, ge=0, le=10)
    llm_provider: str | None = None
    llm_model: str | None = None
    llm_api_key: str | None = None
    ollama_base_url: str | None = None
    sources: dict[str, bool] | None = None
    custom_queries: list[str] | None = None
    subreddits: list[str] | None = None


# ---- Overview & Health ----
@app.get("/api/overview")
async def api_overview() -> dict[str, Any]:
    stats = get_dashboard_stats()
    sched = get_scheduler_status()
    runtime = get_scout_runtime_status()
    settings = get_all_settings()
    return {
        "stats": stats,
        "scheduler": sched,
        "runtime": runtime,
        "last30days_installed": is_last30days_installed(),
        "llm_provider": settings.get("llm_provider", "local"),
        "llm_configured": bool(
            settings.get("llm_provider") == "ollama"
            or (settings.get("llm_provider") in ("openai", "anthropic", "gemini") and settings.get("llm_api_key"))
        ),
    }


# ---- Opportunities & VC Memos ----
@app.get("/api/opportunities")
async def api_list_opportunities(
    sort_by: str = Query(default="velocity"),
    scale_tier: str | None = Query(default=None),
    verdict: str | None = Query(default=None),
    stage: str | None = Query(default=None),
    search: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    return list_opportunities(
        sort_by=sort_by,
        scale_tier=scale_tier,
        verdict=verdict,
        stage=stage,
        search=search,
    )


@app.get("/api/opportunities/{opp_id}")
async def api_get_opportunity(opp_id: str) -> dict[str, Any]:
    opp = get_opportunity(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opp


@app.post("/api/opportunities/submit")
async def api_submit_idea(req: SubmitIdeaRequest) -> dict[str, Any]:
    signals = []
    if req.url:
        signals.append(
            {
                "id": "user_url",
                "source": "manual_submission",
                "title": req.title,
                "url": req.url,
                "pain_score": 85.0,
            }
        )
    opp_data = await vet_opportunity(
        idea_text=f"{req.title}\n\n{req.description}" + (f"\nReference URL: {req.url}" if req.url else ""),
        title_hint=req.title,
        source_signals=signals,
    )
    return save_opportunity(opp_data)


@app.patch("/api/opportunities/{opp_id}")
async def api_update_opportunity(opp_id: str, req: UpdateOpportunityRequest) -> dict[str, Any]:
    updated = update_opportunity_fields(
        opp_id,
        pipeline_stage=req.pipeline_stage,
        user_notes=req.user_notes,
        checklist=req.checklist,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return updated


@app.post("/api/opportunities/{opp_id}/revet")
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
    return save_opportunity(opp_data)


@app.delete("/api/opportunities/{opp_id}")
async def api_delete_opportunity(opp_id: str) -> dict[str, Any]:
    ok = delete_opportunity(opp_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return {"deleted": True, "id": opp_id}


@app.get("/api/opportunities/{opp_id}/export.md", response_class=PlainTextResponse)
async def api_export_opportunity_md(opp_id: str) -> PlainTextResponse:
    opp = get_opportunity(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    md = render_memo_markdown(opp)
    safe_name = opp.get("slug", opp_id)
    return PlainTextResponse(
        content=md,
        headers={"Content-Disposition": f'attachment; filename="{safe_name}-vc-memo.md"'},
    )


# ---- Live Online Signals Inbox ----
@app.get("/api/signals")
async def api_list_signals(
    source: str | None = Query(default=None),
    status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=300),
) -> list[dict[str, Any]]:
    return list_signals(source=source, status=status, search=search, limit=limit)


@app.post("/api/signals/{signal_id}/vet")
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
    saved = save_opportunity(opp_data)
    mark_signal_status(signal_id, "vetted", saved["id"])
    return saved


@app.post("/api/signals/{signal_id}/dismiss")
async def api_dismiss_signal(signal_id: str) -> dict[str, Any]:
    sig = get_signal(signal_id)
    if not sig:
        raise HTTPException(status_code=404, detail="Signal not found")
    mark_signal_status(signal_id, "dismissed")
    return {"id": signal_id, "status": "dismissed"}


# ---- Scout Runs & Scheduler ----
@app.post("/api/scout/run")
async def api_run_scout(req: RunScoutRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    if req.async_mode:
        background_tasks.add_task(run_scout_pipeline, "manual", req.auto_vet_limit)
        return {"status": "started", "runtime": get_scout_runtime_status()}
    return await run_scout_pipeline(trigger_type="manual", auto_vet_limit=req.auto_vet_limit)


@app.get("/api/scout/runs")
async def api_list_runs(limit: int = Query(default=25, ge=1, le=100)) -> list[dict[str, Any]]:
    return list_scrape_runs(limit=limit)


# ---- Settings ----
@app.get("/api/settings")
async def api_get_settings() -> dict[str, Any]:
    s = get_all_settings()
    masked = dict(s)
    key = masked.get("llm_api_key") or ""
    masked["llm_api_key_set"] = bool(key)
    masked["llm_api_key"] = f"{key[:4]}...{key[-4:]}" if len(key) > 10 else ("***" if key else "")
    masked["last30days_installed"] = is_last30days_installed()
    masked["scheduler"] = get_scheduler_status()
    return masked


@app.put("/api/settings")
async def api_update_settings(req: SettingsUpdateRequest) -> dict[str, Any]:
    payload = req.model_dump(exclude_none=True)
    # Don't overwrite saved API key with a masked placeholder
    if "llm_api_key" in payload:
        val = str(payload["llm_api_key"]).strip()
        if "..." in val or val == "***":
            payload.pop("llm_api_key")
    update_settings(payload)
    sched = sync_scheduler_from_settings()
    res = await api_get_settings()
    res["scheduler"] = sched
    return res


# ---- Frontend Static Serving ----
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def serve_index() -> FileResponse:
    return FileResponse(str(FRONTEND_DIR / "index.html"))
