"""GitHub trending automation & commercial-wrapper signal scraper."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
import httpx

from backend.scrapers.base import make_signal

GITHUB_SEARCH_API = "https://api.github.com/search/repositories"


async def scrape_github_signals(max_items: int = 12) -> list[dict[str, Any]]:
    since = (datetime.now(timezone.utc) - timedelta(days=45)).strftime("%Y-%m-%d")
    queries = [
        f"ai agent automation business created:>{since}",
        f"saas scraper workflow mcp created:>{since}",
    ]
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for q in queries:
            try:
                resp = await client.get(
                    GITHUB_SEARCH_API,
                    params={"q": q, "sort": "stars", "order": "desc", "per_page": max_items // 2},
                    headers={
                        "Accept": "application/vnd.github+json",
                        "User-Agent": "SoloVC-Scout/1.0",
                    },
                )
                resp.raise_for_status()
                items = resp.json().get("items", [])
            except Exception:
                continue

            for repo in items:
                url = repo.get("html_url") or ""
                if not url or url in seen:
                    continue
                seen.add(url)
                stars = float(repo.get("stargazers_count") or 0)
                desc = repo.get("description") or "Fast-rising open-source automation repository."
                topics = ", ".join((repo.get("topics") or [])[:6])
                snippet = f"{desc} ({int(stars)} stars; lang: {repo.get('language') or 'N/A'}{'; topics: ' + topics if topics else ''}). High demand for managed/hosted solo-operator wrapper."
                results.append(
                    make_signal(
                        source="github",
                        source_category="product_gaps",
                        title=f"GitHub Rising Repo: {repo.get('full_name')}",
                        url=url,
                        snippet=snippet,
                        author=(repo.get("owner") or {}).get("login", ""),
                        engagement_score=stars,
                        matched_query=q,
                        published_at=repo.get("created_at") or "",
                        raw={"stars": stars, "forks": repo.get("forks_count", 0)},
                    )
                )
    return results
