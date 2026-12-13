"""Shared utilities and pain-point scoring for online signal scrapers."""

from __future__ import annotations

import html
import re
from typing import Any

HIGH_INTENT_PHRASES = [
    ("would pay", 22),
    ("willing to pay", 24),
    ("looking for a tool", 18),
    ("looking for software", 18),
    ("alternative to", 16),
    ("hate paying", 20),
    ("overpriced", 18),
    ("manual process", 18),
    ("spreadsheet", 14),
    ("hours every week", 20),
    ("tedious", 14),
    ("automate", 14),
    ("automation", 12),
    ("switched from", 16),
    ("anyone know a tool", 18),
    ("workflow", 10),
    ("invoice", 12),
    ("compliance", 14),
    ("agency", 12),
    ("solo founder", 14),
    ("bootstrapped", 12),
    ("mrr", 14),
    ("arr", 12),
    ("profitable", 14),
    ("cash flow", 14),
    ("niche", 10),
    ("b2b", 12),
    ("saas", 10),
    ("ai agent", 12),
    ("creator", 10),
    ("onlyfans", 12),
    ("adult", 10),
    ("chargeback", 16),
    ("dmca", 16),
    ("lead gen", 14),
    ("cold email", 12),
    ("bookkeeping", 14),
    ("audit", 12),
    ("scraping", 12),
    ("api", 8),
]


def clean_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def compute_pain_score(title: str, snippet: str = "", engagement: float = 0.0) -> float:
    """Deterministic 0-100 commercial pain & opportunity signal score."""
    blob = f"{title} {snippet}".lower()
    score = 22.0
    for phrase, weight in HIGH_INTENT_PHRASES:
        if phrase in blob:
            score += weight
    if "?" in title:
        score += 6.0
    if any(k in blob for k in ("$", "usd", "/mo", "per month", "pricing", "subscription")):
        score += 10.0
    if engagement > 0:
        score += min(18.0, (engagement ** 0.5) * 2.2)
    return round(min(99.0, score), 1)


def make_signal(
    *,
    source: str,
    source_category: str,
    title: str,
    url: str,
    snippet: str = "",
    author: str = "",
    engagement_score: float = 0.0,
    matched_query: str = "",
    published_at: str = "",
    raw: dict[str, Any] | None = None,
) -> dict[str, Any]:
    clean_title = clean_html(title)[:280]
    clean_snip = clean_html(snippet)[:1000]
    return {
        "source": source,
        "source_category": source_category,
        "title": clean_title,
        "url": url.strip(),
        "snippet": clean_snip,
        "author": author[:100],
        "engagement_score": round(float(engagement_score), 1),
        "pain_score": compute_pain_score(clean_title, clean_snip, engagement_score),
        "matched_query": matched_query,
        "published_at": published_at,
        "raw": raw or {},
    }
