"""Product Hunt RSS feed scraper for newly launched products and cloneable/unbundleable niches."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any
import httpx

from backend.scrapers.base import make_signal

PH_FEED_URL = "https://www.producthunt.com/feed"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


async def scrape_producthunt(limit: int = 20) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        resp = await client.get(PH_FEED_URL, headers={"User-Agent": "SoloVC-Scout/1.0"})
        resp.raise_for_status()
        root = ET.fromstring(resp.text)

    entries = root.findall("atom:entry", ATOM_NS) or root.findall(".//item")
    for entry in entries[:limit]:
        title_el = entry.find("atom:title", ATOM_NS)
        if title_el is None:
            title_el = entry.find("title")
        link_el = entry.find("atom:link", ATOM_NS)
        url = ""
        if link_el is not None:
            url = link_el.attrib.get("href") or (link_el.text or "")
        else:
            l2 = entry.find("link")
            url = (l2.text or "") if l2 is not None else ""

        content_el = entry.find("atom:content", ATOM_NS)
        if content_el is None:
            content_el = entry.find("description")
        pub_el = entry.find("atom:published", ATOM_NS)
        if pub_el is None:
            pub_el = entry.find("pubDate")
        author_el = entry.find("atom:author/atom:name", ATOM_NS)

        title = (title_el.text or "").strip() if title_el is not None else ""
        if not title or not url:
            continue

        results.append(
            make_signal(
                source="producthunt",
                source_category="product_gaps",
                title=title,
                url=url,
                snippet=(content_el.text or "") if content_el is not None else "",
                author=(author_el.text or "") if author_el is not None else "",
                engagement_score=25.0,
                matched_query="producthunt:feed",
                published_at=(pub_el.text or "") if pub_el is not None else "",
                raw={"feed": PH_FEED_URL},
            )
        )
    return results
