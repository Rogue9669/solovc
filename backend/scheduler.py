"""APScheduler background service for ongoing automated online opportunity scouting."""

from __future__ import annotations

import asyncio
from typing import Any
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from backend.database import get_all_settings
from backend.scrapers.orchestrator import run_scout_pipeline

_scheduler: AsyncIOScheduler | None = None
JOB_ID = "solovc_recurring_scout"


async def _scheduled_job() -> None:
    await run_scout_pipeline(trigger_type="scheduled")


def start_scheduler() -> None:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone="UTC")
        _scheduler.start()
    sync_scheduler_from_settings()


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None


def sync_scheduler_from_settings() -> dict[str, Any]:
    global _scheduler
    if _scheduler is None:
        return {"running": False, "enabled": False, "next_run_time": None}

    settings = get_all_settings()
    enabled = bool(settings.get("scheduler_enabled", True))
    hours = max(1, min(168, int(settings.get("scheduler_interval_hours", 12))))

    existing = _scheduler.get_job(JOB_ID)
    if existing:
        _scheduler.remove_job(JOB_ID)

    if enabled:
        _scheduler.add_job(
            _scheduled_job,
            trigger=IntervalTrigger(hours=hours),
            id=JOB_ID,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    return get_scheduler_status()


def get_scheduler_status() -> dict[str, Any]:
    settings = get_all_settings()
    enabled = bool(settings.get("scheduler_enabled", True))
    hours = int(settings.get("scheduler_interval_hours", 12))
    next_run = None
    if _scheduler is not None:
        job = _scheduler.get_job(JOB_ID)
        if job and job.next_run_time:
            next_run = job.next_run_time.isoformat()
    return {
        "scheduler_alive": _scheduler is not None and _scheduler.running,
        "enabled": enabled,
        "interval_hours": hours,
        "next_run_time": next_run,
    }
