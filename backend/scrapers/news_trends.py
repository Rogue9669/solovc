"""Google News RSS scraper covering Reddit pain points, software review gaps, and macro/YC trends."""

from __future__ import annotations

import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any
import httpx

from backend.scrapers.base import make_signal

GNEWS_RSS = "https://news.google.com/rss/search"


async def _fetch_gnews_query(
    client: httpx.AsyncClient,
    query: str,
    source: str,
    source_category: str,
    max_items: int = 6,
) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"})
    url = f"{GNEWS_RSS}?{params}"
    try:
        resp = await client.get(url, headers={"User-Agent": "SoloVC-Scout/1.0"})
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    except Exception:
        return []

    out: list[dict[str, Any]] = []
    for item in root.findall(".//item")[:max_items]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = (item.findtext("description") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        src_el = item.find("source")
        author = (src_el.text or "").strip() if src_el is not None else ""
        if not title or not link:
            continue
        out.append(
            make_signal(
                source=source,
                source_category=source_category,
                title=title,
                url=link,
                snippet=desc,
                author=author,
                engagement_score=18.0,
                matched_query=query,
                published_at=pub,
                raw={"rss_query": query, "publisher": author},
            )
        )
    return out


async def scrape_reddit_web(
    subreddits: list[str] | None = None,
    custom_queries: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Collects Reddit pain-point discussions reliably via search RSS (no Reddit OAuth key required)."""
    subs = (subreddits or ["SaaS", "Entrepreneur", "smallbusiness", "freelance", "OnlyFansAdvice"])[:6]
    queries = [
        f'site:reddit.com/r/{sub} ("looking for" OR "hate" OR "automate" OR "tool" OR "pay for")'
        for sub in subs
    ]
    for q in (custom_queries or [])[:2]:
        queries.append(f"site:reddit.com {q}")

    results: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for q in queries:
            items = await _fetch_gnews_query(client, q, "reddit", "community", max_items=5)
            results.extend(items)
    return results


async def scrape_review_gaps(custom_queries: list[str] | None = None) -> list[dict[str, Any]]:
    """Collects software complaints, pricing backlash, and app-store / G2 / Capterra gap signals."""
    queries = [
        '("alternative to" OR "switched from") ("overpriced" OR "clunky") SaaS software',
        '("G2" OR "Capterra" OR "Trustpilot") "worst" OR "pricing hike" B2B software',
        '("Shopify app" OR "Chrome extension") "missing feature" OR "too expensive" revenue',
        '"Indie Hackers" profitable solo AI micro-SaaS MRR',
    ]
    for q in (custom_queries or [])[:2]:
        if "alternative" in q.lower() or "overpriced" in q.lower():
            queries.append(q)

    results: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for q in queries:
            items = await _fetch_gnews_query(client, q, "review_gaps", "product_gaps", max_items=5)
            results.extend(items)
    return results


async def scrape_news_trends(custom_queries: list[str] | None = None) -> list[dict[str, Any]]:
    """Collects macro shifts, regulatory deadlines, YC RFS, and solo+AI market opportunities."""
    queries = [
        '"Y Combinator" "Request for Startups" OR "RFS" AI agent',
        'new regulation compliance deadline SMB software 2026 OR 2027',
        'one-person AI business profitable automation revenue',
        'creator economy OR adult platform agency management AI software',
        'vertical AI workflow replacing agency manual work',
    ]
    for q in (custom_queries or [])[:3]:
        queries.append(q)

    results: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for q in queries:
            items = await _fetch_gnews_query(client, q, "news_trends", "macro_trends", max_items=5)
            results.extend(items)
    return results
