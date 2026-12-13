"""Hacker News live scraper via the free Algolia HN Search API."""

from __future__ import annotations

from typing import Any
import httpx

from backend.scrapers.base import make_signal

HN_API = "https://hn.algolia.com/api/v1/search_by_date"

DEFAULT_HN_QUERIES = [
    ("Ask HN: looking for a tool", "ask_hn"),
    ("would pay for", "story"),
    ("boring profitable solo", "story"),
    ("AI agent workflow", "show_hn"),
    ("alternative to", "ask_hn"),
    ("manual spreadsheet automate", "story"),
]


async def scrape_hackernews(
    custom_queries: list[str] | None = None,
    max_per_query: int = 8,
) -> list[dict[str, Any]]:
    queries: list[tuple[str, str]] = list(DEFAULT_HN_QUERIES)
    for q in (custom_queries or [])[:4]:
        queries.append((q, "story"))

    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for query, tag in queries:
            try:
                resp = await client.get(
                    HN_API,
                    params={
                        "query": query,
                        "tags": tag,
                        "hitsPerPage": max_per_query,
                    },
                    headers={"User-Agent": "SoloVC-Scout/1.0"},
                )
                resp.raise_for_status()
                data = resp.json()
            except Exception:
                continue

            for hit in data.get("hits", []):
                obj_id = hit.get("objectID")
                url = hit.get("url") or (
                    f"https://news.ycombinator.com/item?id={obj_id}" if obj_id else ""
                )
                if not url or url in seen:
                    continue
                seen.add(url)
                points = float(hit.get("points") or 0)
                comments = float(hit.get("num_comments") or 0)
                engagement = points + comments * 1.5
                snippet = hit.get("story_text") or hit.get("comment_text") or ""
                if not snippet:
                    snippet = f"HN discussion ({int(points)} pts, {int(comments)} comments) matching '{query}'."
                results.append(
                    make_signal(
                        source="hackernews",
                        source_category="community",
                        title=hit.get("title") or hit.get("story_title") or "HN Thread",
                        url=url,
                        snippet=snippet,
                        author=hit.get("author") or "",
                        engagement_score=engagement,
                        matched_query=query,
                        published_at=hit.get("created_at") or "",
                        raw={
                            "hn_id": obj_id,
                            "points": points,
                            "comments": comments,
                            "hn_url": f"https://news.ycombinator.com/item?id={obj_id}",
                        },
                    )
                )

    return results
