"""Tier 3-4 Ecosystem Gap, Arctic Shift Reddit, VC Consensus & Capital-Backed Radar.

Monitors high-signal commercial whitespace beyond fear/low-tech niches:
- Arctic Shift Reddit Search API (structured, OAuth-free search across AU SMB, Xero, Shopify, DevOps, SaaS)
- Shopify App Store & Xero App Store 1-2 star review gaps, API fee hikes & delisting shocks
- VC Request-for-Startups (YC RFS, LeadWave 39-VC consensus) & AI Agent Security / MCP / GEO demand
- Micro-PE / M&A deal multiples (Acquire.com, Flippa, Empire Flippers, Seek Business AU)
- Paid-Media 90-day-winner Ad Library & High-Ticket Performance Lead-Gen arbitrage
"""

from __future__ import annotations

import asyncio
from typing import Any

import httpx

from backend.scrapers.base import make_signal
from backend.scrapers.news_trends import _fetch_gnews_query

HEADERS = {
    "User-Agent": "SoloVC-EcosystemGapsRadar/2.0 (+https://github.com/Rogue9669/solovc)",
    "Accept": "application/json, */*;q=0.8",
}

ARCTIC_SHIFT_BASE = "https://arctic-shift.photon-reddit.com/api/posts/search"

ARCTIC_SHIFT_QUERIES: list[tuple[str, str]] = [
    # (subreddit, query)
    ("smallbusiness", "Xero price increase OR alternative OR manual"),
    ("shopify", "app delisted OR replacement app OR sync broken"),
    ("AusFinance", "business software OR compliance OR bookkeeping pain"),
    ("SaaS", "paying per month OR boring SaaS OR micro-PE"),
    ("devops", "LLM cost OR AI gateway OR FinOps OR observability"),
    ("LocalLLaMA", "MCP security OR prompt injection OR agent gateway"),
    ("Entrepreneur", "acquire.com OR roll-up OR paid ads lead gen"),
]

ECOSYSTEM_AND_CAPITAL_QUERIES: list[tuple[str, str, str]] = [
    # Tier 3: Ecosystem & App-Store Review Gaps
    (
        '("Shopify App Store" OR "apps.shopify.com") ("delisted" OR "1 star" OR "broken" OR "alternative" OR "price hike") 2026',
        "shopify_xero_gaps",
        "ecosystem_gaps",
    ),
    (
        '("Xero App Store" OR "Xero price increase" OR "Xero API") ("alternative" OR "migrating" OR "sync broken" OR "Australia") 2026',
        "shopify_xero_gaps",
        "ecosystem_gaps",
    ),
    (
        '("G2 review" OR "overpriced enterprise SaaS" OR "switching from") ("$500/mo" OR "$20,000" OR "contract") 2026',
        "shopify_xero_gaps",
        "ecosystem_gaps",
    ),
    # Tier 4A: Tech / AI-Infra / GEO & VC RFS Consensus
    (
        '("Request for Startups" OR "Y Combinator RFS" OR "AI-native service") 2026 OR 2027',
        "vc_rfs_consensus",
        "tech_capital",
    ),
    (
        '("MCP gateway" OR "AI agent security" OR "LLM FinOps" OR "prompt injection firewall") pricing 2026',
        "ai_infra_finops",
        "tech_capital",
    ),
    (
        '("Generative Engine Optimization" OR "GEO tool" OR "AI search visibility" OR "Profound" OR "Peec AI") pricing 2026',
        "ai_infra_finops",
        "tech_capital",
    ),
    # Tier 4B: Capital-Backed Micro-PE Roll-Ups & Paid-Media Performance Arbitrage
    (
        '("Acquire.com" OR "Micro-PE" OR "SaaS multiples" OR "boring SaaS") ("3.9x" OR "profit multiple" OR "roll-up") 2026',
        "micro_pe_deals",
        "capital_backed",
    ),
    (
        '("Meta Ad Library" OR "Google Ads Transparency" OR "pay per appointment") ("solar" OR "commercial finance" OR "high ticket") Australia 2026',
        "ad_library_winners",
        "capital_backed",
    ),
]


