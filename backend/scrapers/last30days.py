"""Optional deep social signal adapter wrapping mvanhorn/last30days-skill."""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from backend.config import LAST30DAYS_SCRIPT
from backend.scrapers.base import make_signal


def is_last30days_installed() -> bool:
    return LAST30DAYS_SCRIPT.exists()


async def scrape_last30days(topic: str, days: int = 30, max_results: int = 10) -> list[dict[str, Any]]:
    """Invoke the cloned last30days-skill CLI in keyless/quick JSON mode."""
    if not is_last30days_installed():
        return []

    cmd = [
        sys.executable,
        str(LAST30DAYS_SCRIPT),
        "--search",
        topic,
        "--emit",
        "json",
        "--quick",
        "--no-browser-cookies",
        "--web-backend",
        "keyless",
        "--days",
        str(days),
        "--max-results",
        str(max_results),
    ]

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=45.0)
        if proc.returncode != 0 or not stdout:
            return []
        payload = json.loads(stdout.decode("utf-8", errors="ignore"))
    except Exception:
        return []

    results: list[dict[str, Any]] = []
    # last30days JSON may group items under source lists (reddit, hn, x, web, youtube, etc.)
    candidate_lists: list[tuple[str, list[Any]]] = []
    if isinstance(payload, dict):
        for k, v in payload.items():
            if isinstance(v, list):
                candidate_lists.append((k, v))
            elif isinstance(v, dict):
                for sk, sv in v.items():
                    if isinstance(sv, list):
                        candidate_lists.append((f"{k}:{sk}", sv))

    for bucket, items in candidate_lists:
        for item in items[:max_results]:
            if not isinstance(item, dict):
                continue
            url = item.get("url") or item.get("permalink") or ""
            title = item.get("title") or item.get("text") or item.get("headline") or ""
            if not url or not title:
                continue
            snippet = item.get("snippet") or item.get("selftext") or item.get("summary") or ""
            score = float(item.get("score") or item.get("engagement") or item.get("upvotes") or 15)
            results.append(
                make_signal(
                    source="last30days",
                    source_category="community",
                    title=str(title)[:260],
                    url=str(url),
                    snippet=str(snippet)[:900],
                    author=str(item.get("author") or bucket),
                    engagement_score=score,
                    matched_query=f"last30days:{topic}",
                    published_at=str(item.get("date") or item.get("created_at") or ""),
                    raw={"bucket": bucket},
                )
            )
    return results
