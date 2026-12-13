"""Live online scrapers targeting low-information consumers & non-tech SMBs experiencing acute fear or urgency."""

from __future__ import annotations

import asyncio
from typing import Any
import httpx

from backend.scrapers.news_trends import _fetch_gnews_query

FEAR_LOWTECH_QUERIES: list[tuple[str, str, str]] = [
    # (query, source_tag, category)
    ('site:reddit.com/r/Insurance OR site:reddit.com/r/healthinsurance ("denied my claim" OR "appeal" OR "help")', "fear_insurance", "fear_lowtech"),
    ('site:reddit.com/r/Scams OR site:reddit.com/r/AgingParents ("scammed" OR "elderly" OR "parents" OR "lost money")', "fear_scams", "fear_lowtech"),
    ('site:reddit.com/r/AmazonSeller OR site:reddit.com/r/EtsySellers OR site:reddit.com/r/AirBnBHosts ("suspended" OR "banned" OR "deactivated" OR "appeal")', "fear_bans", "fear_lowtech"),
    ('site:reddit.com/r/smallbusiness OR site:reddit.com/r/restaurateur ("lawsuit" OR "ADA" OR "fine" OR "inspection" OR "1-star review")', "fear_smb_fines", "fear_lowtech"),
    ('site:reddit.com/r/Landlord OR site:reddit.com/r/HOA ("eviction" OR "violation" OR "fine" OR "tribunal" OR "dispute")', "fear_property", "fear_lowtech"),
    ('site:reddit.com/r/medicalbill OR site:reddit.com/r/personalfinance ("surprise medical bill" OR "hospital overcharge" OR "itemized bill")', "fear_bills", "fear_lowtech"),
    ('site:reddit.com/r/NDIS OR site:reddit.com/r/AusVisa OR site:reddit.com/r/AusLegal ("rejected" OR "audit" OR "refused" OR "fine" OR "appeal")', "fear_bureaucracy", "fear_lowtech"),
    ('site:reddit.com/r/homeowners OR site:reddit.com/r/MechanicAdvice ("ripped off" OR "quote too high" OR "is this quote fair")', "fear_ripoff", "fear_lowtech"),
    ('("ADA website lawsuit" OR "WorkSafe fine" OR "food safety fine") small business 2026', "fear_smb_fines", "fear_lowtech"),
    ('("elderly scam" OR "AI voice scam" OR "pig butchering") family protection service', "fear_scams", "fear_lowtech"),
    ('("insurance claim denied" OR "medical bill dispute") service OR help 2026', "fear_insurance", "fear_lowtech"),
    ('("property tax appeal" OR "traffic ticket fight" OR "parking fine appeal") automated OR service', "fear_bureaucracy", "fear_lowtech"),
]


async def scrape_fear_lowtech_signals() -> list[dict[str, Any]]:
    """Concurrently harvest live fear-driven & low-tech consumer/SMB panic signals."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        coros = [
            _fetch_gnews_query(client, q, src, cat, max_items=7)
            for (q, src, cat) in FEAR_LOWTECH_QUERIES
        ]
        batches = await asyncio.gather(*coros, return_exceptions=True)

    for batch in batches:
        if isinstance(batch, list):
            for sig in batch:
                u = sig.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    sig["pain_score"] = round(min(99.0, float(sig.get("pain_score", 55.0)) + 12.0), 1)
                    results.append(sig)
    return results
