"""High-edge, asymmetric, arbitrage, affiliate, vice-industry, and micro-PE signal scrapers."""

from __future__ import annotations

import asyncio
from typing import Any
import httpx

from backend.scrapers.news_trends import _fetch_gnews_query

HIGH_EDGE_QUERIES: list[tuple[str, str, str]] = [
    # (query, source_tag, category)
    ('site:blackhatworld.com ("journey" OR "making $" OR "CPA" OR "AI" OR "parasite SEO")', "bhw", "high_edge"),
    ('site:blackhatworld.com ("adult" OR "OnlyFans" OR "casino" OR "iGaming" OR "affiliate")', "bhw", "high_edge"),
    ('site:reddit.com/r/affiliatemarketing ("CPA" OR "high ticket" OR "SEO" OR "profitable" OR "AI")', "affiliate_arb", "high_edge"),
    ('site:reddit.com/r/juststart ("making" OR "RPM" OR "traffic" OR "expired domain" OR "directory")', "affiliate_arb", "high_edge"),
    ('site:reddit.com/r/algobetting OR site:reddit.com/r/Polymarket ("arbitrage" OR "+EV" OR "bot" OR "edge")', "betting_arb", "high_edge"),
    ('("Polymarket" OR "Kalshi" OR "sportsbook") ("arbitrage" OR "+EV" OR "bot" OR "trading tool")', "betting_arb", "high_edge"),
    ('("high-risk merchant" OR "CCBill" OR "Segpay" OR "NMI" OR "ISO residual") ("adult" OR "iGaming" OR "peptides" OR "chargeback")', "high_risk_ops", "high_edge"),
    ('("Flippa" OR "Acquire.com" OR "Empire Flippers") ("sold for" OR "multiple" OR "monthly profit" OR "micro-SaaS" OR "content site")', "deal_teardowns", "arbitrage"),
    ('("pay per call" OR "lead generation" OR "rank and rent" OR "mass tort") ("CPL" OR "profitable" OR "AI")', "lead_arb", "high_edge"),
    ('("foreclosure surplus" OR "unclaimed funds" OR "liquidation auction" OR "expired domain") ("arbitrage" OR "profit" OR "flip")', "asset_arb", "arbitrage"),
    ('("OnlyFans agency" OR "Fanvue" OR "AI influencer" OR "NSFW AI") ("revenue" OR "monetize" OR "chatter" OR "traffic")', "adult_creator", "vice_ops"),
    ('("reputation management" OR "remove negative reviews" OR "DMCA takedown" OR "de-index") ("service" OR "agency" OR "cost")', "reputation_ops", "high_edge"),
    ('("cold email infrastructure" OR "SMTP" OR "deliverability" OR "intent data") ("agency" OR "scale" OR "automated")', "outbound_infra", "shovel_selling"),
    ('("iGaming affiliate" OR "online casino SEO" OR "prop firm affiliate") ("FTD" OR "CPA" OR "revshare")', "igaming_cpa", "vice_ops"),
]


async def scrape_high_edge_signals() -> list[dict[str, Any]]:
    """Concurrently harvest high-edge, grey-marketing, vice-ops, and arbitrage signals."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        coros = [
            _fetch_gnews_query(client, q, src, cat, max_items=8)
            for (q, src, cat) in HIGH_EDGE_QUERIES
        ]
        batches = await asyncio.gather(*coros, return_exceptions=True)

    for batch in batches:
        if isinstance(batch, list):
            for sig in batch:
                u = sig.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    # Boost pain/opportunity score slightly for direct commercial monetization threads
                    sig["pain_score"] = round(min(99.0, float(sig.get("pain_score", 50.0)) + 8.0), 1)
                    results.append(sig)
    return results
