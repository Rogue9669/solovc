"""Concurrent scraper orchestrator and automatic top-signal VC vetting pipeline."""

from __future__ import annotations

import asyncio
import time
from typing import Any

from backend.database import (
    create_scrape_run,
    finish_scrape_run,
    get_all_settings,
    mark_signal_status,
    save_opportunity,
    upsert_signals,
)
from backend.scrapers.au_regulatory_radar import scrape_au_regulatory_radar
from backend.scrapers.ecosystem_gaps import scrape_ecosystem_gaps
from backend.scrapers.fear_lowtech import scrape_fear_lowtech_signals
from backend.scrapers.github_trends import scrape_github_signals
from backend.scrapers.hackernews import scrape_hackernews
from backend.scrapers.high_edge import scrape_high_edge_signals
from backend.scrapers.last30days import is_last30days_installed, scrape_last30days
from backend.scrapers.news_trends import (
    scrape_news_trends,
    scrape_reddit_web,
    scrape_review_gaps,
)
from backend.scrapers.producthunt import scrape_producthunt
from backend.vetting.engine import vet_opportunity

_RUN_LOCK = asyncio.Lock()
_CURRENT_STATUS: dict[str, Any] = {"running": False, "run_id": None, "stage": "idle"}


def get_scout_runtime_status() -> dict[str, Any]:
    return dict(_CURRENT_STATUS)


async def run_scout_pipeline(
    trigger_type: str = "manual",
    auto_vet_limit: int | None = None,
) -> dict[str, Any]:
    if _RUN_LOCK.locked():
        return {"status": "already_running", "run_id": _CURRENT_STATUS.get("run_id")}

    async with _RUN_LOCK:
        settings = get_all_settings()
        src_cfg = settings.get("sources") or {}
        queries = settings.get("custom_queries") or []
        subreddits = settings.get("subreddits") or []
        vet_n = auto_vet_limit if auto_vet_limit is not None else int(settings.get("auto_vet_top_n", 3))

        enabled_sources = [k for k, v in src_cfg.items() if v]
        for default_new in ("au_regulatory_radar", "ecosystem_gaps"):
            if default_new not in src_cfg and default_new not in enabled_sources:
                enabled_sources.append(default_new)
        run_id = create_scrape_run(trigger_type=trigger_type, sources=enabled_sources)
        _CURRENT_STATUS.update({"running": True, "run_id": run_id, "stage": "scraping_sources"})
        t0 = time.monotonic()

        tasks: list[tuple[str, Any]] = []
        if src_cfg.get("hackernews", True):
            tasks.append(("hackernews", scrape_hackernews(custom_queries=queries)))
        if src_cfg.get("reddit_web", True):
            tasks.append(("reddit_web", scrape_reddit_web(subreddits=subreddits, custom_queries=queries)))
        if src_cfg.get("producthunt", True):
            tasks.append(("producthunt", scrape_producthunt()))
        if src_cfg.get("review_gaps", True):
            tasks.append(("review_gaps", scrape_review_gaps(custom_queries=queries)))
        if src_cfg.get("news_trends", True):
            tasks.append(("news_trends", scrape_news_trends(custom_queries=queries)))
        if src_cfg.get("github_signals", True):
            tasks.append(("github_signals", scrape_github_signals()))
        if src_cfg.get("high_edge", True):
            tasks.append(("high_edge", scrape_high_edge_signals()))
        if src_cfg.get("fear_lowtech", True):
            tasks.append(("fear_lowtech", scrape_fear_lowtech_signals()))
        if src_cfg.get("au_regulatory_radar", True):
            tasks.append(("au_regulatory_radar", scrape_au_regulatory_radar()))
        if src_cfg.get("ecosystem_gaps", True):
            tasks.append(("ecosystem_gaps", scrape_ecosystem_gaps()))
        if src_cfg.get("last30days", False) and is_last30days_installed():
            topic = queries[0] if queries else "solo AI business pain points"
            tasks.append(("last30days", scrape_last30days(topic=topic)))

        all_signals: list[dict[str, Any]] = []
        errors: list[str] = []

        if tasks:
            coros = [t[1] for t in tasks]
            results = await asyncio.gather(*coros, return_exceptions=True)
            for (name, _), res in zip(tasks, results):
                if isinstance(res, Exception):
                    errors.append(f"{name}: {res}")
                elif isinstance(res, list):
                    all_signals.extend(res)

        new_count, inserted = upsert_signals(all_signals)

        # Auto-vet only when a real LLM provider is configured (prevents raw noisy headlines
        # from turning into generic local-vc-heuristic cards during unattended GitHub Actions runs).
        created_opps = 0
        llm_provider = str(settings.get("llm_provider") or "local").lower()
        llm_key = str(settings.get("llm_api_key") or "").strip()
        can_auto_vet = (llm_provider != "local") and (llm_provider == "ollama" or bool(llm_key))
        if vet_n > 0 and inserted and can_auto_vet:
            _CURRENT_STATUS["stage"] = "vc_vetting_top_signals"
            top_candidates = sorted(
                inserted,
                key=lambda s: (float(s.get("pain_score", 0)), float(s.get("engagement_score", 0))),
                reverse=True,
            )[:vet_n]

            for sig in top_candidates:
                if float(sig.get("pain_score", 0)) < 68.0:
                    continue
                try:
                    opp_data = await vet_opportunity(
                        idea_text=f"{sig['title']}\n\n{sig['snippet']}\nSource URL: {sig['url']}",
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
                    mark_signal_status(sig["id"], "vetted", saved["id"])
                    created_opps += 1
                except Exception as exc:
                    errors.append(f"vetting({sig['id']}): {exc}")

        elapsed = time.monotonic() - t0
        status = "completed_with_warnings" if errors else "completed"
        summary = (
            f"Scraped {len(all_signals)} signals across {len(tasks)} sources "
            f"({new_count} new), VC-vetted {created_opps} opportunities in {elapsed:.1f}s."
        )
        finish_scrape_run(
            run_id=run_id,
            status=status,
            signals_fetched=len(all_signals),
            signals_new=new_count,
            opportunities_created=created_opps,
            duration_seconds=elapsed,
            summary=summary,
            errors=errors,
        )
        _CURRENT_STATUS.update({"running": False, "run_id": run_id, "stage": "idle"})
        return {
            "run_id": run_id,
            "status": status,
            "signals_fetched": len(all_signals),
            "signals_new": new_count,
            "opportunities_created": created_opps,
            "duration_seconds": round(elapsed, 2),
            "summary": summary,
            "errors": errors,
        }
