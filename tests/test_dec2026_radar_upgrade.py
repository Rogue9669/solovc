"""Unit & Playwright UI smoke tests for SoloVC Tier 1-4 Radar & Dec 2026 Upgrade."""

from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.scrapers.au_regulatory_radar import (
    _fetch_austender_ocds,
    _fetch_direct_rss,
    _fetch_federal_register_api,
    get_au_regulatory_feed_manifest,
)
from backend.scrapers.ecosystem_gaps import (
    _fetch_arctic_shift_subreddit,
    get_ecosystem_gap_feed_manifest,
)
from backend.vetting.dec2026_upgrade_catalog import (
    DEC2026_LIVE_SIGNALS,
    DEC2026_STAGE2_DEALS,
)


def test_manifests_cover_all_tier1_to_tier4_feeds():
    au_names = {f["name"] for f in get_au_regulatory_feed_manifest()}
    assert {"au_austrac", "au_oaic", "au_tga", "au_accc", "au_legislation", "au_austender"} <= au_names

    eco_names = {f["name"] for f in get_ecosystem_gap_feed_manifest()}
    assert {
        "reddit_arctic_shift",
        "shopify_xero_gaps",
        "vc_rfs_consensus",
        "ai_infra_finops",
        "micro_pe_deals",
        "ad_library_winners",
    } <= eco_names


