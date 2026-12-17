"""Tier 1-2 Australian Regulatory & Government Procurement Opportunity Radar.

Monitors official Australian statutory, enforcement, and procurement feeds:
- AUSTRAC (AML/CTF Tranche 2 obligations, enrolment updates, enforcement)
- OAIC (Privacy Act / APP 1.7-1.9 ADM AI transparency guidance & determinations)
- TGA (Cosmetic injectables, therapeutic advertising infringement notices RSS)
- ACCC (Consumer law enforcement, scams, SMB compliance actions)
- Federal Register of Legislation API (new Commonwealth Acts & legislative instruments)
- AusTender OCDS API (live Commonwealth open contracting & procurement tenders)

Uses direct official RSS/JSON endpoints first and falls back to Google News RSS
site-scoped feeds so every regulator stays resilient to portal layout changes.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any
from xml.etree import ElementTree as ET

import httpx

from backend.scrapers.base import make_signal
from backend.scrapers.news_trends import _fetch_gnews_query

HEADERS = {
    "User-Agent": "SoloVC-AURegulatoryRadar/2.0 (+https://github.com/Rogue9669/solovc)",
    "Accept": "application/json, application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
}

# Official direct XML/RSS feeds where exposed publicly
DIRECT_AU_FEEDS: list[dict[str, str]] = [
    {
        "name": "au_tga",
        "label": "TGA Infringement Notices & Compliance RSS",
        "url": "https://www.tga.gov.au/rss/news-and-media.xml",
        "category": "au_regulatory",
    },
    {
        "name": "au_accc",
        "label": "ACCC Media Releases & Enforcement RSS",
        "url": "https://www.accc.gov.au/rss/media-releases.xml",
        "category": "au_regulatory",
    },
    {
        "name": "au_oaic",
        "label": "OAIC News & Privacy Guidance RSS",
        "url": "https://www.oaic.gov.au/rss/news.xml",
        "category": "au_regulatory",
    },
    {
        "name": "au_austrac",
        "label": "AUSTRAC News & AML/CTF Releases RSS",
        "url": "https://www.austrac.gov.au/rss.xml",
        "category": "au_regulatory",
    },
]

# Site-scoped regulatory news queries (always works even when gov portals block direct RSS bots)
AU_REGULATORY_QUERIES: list[tuple[str, str, str]] = [
    (
        'site:austrac.gov.au ("Tranche 2" OR "AML/CTF" OR "enrol" OR "penalty" OR "enforcement")',
        "au_austrac",
        "au_regulatory",
    ),
    (
        'site:oaic.gov.au ("automated decision" OR "APP 1.7" OR "privacy policy" OR "AI" OR "data breach")',
        "au_oaic",
        "au_regulatory",
    ),
    (
        'site:tga.gov.au ("infringement notices" OR "cosmetic injectables" OR "unlawful advertising" OR "fined")',
        "au_tga",
        "au_regulatory",
    ),
    (
        'site:accc.gov.au ("penalty" OR "small business" OR "misleading" OR "unfair contract" OR "greenwashing")',
        "au_accc",
        "au_regulatory",
    ),
    (
        'site:ato.gov.au ("Payday Super" OR "SBSCH" OR "superannuation" OR "compliance")',
        "au_legislation",
        "au_regulatory",
    ),
    (
        'site:legislation.gov.au ("Amendment Act" OR "Rules 2026" OR "Determination 2026")',
        "au_legislation",
        "au_regulatory",
    ),
]

# High-urgency statutory boost terms (creates mandatory compliance spend)
REGULATORY_URGENCY_TERMS = (
    "infringement",
    "penalty",
    "fined",
    "deadline",
    "commence",
    "mandatory",
    "tranche 2",
    "automated decision",
    "payday super",
    "sbsch",
    "enforcement",
    "obligations",
    "compliance",
    "unlawful advertising",
    "aml/ctf",
)


def get_au_regulatory_feed_manifest() -> list[dict[str, str]]:
    """Return structured metadata of all Tier 1-2 Australian feeds monitored by this module."""
    return [
        *DIRECT_AU_FEEDS,
        {
            "name": "au_legislation",
            "label": "Federal Register of Legislation OData/REST API",
            "url": "https://api.prod.legislation.gov.au/v1/titles",
            "category": "au_regulatory",
        },
        {
            "name": "au_austender",
            "label": "AusTender OCDS Open Contracting API",
            "url": "https://api.tenders.gov.au/ocds/findByDates",
            "category": "au_procurement",
        },
    ]


def _boost_regulatory_pain(sig: dict[str, Any], base_boost: float = 14.0) -> dict[str, Any]:
    blob = f"{sig.get('title', '')} {sig.get('snippet', '')}".lower()
    extra = base_boost
    hits = sum(1 for term in REGULATORY_URGENCY_TERMS if term in blob)
    extra += min(16.0, hits * 4.0)
    sig["pain_score"] = round(min(99.0, float(sig.get("pain_score", 50.0)) + extra), 1)
    return sig


async def _fetch_direct_rss(
    client: httpx.AsyncClient,
    feed: dict[str, str],
    max_items: int = 8,
) -> list[dict[str, Any]]:
    signals: list[dict[str, Any]] = []
    try:
        resp = await client.get(feed["url"], headers=HEADERS)
        if resp.status_code != 200 or "<" not in resp.text[:200]:
            return signals
        root = ET.fromstring(resp.text)
        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        for item in items[:max_items]:
            title = (
                item.findtext("title")
                or item.findtext("{http://www.w3.org/2005/Atom}title")
                or ""
            ).strip()
            link = (item.findtext("link") or "").strip()
            if not link:
                link_el = item.find("{http://www.w3.org/2005/Atom}link")
                if link_el is not None:
                    link = (link_el.attrib.get("href") or "").strip()
            desc = (
                item.findtext("description")
                or item.findtext("{http://www.w3.org/2005/Atom}summary")
                or ""
            ).strip()
            pub = (
                item.findtext("pubDate")
                or item.findtext("{http://www.w3.org/2005/Atom}updated")
                or ""
            ).strip()
            if not title or not link:
                continue
            sig = make_signal(
                source=feed["name"],
                source_category=feed["category"],
                title=title,
                url=link,
                snippet=desc,
                engagement_score=42.0,
                matched_query=feed["label"],
                published_at=pub,
                raw={"feed_url": feed["url"]},
            )
            signals.append(_boost_regulatory_pain(sig))
    except Exception:
        return []
    return signals


async def _fetch_federal_register_api(
    client: httpx.AsyncClient,
    max_items: int = 8,
) -> list[dict[str, Any]]:
    """Query the official Federal Register of Legislation public v1 API for new Acts/Rules."""
    url = "https://api.prod.legislation.gov.au/v1/titles"
    params = {
        "$filter": "isInForce eq true",
        "$orderby": "makingDate desc",
        "$top": str(max_items),
    }
    signals: list[dict[str, Any]] = []
    try:
        resp = await client.get(url, params=params, headers=HEADERS)
        if resp.status_code != 200:
            return signals
        data = resp.json()
        rows = data.get("value") if isinstance(data, dict) else []
        for row in rows[:max_items]:
            leg_id = str(row.get("id") or "").strip()
            title = str(row.get("name") or leg_id).strip()
            if not title:
                continue
            link = f"https://www.legislation.gov.au/{leg_id}" if leg_id else "https://www.legislation.gov.au/"
            collection = str(row.get("collection") or "Commonwealth Legislation")
            making_date = str(row.get("makingDate") or "")
            sig = make_signal(
                source="au_legislation",
                source_category="au_regulatory",
                title=f"[Federal Register] {title}",
                url=link,
                snippet=f"Collection: {collection}. In-force Commonwealth instrument made {making_date}. Monitor for mandatory B2B compliance workflow obligations.",
                engagement_score=38.0,
                matched_query="Federal Register of Legislation API",
                published_at=making_date,
                raw={"id": leg_id, "collection": collection},
            )
            signals.append(_boost_regulatory_pain(sig, base_boost=12.0))
    except Exception:
        return []
    return signals


async def _fetch_austender_ocds(
    client: httpx.AsyncClient,
    lookback_days: int = 14,
    max_items: int = 10,
) -> list[dict[str, Any]]:
    """Query the official AusTender Open Contracting Data Standard (OCDS) API."""
    now = datetime.now(timezone.utc)
    start = (now - timedelta(days=lookback_days)).strftime("%Y-%m-%dT00:00:00Z")
    end = now.strftime("%Y-%m-%dT23:59:59Z")
    url = f"https://api.tenders.gov.au/ocds/findByDates/contractPublished/{start}/{end}"
    signals: list[dict[str, Any]] = []
    try:
        resp = await client.get(url, headers=HEADERS)
        if resp.status_code != 200:
            return signals
        payload = resp.json()
        releases = payload.get("releases") if isinstance(payload, dict) else []
        for rel in releases[:max_items]:
            ocid = str(rel.get("ocid") or "")
            tender = rel.get("tender") or {}
            buyer = (rel.get("buyer") or {}).get("name") or "Australian Government"
            title = str(tender.get("title") or rel.get("id") or "AusTender Contract Notice").strip()
            desc = str(tender.get("description") or "")
            val = tender.get("value") or {}
            amt = val.get("amount")
            ccy = val.get("currency") or "AUD"
            val_str = f" Value: {ccy} {amt:,.0f}." if isinstance(amt, (int, float)) else ""
            link = f"https://www.tenders.gov.au/Cn/Show/{ocid}" if ocid else "https://www.tenders.gov.au/"
            sig = make_signal(
                source="au_austender",
                source_category="au_procurement",
                title=f"[AusTender] {title} ({buyer})",
                url=link,
                snippet=f"{buyer}.{val_str} {desc}".strip(),
                engagement_score=44.0,
                matched_query="AusTender OCDS API",
                published_at=str(rel.get("date") or ""),
                raw={"ocid": ocid, "buyer": buyer, "value": val},
            )
            signals.append(_boost_regulatory_pain(sig, base_boost=10.0))
    except Exception:
        return []
    return signals


async def scrape_au_regulatory_radar() -> list[dict[str, Any]]:
    """Concurrently harvest Tier 1-2 Australian regulatory, statutory, and AusTender OCDS signals."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        coros: list[Any] = [
            *(_fetch_direct_rss(client, feed, max_items=6) for feed in DIRECT_AU_FEEDS),
            _fetch_federal_register_api(client, max_items=8),
            _fetch_austender_ocds(client, lookback_days=14, max_items=10),
            *(
                _fetch_gnews_query(client, q, src, cat, max_items=6)
                for (q, src, cat) in AU_REGULATORY_QUERIES
            ),
        ]
        batches = await asyncio.gather(*coros, return_exceptions=True)

    for batch in batches:
        if isinstance(batch, list):
            for sig in batch:
                u = sig.get("url", "")
                if u and u not in seen:
                    seen.add(u)
                    if sig.get("source_category") == "au_regulatory":
                        sig = _boost_regulatory_pain(sig, base_boost=6.0)
                    results.append(sig)
    return results