def get_ecosystem_gap_feed_manifest() -> list[dict[str, str]]:
    """Return metadata of all Tier 3-4 ecosystem, VC, Micro-PE, and Ad-Library feeds."""
    return [
        {
            "name": "reddit_arctic_shift",
            "label": "Arctic Shift Reddit Search API (7 Commercial Subreddits)",
            "url": ARCTIC_SHIFT_BASE,
            "category": "ecosystem_gaps",
        },
        {
            "name": "shopify_xero_gaps",
            "label": "Shopify & Xero App-Store Delisting / Price-Hike / 1-Star Gap Monitor",
            "url": "https://apps.shopify.com/",
            "category": "ecosystem_gaps",
        },
        {
            "name": "vc_rfs_consensus",
            "label": "YC RFS & 39-VC Request-for-Startups Consensus Monitor",
            "url": "https://www.ycombinator.com/rfs",
            "category": "tech_capital",
        },
        {
            "name": "ai_infra_finops",
            "label": "AI Agent Security / MCP Gateways / LLM FinOps / GEO Pricing Radar",
            "url": "https://portkey.ai/buyers-guide/mcp-gateways",
            "category": "tech_capital",
        },
        {
            "name": "micro_pe_deals",
            "label": "Acquire.com / Micro-PE / Boring-Asset Multiples & Roll-Up Feed",
            "url": "https://acquire.com/",
            "category": "capital_backed",
        },
        {
            "name": "ad_library_winners",
            "label": "Meta / TikTok / Google Ad Library 90-Day Winner & Pay-Per-Appointment Feed",
            "url": "https://www.facebook.com/ads/library/",
            "category": "capital_backed",
        },
    ]


async def _fetch_arctic_shift_subreddit(
    client: httpx.AsyncClient,
    subreddit: str,
    query: str,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Query the public Arctic Shift Reddit archive API (no Reddit OAuth key required)."""
    signals: list[dict[str, Any]] = []
    try:
        resp = await client.get(
            ARCTIC_SHIFT_BASE,
            params={
                "subreddit": subreddit,
                "query": query,
                "limit": str(limit),
                "sort": "desc",
            },
            headers=HEADERS,
        )
        if resp.status_code != 200:
            return signals
        payload = resp.json()
        posts = payload.get("data") if isinstance(payload, dict) else []
        for post in posts[:limit]:
            title = str(post.get("title") or "").strip()
            permalink = str(post.get("permalink") or "").strip()
            if not title:
                continue
            url = (
                f"https://www.reddit.com{permalink}"
                if permalink.startswith("/")
                else str(post.get("url") or f"https://www.reddit.com/r/{subreddit}")
            )
            selftext = str(post.get("selftext") or "")[:600]
            score = float(post.get("score") or 0) + float(post.get("num_comments") or 0) * 1.5
            sig = make_signal(
                source="reddit_arctic_shift",
                source_category="ecosystem_gaps",
                title=f"[r/{subreddit}] {title}",
                url=url,
                snippet=selftext or f"Arctic Shift r/{subreddit} commercial pain signal.",
                author=str(post.get("author") or ""),
                engagement_score=max(15.0, score),
                matched_query=f"r/{subreddit}: {query}",
                published_at=str(post.get("created_utc") or ""),
                raw={"subreddit": subreddit, "score": post.get("score"), "comments": post.get("num_comments")},
            )
            sig["pain_score"] = round(min(99.0, float(sig.get("pain_score", 50.0)) + 10.0), 1)
            signals.append(sig)
    except Exception:
        return []
    return signals


async def scrape_ecosystem_gaps() -> list[dict[str, Any]]:
    """Concurrently harvest Tier 3-4 ecosystem gaps, Arctic Shift Reddit, VC RFS, Micro-PE & Ad-Library signals."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        coros: list[Any] = [
            *(
                _fetch_arctic_shift_subreddit(client, sub, q, limit=4)
                for (sub, q) in ARCTIC_SHIFT_QUERIES
            ),
            *(
                _fetch_gnews_query(client, q, src, cat, max_items=6)
                for (q, src, cat) in ECOSYSTEM_AND_CAPITAL_QUERIES
            ),
        ]
        batches = await asyncio.gather(*coros, return_exceptions=True)

    for batch in batches:
        if isinstance(batch, list):
            for sig in batch:
                u = sig.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    sig["pain_score"] = round(min(99.0, float(sig.get("pain_score", 52.0)) + 10.0), 1)
                    results.append(sig)
    return results