def test_direct_rss_parser_handles_tga_style_xml():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel>
      <item>
        <title>TGA issues infringement notices totalling $126,720 for unlawful advertising</title>
        <link>https://www.tga.gov.au/news/example</link>
        <description>Cosmetic injectables enforcement action.</description>
        <pubDate>Thu, 10 Dec 2026 01:00:00 GMT</pubDate>
      </item>
    </channel></rss>"""
    resp = MagicMock(status_code=200, text=xml)
    client = MagicMock()
    client.get = AsyncMock(return_value=resp)

    out = asyncio.run(
        _fetch_direct_rss(
            client,
            {"name": "au_tga", "label": "TGA RSS", "url": "https://www.tga.gov.au/rss.xml", "category": "au_regulatory"},
        )
    )
    assert len(out) == 1
    assert out[0]["source"] == "au_tga"
    assert out[0]["pain_score"] >= 50.0


def test_federal_register_and_austender_ocds_parsers():
    fr_resp = MagicMock(status_code=200)
    fr_resp.json.return_value = {
        "value": [{"id": "C2026A00099", "name": "AML/CTF Transitional Rules 2026", "collection": "Act", "makingDate": "2026-11-18"}]
    }
    ocds_resp = MagicMock(status_code=200)
    ocds_resp.json.return_value = {
        "releases": [
            {
                "ocid": "ocds-test-001",
                "date": "2026-12-10T00:00:00Z",
                "buyer": {"name": "Department of Finance"},
                "tender": {"title": "Cloud Compliance Audit Panel", "description": "SME panel", "value": {"amount": 450000, "currency": "AUD"}},
            }
        ]
    }
    client = MagicMock()
    client.get = AsyncMock(side_effect=[fr_resp, ocds_resp])

    fr_out = asyncio.run(_fetch_federal_register_api(client))
    ocds_out = asyncio.run(_fetch_austender_ocds(client))
    assert len(fr_out) == 1 and fr_out[0]["source"] == "au_legislation"
    assert len(ocds_out) == 1 and ocds_out[0]["source"] == "au_austender"
    assert "450,000" in ocds_out[0]["snippet"]


def test_arctic_shift_reddit_parser():
    resp = MagicMock(status_code=200)
    resp.json.return_value = {
        "data": [
            {
                "title": "Xero price hike again - what are small Aussie businesses switching to?",
                "permalink": "/r/AusFinance/comments/abc123/xero_price_hike/",
                "selftext": "Paying $100/mo for 2 staff is ridiculous.",
                "author": "au_founder",
                "score": 84,
                "num_comments": 42,
                "created_utc": 1796900000,
            }
        ]
    }
    client = MagicMock()
    client.get = AsyncMock(return_value=resp)

    out = asyncio.run(_fetch_arctic_shift_subreddit(client, "AusFinance", "Xero"))
    assert len(out) == 1
    assert out[0]["source"] == "reddit_arctic_shift"
    assert "reddit.com/r/AusFinance" in out[0]["url"]


def test_dec2026_catalog_integrity_and_docs_output():
    assert len(DEC2026_STAGE2_DEALS) >= 12
    assert len(DEC2026_LIVE_SIGNALS) >= 16
    titles = [d["title"] for d in DEC2026_STAGE2_DEALS]
    assert len(titles) == len(set(titles))
    for deal in DEC2026_STAGE2_DEALS:
        assert deal["diligence_depth"] == "deep_vc"
        assert "STAGE-2 LIVE VC VERIFICATION (DEC 2026):" in deal["memo"]["executive_summary"]
        assert len(deal["source_signals"]) >= 1

    docs_html = Path(__file__).resolve().parent.parent / "docs" / "index.html"
    assert docs_html.exists()
    text = docs_html.read_text(encoding="utf-8")
    assert "AU Regulatory Catalyst" in text
    assert "Capital-Backed / Micro-PE" in text
    assert "cap-filter" in text
    assert "au_austender" in text
    assert "plain-english-playbook" in text


def test_plain_english_playbooks_cover_all_opportunities():
    from backend.database import init_db, list_opportunities
    from backend.vetting.plain_english import (
        CUSTOM_PLAIN_ENGLISH,
        build_plain_english_guide,
        classify_market_scope,
        get_built_repo_label,
    )

    init_db()
    opps = list_opportunities()
    assert len(opps) >= 80
    assert len(CUSTOM_PLAIN_ENGLISH) == 16
    assert all(o.get("vetting_engine") != "local-vc-heuristic" for o in opps)
    global_count = sum(1 for o in opps if classify_market_scope(o) == "Global (USD)")
    built_count = sum(1 for o in opps if get_built_repo_label(o.get("title", "")))
    assert global_count >= 40
    assert built_count >= 8
    for opp in opps:
        pg = build_plain_english_guide(opp)
        assert pg["one_liner_money"]
        assert pg["what_it_is"]
        assert pg["who_pays"]
        assert pg["how_they_pay"]
        assert pg["your_profit_math"]
        assert len(pg["step_by_step_build"]) >= 3
        assert pg["your_weekly_job"]
        assert pg["ai_backend_job"]
        assert "email-spoofing lock (email-spoofing lock" not in pg["one_liner_money"]
        assert "small businesss" not in pg["one_liner_money"]


def test_wave3_worldwide_archival_and_ui_controls():
    from backend.database import init_db, list_opportunities
    from backend.vetting.plain_english import build_plain_english_guide, classify_market_scope
    from backend.vetting.wave3_worldwide_catalog import WAVE3_WORLDWIDE_DEALS
    from backend.vetting.wave4_scan_find_sell_catalog import WAVE4_SCAN_FIND_SELL_DEALS

    init_db()
    opps = list_opportunities()
    archived = [o for o in opps if o.get("pipeline_stage") == "archived"]
    active = [o for o in opps if o.get("pipeline_stage") != "archived"]

    assert len(WAVE3_WORLDWIDE_DEALS) == 14
    assert len(WAVE4_SCAN_FIND_SELL_DEALS) == 8
    assert len(archived) >= 89
    assert len(active) == 17
    sfs_active = [o for o in active if o.get("edge_profile") == "Scan-Find-Sell Compliance"]
    assert len(sfs_active) == 8
    for opp in active:
        assert opp["diligence_depth"] == "deep_vc"
        assert classify_market_scope(opp) == "Global (USD)"
        pg = build_plain_english_guide(opp)
        assert pg["one_liner_money"]
        assert pg["what_it_is"]
        assert len(pg["step_by_step_build"]) >= 3
    for opp in sfs_active:
        memo = opp.get("memo") or {}
        assert memo.get("anti_diy_score") is not None
        sfs = memo.get("scan_find_sell") or {}
        assert sfs.get("how_we_scan") and sfs.get("compliance_hook") and sfs.get("why_they_pay_not_diy")

    docs_html = (Path(__file__).resolve().parent.parent / "docs" / "index.html").read_text(encoding="utf-8")
    assert 'data-triage="archived"' in docs_html
    assert 'id="tc-arch"' in docs_html
    assert "solovc_pages_state_v3" in docs_html
    assert "toggleArchive" in docs_html
    assert "Scan-Find-Sell Compliance" in docs_html
    assert "scan-find-sell-box" in docs_html
    assert "antiDiyBadge" in docs_html



