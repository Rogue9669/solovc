"""Wave 4 Worldwide 'Scan-Find-Sell' Compliance Catalog + Wave-3 Deep-Dive Cleanup (Dec 2026).

1. Archives & annotates the 5 failed Wave-3 deep-dive deals with exact Dec 2026 kill-facts (never deletes).
2. Updates the 5 shortlisted Wave-3 deals (now built as Tranche-3 turnkey platforms) + 2 conditional deals
   with live Dec 2026 pivot findings.
3. Publishes 8 brand-new Worldwide 'Scan -> Find -> Sell' compliance opportunities explicitly scored on
   Anti-DIY Stickiness (why prospects PAY us instead of just fixing the violation themselves in 5 minutes!),
   weighting easy-to-DIY issues lower transparently.
"""

from __future__ import annotations

import json
import sqlite3
import time
from typing import Any

from backend.config import DB_PATH
from backend.database import (
    create_scrape_run,
    finish_scrape_run,
    init_db,
    list_opportunities,
    save_opportunity,
    upsert_signals,
)
from backend.scrapers.base import make_signal
from backend.vetting.engine import _normalize_opportunity
from backend.vetting.high_edge_catalog import _card


WAVE3_FAILED_DEEP_DIVES: dict[str, str] = {
    "UK Making Tax Digital (MTD 2027) Dead-Simple Spreadsheet-to-HMRC Bridge (£12/mo)": (
        "DEC 2026 ADVERSARIAL STRESS-TEST (FAILED — ARCHIVED): On 10 Aug 2026, HMRC paused all new MTD for Income Tax "
        "production API approvals while shifting to a controlled-access model (taptax.co.uk). Worse, GOV.UK's official "
        "list already has 187 approved tools including 100% FREE HMRC-recognised bridging software (mytaxdigital.co.uk, "
        "FreeAgent free with Mettle/NatWest)."
    ),
    "Global Automated Flight Mistake-Fare & Business-Class Error Alert Club (Whop / Stripe)": (
        "DEC 2026 ADVERSARIAL STRESS-TEST (FAILED — ARCHIVED): Amadeus permanently shut down its Self-Service pay-as-you-go "
        "flight API on 17 July 2026 (enterprise contracts only) and Kiwi Tequila went invite-only. Scraping Google Flights via "
        "SearchApi/SerpApi ($0.006-$0.075/route) burns hundreds-thousands/mo while Thrifty Traveler, Going.com, and free Secret "
        "Flying own SEO. The Whop $125k/mo surge is influencer-led audiences, not cold ads to a solo bot."
    ),
    "Global Airbnb & STR Listing Revenue-Leak Auditor & AI Makeover (US$49 Instant Checkout)": (
        "DEC 2026 ADVERSARIAL STRESS-TEST (FAILED — ARCHIVED): Rankbreeze already offers URL-paste Photo/Amenities/Review/SEO "
        "audits, AI Listing Writer, search-rank tracking & dynamic pricing for US$9/property/month (Oct-Dec 2026). Airbnb "
        "aggressively blocks headless scrapers and US$3-US$6/click Google Ads cannot profitably acquire US$49 one-off buyers."
    ),
    "SMB Shadow-IT & Unused SaaS/AI Seat Slasher (US$49/mo vs Torii's US$32k/yr)": (
        "DEC 2026 ADVERSARIAL STRESS-TEST (FAILED — ARCHIVED): Ramp and Brex both offer US$0/user/mo free core SaaS spend "
        "visibility. Outside the US, finance managers rarely trust an unknown solo site with raw corporate card CSVs or Google "
        "Workspace Admin OAuth — and buyers who do cancel zombie seats in Week 1 and churn before Month 2."
    ),
    "Japan-to-Global Mercari JP & Yahoo Auctions Arbitrage Bot (Watches, Hi-Fi & Industrial PLCs)": (
        "DEC 2026 ADVERSARIAL STRESS-TEST (FAILED — ARCHIVED): 2026's fee & tariff stack destroys the headline spread: "
        "Buyee/ZenMarket raised fees (¥500-¥800 + 3.5% FX) + US$25-$40 DHL + US de minimis gone (10%-15%+ tariff) + EU ended "
        "€150 duty-free + eBay 13.6% fee + zero Mercari JP returns. Operating from Australia requires double shipping unless "
        "you hire a human inspector inside Japan — not passive AI money."
    ),
}

WAVE3_PIVOT_NOTES: dict[str, str] = {
    "Amazon FBA Zero-Commission Flat-Fee Reimbursement Bot (US$49/mo vs Getida's 25% Cut)": (
        "DEC 2026 PIVOT APPLIED (BUILT AS FBAReclaim): Amazon shifted warehouse lost/damaged payouts to manufacturing cost "
        "with 60-day claim windows (March 2025->2026) and added Jan 2026 price-tier fee cliffs + April 2026 3.5% fuel surcharge. "
        "Launches Day 1 via Seller Central CSV upload (zero 2-4 wk SP-API wait), adds COGS override packets + $10/$15 fee-cliff "
        "auditor, and generates 100% ToS-safe seller-submitted case packets."
    ),
    "EU Digital Product Passport (DPP) & GPSR QR Compliance Generator (Global Sellers -> EU)": (
        "DEC 2026 PIVOT APPLIED (BUILT AS GPSRPass): The 18 Feb 2027 Battery Passport strictly covers EV, LMT (e-bike/e-scooter), "
        "and >2kWh industrial batteries — NOT every small Shopify item. Pivoted to lead with EU GPSR (mandatory TODAY across EVERY "
        "non-food product sold into the EU) + Feb 2027 portable user-replaceable battery rules + hosted QR/embed widget."
    ),
    "On-Demand 3D-Printed Obsolete Replacement Parts & Workshop Hardware (Craftcloud -> eBay/Etsy)": (
        "DEC 2026 PIVOT APPLIED (BUILT AS PartForge): Craftcloud is a manual quoting marketplace (no automated dropship API). "
        "Pivoted to a dual-rail engine: (A) API-connected 3DAPI/Slant 3D/ShipStation fulfillment strictly on US$35-US$95 specialty "
        "parts + (B) 95%-margin US$9-US$19 instant parametric OpenSCAD/STL digital downloads with Etsy 2025 originality provenance."
    ),
    "US-to-Europe Meta-Ads CPM Arbitrage DTC Cloning (Germany $9 / France $7 vs US $17 CPM!)": (
        "DEC 2026 STRESS-TEST NOTE (HOLD / HIGH-OPEX): 45%-55% DE/FR CPM spread is verified real, but requires €10k+ physical "
        "e-com ops before Order #1: EU Responsible Person (GPSR), German LUCID, EU OSS/IOSS VAT (4-8 wks), PayPal/Klarna, "
        "Directive 2023/2673 1-click withdrawal button, and strict non-apparel SKU selection to avoid Germany's 24% return rate."
    ),
    "Global Niche B2B Intent-Data & Signal-CSV Storefront (Instant US$49-US$199 Card Downloads)": (
        "DEC 2026 STRESS-TEST NOTE (CONDITIONAL): Store Leads ($250/mo CSV) & BuiltWith ($295/mo) confirm the price wedge, "
        "but generic lists are dead vs Apollo/Outscraper. Only works for hyper-fresh regulatory/event trigger lists — and is "
        "even stronger powering your own Scan-Find-Sell SaaS pipelines."
    ),
}


WAVE4_SCAN_FIND_SELL_SIGNALS: list[dict[str, Any]] = [
    make_signal(
        source="ai_infra_finops",
        source_category="scan_find_sell_compliance",
        title="PCI DSS 4.0.1 Reqs 6.4.3 & 11.6.1 Mandatory Now: Client-Side Payment Script Inventory & Tamper Logs Failing QSA Audits",
        url="https://www.scriptmonitoring.com/pricing/",
        snippet="Mandatory since 31 March 2025 in every PCI DSS 4.0.1 assessment: merchants MUST maintain continuous automated payment-page script integrity monitoring & monthly QSA evidence packs ($99/mo Pro vs $1,500+/mo enterprise).",
        engagement_score=96.0,
        matched_query="PCI DSS 4.0.1 6.4.3 11.6.1 payment script monitoring",
        published_at="2026-11-07",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="EU E-Invoicing Wave: Germany Jan 2027, Poland KSeF, France Sept 2026/2027 & Belgium Peppol Force Structured XML",
        url="https://invoice-portal.de/blog/four-mandates-1-january-2027/",
        snippet="Germany, Poland, Slovakia & Norway trigger new mandatory B2B e-invoicing obligations on 1 Jan 2027; France small businesses follow Sept 2027. Public Peppol SMP directory exposes unregistered VAT IDs automatically.",
        engagement_score=95.0,
        matched_query="EU e-invoicing mandatory Jan 2027 Germany France Peppol",
        published_at="2026-12-09",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="EU Cyber Resilience Act (CRA): 24-Hr ENISA Vulnerability Reporting Live Since 11 Sept 2026, Full CE/SBOM Mandate 11 Dec 2027",
        url="https://www.itemis.com/en/compliance-intelligence/cyber-resilience-act/",
        snippet="Fines up to €15M or 2.5% global turnover. Applies to every vendor selling software/connected hardware into the EU; public GitHub/vendor pages expose missing security.txt, SBOMs, and 24-hr intake portals.",
        engagement_score=94.0,
        matched_query="EU Cyber Resilience Act Sept 2026 Dec 2027 SBOM ENISA",
        published_at="2026-11-23",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="California AG Bonta + Bipartisan Multi-State AGs Launch Global Privacy Control (GPC) Enforcement Sweep (9 Dec 2026)",
        url="https://oag.ca.gov/news/press-releases/attorney-general-bonta-nationwide-partners-announce-bipartisan-privacy-sweep",
        snippet="Coordinated CA/CO/CT/nationwide AG sweep actively probing websites with Sec-GPC: 1 headers to fine companies whose Meta/Google/TikTok pixels ignore browser opt-out signals.",
        engagement_score=95.0,
        matched_query="California AG Bonta GPC Global Privacy Control sweep Dec 2026",
        published_at="2026-12-09",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="EU Directive 2023/2673 Mandatory Online Withdrawal Button Live Since 19 June 2026 (Global Sellers -> EU Consumers)",
        url="https://www.klgates.com/thought-leadership/New-EU-Withdrawal-Button-Requirement-Practical-Implications-and-Recommendations-for-US-and-Global-Online-Sellers-7-8-2026",
        snippet="Any online store or B2C SaaS selling to EU consumers MUST display a 2-step electronic withdrawal button AND send an automatic durable-medium timestamped receipt.",
        engagement_score=93.0,
        matched_query="EU Directive 2023/2673 withdrawal button June 2026",
        published_at="2026-07-08",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="EU AI Act Article 50 Transparency Live (2 Aug & 2 Dec 2026; EC Guidelines 1 Dec 2026) — Up to €15M / 3% Turnover Fines",
        url="https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations",
        snippet="Enforced by national authorities: AI chatbots must disclose AI interaction and synthetic audio/image/video/text must carry machine-readable C2PA/metadata markings.",
        engagement_score=91.0,
        matched_query="EU AI Act Article 50 transparency guidelines Dec 2026",
        published_at="2026-12-01",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="UK CMA Enforces DMCC Act: £5.1M+ Drip-Pricing Fines (Inc. £4.2M AA Fine), 157 Warning Letters & 3 New Probes (Nov 2026)",
        url="https://renewful.co.uk/guides/dmcc-act-fines-subscription-businesses",
        snippet="CMA can directly fine up to 10% of global turnover for drip pricing, fake reviews, pre-ticked extras & subscription traps — 3 fresh investigations opened 18 Nov 2026.",
        engagement_score=92.0,
        matched_query="UK CMA DMCC Act drip pricing fines Nov 2026",
        published_at="2026-11-25",
    ),
    make_signal(
        source="au_legislation",
        source_category="scan_find_sell_compliance",
        title="EU Anti-Greenwashing 'EmpCo' Directive (EU 2024/825) Live Since 27 Sept 2026: Generic 'Eco-Friendly' & In-House Eco Badges Banned",
        url="https://www.dpp.cloud/blog-en/green-claims-digital-product-passport",
        snippet="Generic environmental terms ('eco-friendly', 'climate-neutral', 'green') and self-made sustainability badges are banned across EU storefronts unless backed by third-party certification.",
        engagement_score=86.0,
        matched_query="EU EmpCo Directive 2024/825 green claims Sept 2026",
        published_at="2026-10-14",
    ),
]


WAVE4_SCAN_FIND_SELL_DEALS: list[dict[str, Any]] = [
    # 1. PCI DSS 4.0.1 Payment-Page Script & Tamper Monitor (Reqs 6.4.3 & 11.6.1) — Anti-DIY: 9.8/10!
    {
        "title": "PCI DSS 4.0.1 Payment-Page Script & Tamper Watcher (Reqs 6.4.3 & 11.6.1 — US$79/mo)",
        "tagline": "Scan WooCommerce, Magento & custom checkout pages worldwide to catch unverified third-party JS scripts failing PCI DSS 4.0.1 — merchants CANNOT DIY Req 11.6.1 because their QSA legally requires continuous external tamper logs!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated Checkout Scanner -> US$49-US$149/mo Hosted Script Inventory, Tamper Alerts & Monthly QSA Evidence PDF",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "5-7 days",
        "time_to_first_dollar_label": "7-14 days",
        "startup_capital_usd": 700,
        "est_monthly_profit_low": 8000,
        "est_monthly_profit_high": 60000,
        "gross_margin_pct": 94,
        "payback_months": 0.4,
        "ltv_cac_ratio": 14.0,
        "human_hours_per_week": 4.0,
        "automation_ratio_pct": 96,
        "memo": {
            "anti_diy_score": 9.8,
            "scan_find_sell": {
                "how_we_scan": "Headless Playwright visits public WooCommerce/Magento/BigCommerce/custom `/checkout` pages across thousands of mid-market stores, records every external `<script>` domain, checks missing `Content-Security-Policy` & `integrity` (SRI) hashes, and flags unverified trackers executing on payment pages.",
                "compliance_hook": "PCI DSS 4.0.1 Requirements **6.4.3 & 11.6.1** became mandatory across every merchant assessment on 31 March 2025 — merchants failing their 2026-2027 annual QSA / acquiring-bank SAQ-A/SAQ-A-EP audit risk monthly non-compliance fines ($5k-$25k) or merchant-account suspension.",
                "why_they_pay_not_diy": "**ANTI-DIY 9.8/10 (Literally Impossible to DIY Once & Walk Away):** Req 11.6.1 explicitly requires an **automated change-and-tamper detection mechanism running at least every 7 days** + a written authorization inventory (Req 6.4.3) + **timestamped monthly audit logs** handed to their QSA auditor. A store owner cannot simply edit HTML once and ignore you — they MUST keep a hosted monitoring subscription running every month to pass PCI!",
            },
            "plain_english": {
                "one_liner_money": "Your bot scans online checkout pages to find hidden scripts failing mandatory PCI DSS 4.0.1 security rules; store owners pay you US$79/mo forever because their card-processor auditor legally requires continuous automated tamper logs they can't DIY.",
                "what_it_is": (
                    "Every business taking credit cards online now has to pass **PCI DSS 4.0.1 Requirements 6.4.3 and 11.6.1** (mandatory in "
                    "2026-2027 audits). It forces them to list every single JavaScript file running on their checkout page AND run an automated "
                    "tamper detector every week so hackers can't inject credit-card skimmers (Magecart). Enterprise tools like Feroot and "
                    "Source Defense charge **US$1,000-US$2,500/month** with sales calls. Your bot scans public checkout pages, shows the owner "
                    "the exact 14 unverified scripts currently loading on their checkout page, and sells a **US$79/month** 1-line watcher + "
                    "1-click Monthly PCI Auditor PDF Pack."
                ),
                "who_pays": "Global WooCommerce, Magento, BigCommerce, and custom-checkout e-commerce merchants & SaaS businesses (US, UK, EU, AU) completing annual PCI SAQ-A / SAQ-A-EP / QSA assessments.",
                "how_they_pay": "Self-serve Stripe/Paddle subscription: US$49/mo (1 domain) · US$79/mo (up to 5 checkout domains + weekly tamper alerts + QSA PDF pack) · US$199/mo (agencies/MSPs).",
                "your_profit_math": "220 merchants at US$79/mo = US$17,380/mo (~A$26,500/mo). Headless scan servers + Stripe fees = ~US$450/mo -> ~US$16,900/mo net profit at ultra-low churn (<2%/mo because PCI audits recur every year!).",
                "step_by_step_build": [
                    "Step 1 (Days 1-3): Build a headless Chrome scanner that loads a checkout URL, logs every executed `<script>` URL, SHA-256 hash, CSP header, and HTTP security headers, and generates a free 'PCI 6.4.3 / 11.6.1 Readiness Grade'.",
                    "Step 2 (Days 4-5): Build the US$79/mo subscriber dashboard: weekly/daily automated script-hash diffing, instant email/Slack tamper alerts when any script changes, a 1-click 'Business Justification' inventory form (Req 6.4.3), and a downloadable Monthly QSA Auditor Evidence PDF.",
                    "Step 3 (Day 6): Add a lightweight 1-line optional CSP-Report-Only / SRI monitor snippet so merchants get real-time browser telemetry alongside external weekly scans.",
                    "Step 4 (Day 7+): Scan 2,000 public WooCommerce/Magento stores daily -> email store IT/founders their exact list of unverified checkout scripts + free scan link -> self-serve US$79/mo card checkout.",
                ],
                "your_weekly_job": "4 hrs/week: Tune scanner queues, review automated outreach replies, and add known safe-vendor descriptions (Stripe.js, Klarna, Cloudflare) to speed up customers' 1-click script justifications.",
                "ai_backend_job": "Scans prospect checkout pages, runs weekly customer hash-diff tamper checks, auto-explains every unknown third-party JS script in plain English, and compiles monthly QSA PDF evidence packs.",
                "main_catch": "Never scrape behind logins or touch cardholder fields — only passively inspect public script tags & HTTP headers on public checkout pages, and frame clearly as automated Req 6.4.3/11.6.1 tooling (not a QSA sign-off).",
            },
            "executive_summary": (
                "The ultimate Scan-Find-Sell compliance SaaS: deterministic public checkout scanning meets an explicit statutory continuous-monitoring mandate that merchants literally CANNOT DIY.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified Nov 2026 (scriptmonitoring.com, centralcsp.com, report-uri.com): PCI DSS 4.0.1 Reqs 6.4.3 & 11.6.1 "
                "became mandatory on 31 March 2025 and are actively failing 2026-2027 merchant assessments. SMB self-serve pricing sits at **US$79-US$99/mo** "
                "(vs US$1,500+/mo enterprise vendors), with near-zero churn because QSAs require unbroken monthly tamper-detection logs."
            ),
            "problem_evidence": {
                "icp": "Global WooCommerce, Magento, BigCommerce & custom-checkout SMBs ($1M-$50M GMV) undergoing PCI DSS 4.0.1 SAQ/QSA assessments.",
                "pain_point": "Acquiring banks & QSAs now demand a justified checkout script inventory + automated 7-day tamper-detection logs; enterprise vendors demand $15k+/yr.",
                "wtp_signal": "US$79/mo is pocket change compared to failing a PCI audit ($5k-$25k/mo processor penalties) or hiring a developer to maintain custom SRI/CSP watchers.",
            },
            "market_sizing": {
                "tam": "1.5M+ mid-market WooCommerce, Magento, and custom-checkout merchants globally subject to PCI DSS 4.0.1.",
                "sam": "250,000+ English-speaking US/UK/EU/AU stores loading third-party scripts on payment pages without enterprise security tooling.",
                "som": "220 subscribers @ US$79/mo = US$17,380/mo (~A$26.5k/mo) solo with <2% monthly churn.",
                "why_now": "2026-2027 is the first full annual audit renewal cycle where QSAs enforce Reqs 6.4.3 & 11.6.1 with zero grace period.",
            },
            "unit_economics": {
                "pricing_model": "Free Public Checkout Script Scan -> US$49/mo Starter · US$79/mo Pro (QSA Evidence Pack) · US$199/mo Agency",
                "cac_estimate": "US$35-US$75 via proactive checkout-scan outreach + exact-match Google Search ('PCI 6.4.3 11.6.1 tool')",
                "ltv_estimate": "US$1,580+ (20+ month retention tied to annual PCI audits)",
                "monthly_burn": "US$180/mo (VPS + Playwright workers + email/Stripe)",
                "breakeven_customers": "3 paying merchants cover 100% of infrastructure!",
            },
            "solo_ai_blueprint": {
                "human_role": "4 hrs/wk: Maintain vendor script knowledge base, monitor outreach conversions & QSA PDF template polish.",
                "ai_agents": [
                    {"role": "Public Checkout Script Scanner", "stack": "Playwright + SHA-256 Hasher + CSP/SRI Header Parser", "task": "Crawls public checkout URLs to build live prospect lists AND run weekly customer tamper diffs."},
                    {"role": "Script Explainer & QSA Evidence Compiler", "stack": "LLM + Deterministic PDF Builder", "task": "Auto-drafts Req 6.4.3 business justifications for detected scripts and generates monthly QSA audit PDFs."},
                ],
            },
            "competition": {
                "incumbents": ["Feroot / Source Defense / Jscrambler ($1,000-$2,500+/mo enterprise)", "ScriptMonitoring ($99/mo Pro)", "cside / Report URI"],
                "wedge": "Proactive outbound scan showing their exact vulnerable checkout scripts + turnkey US$79/mo QSA PDF evidence pack.",
                "moat": "Unbroken historical 12-month tamper-audit logs (high switching cost before annual PCI renewal!).",
            },
            "gtm": {
                "channels": ["Proactive WooCommerce/Magento checkout scanning showing exact unverified scripts", "Exact-match Google Search ('PCI DSS 6.4.3 11.6.1 cheap tool')", "Agency/MSP & QSA auditor referral partnerships (20% recurring rev-share)"],
                "first_10_customers": "Scan 500 US/UK/AU WooCommerce & Magento stores -> send each their exact checkout script count & free PCI 6.4.3 report link -> close 10 at US$79/mo self-serve.",
                "validation_test_7d": "Send 200 personalized checkout-script reports -> require >=8% free-audit clicks and >=3 paid US$79/mo signups.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.9, "Playwright script-hasher + weekly cron diff + QSA PDF + Stripe ships in 5-7 days."),
                "quick_profitability": (9.2, "Immediate US$79/mo MRR from anxious merchants facing annual PCI assessments."),
                "pain_intensity": (9.6, "Failing PCI DSS 4.0.1 risks card-processing suspension or $5k-$25k fines."),
                "willingness_to_pay": (9.5, "US$79/mo vs $1,500/mo enterprise vendors is an instant card swipe."),
                "solo_ai_leverage": (9.6, "96% automated scanning, diffing, alerting, and monthly PDF compilation."),
                "unit_economics": (9.6, "94% gross margin, 14x LTV:CAC, ultra-sticky annual audit lock-in."),
                "distribution_clarity": (9.5, "Deterministic public checkout scan proves the exact violation before pitching."),
                "market_depth": (9.4, "1.5M+ global online merchants subject to PCI DSS 4.0.1."),
                "timing_catalyst": (9.7, "2026-2027 first full enforcement audit cycle with zero grace period."),
                "competitive_wedge": (9.4, "15x cheaper than enterprise tools + zero sales demo required."),
                "retention_quality": (9.8, "ANTI-DIY 9.8/10: Law literally mandates ongoing continuous monitoring & monthly logs!"),
                "defensibility_moat": (9.0, "Continuous 12-month QSA evidence history creates massive switching friction."),
                "platform_regulatory_resilience": (9.5, "100% passive public header/script inspection; zero card data ever touched."),
                "capital_efficiency": (9.5, "~US$700 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Shopify Plus hosted checkout is largely covered by Shopify (SAQ-A), so strictly target self-hosted **WooCommerce, Magento, BigCommerce, PrestaShop, and custom Stripe-Elements checkouts** where merchants directly own 6.4.3 & 11.6.1!",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing (GST-free export).",
                "assumption_ledger": [
                    {"assumption": "WooCommerce/Magento merchants convert at >=1.5% from cold checkout-script vulnerability scans.", "risk_level": "LOW", "how_to_test": "Scan & email 200 mid-market WooCommerce/Magento stores in Week 1."},
                ],
                "kill_criteria": [
                    "Pivot exclusively to MSP/QSA partner white-labeling if direct cold email conversion stays below 0.5% after 500 scans.",
                ],
            },
        },
        "checklist": [
            {"step": "Build Playwright public checkout script-hash & CSP/SRI scanner + instant free PCI 6.4.3/11.6.1 grade", "done": False},
            {"step": "Build weekly cron tamper-diff engine, Req 6.4.3 justification table & 1-click Monthly QSA Evidence PDF", "done": False},
            {"step": "Launch US$49/US$79/US$199 Stripe billing + scan 500 mid-market WooCommerce/Magento stores", "done": False},
            {"step": "Reach out to 30 independent PCI QSA consultants offering 20% recurring partner rev-share", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "PCI DSS 4.0.1 Reqs 6.4.3 & 11.6.1 SMB Pricing & QSA Evidence (Nov 2026)", "url": "https://www.scriptmonitoring.com/pricing/"},
            {"source": "stage2_live_research_2026", "title": "CentralCSP PCI DSS 6.4.3 & 11.6.1 Payment Script Monitoring", "url": "https://centralcsp.com/en/platform/pci-dss/"},
        ],
    },

    # 2. EU E-Invoicing (Germany Jan 2027 / Poland KSeF / France / Belgium Peppol) PDF-to-XML Bridge — Anti-DIY: 9.6/10!
    {
        "title": "EU E-Invoicing (Germany XRechnung Jan 2027 & Peppol) PDF/Stripe-to-XML Bridge (€39/mo)",
        "tagline": "Query the public Peppol Directory by EU VAT ID to find German, French, Belgian & Polish SMEs NOT yet registered — they CANNOT DIY EN 16931 XML schemas or Peppol Access Point routing, so they pay €39/mo forever!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Public Peppol Directory Gap Scan -> €29-€79/mo Drop-In PDF/Stripe -> XRechnung / ZUGFeRD / Peppol XML Converter",
        "scale_tier": "Venture-Scale Solo ($1M+ ARR)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "6-10 days",
        "time_to_first_dollar_label": "10-14 days",
        "startup_capital_usd": 900,
        "est_monthly_profit_low": 8000,
        "est_monthly_profit_high": 65000,
        "gross_margin_pct": 91,
        "payback_months": 0.4,
        "ltv_cac_ratio": 15.0,
        "human_hours_per_week": 4.5,
        "automation_ratio_pct": 95,
        "memo": {
            "anti_diy_score": 9.6,
            "scan_find_sell": {
                "how_we_scan": "Query the **free public Peppol Directory API** (`directory.peppol.eu`) and scan German/Belgian/French SME websites & Stripe/WooCommerce B2B portals to identify VAT-registered businesses that are **NOT yet Peppol-reachable** and still sending flat PDFs.",
                "compliance_hook": "**1 January 2027** triggers Germany's mandatory B2B e-invoicing issuance (XRechnung/ZUGFeRD) + Poland KSeF + Slovakia; Belgium Peppol went mandatory Jan 2026; France SMEs hit **1 Sept 2027** (receiving mandatory since Sept 2026!). Corporate clients legally reject plain PDF invoices!",
                "why_they_pay_not_diy": "**ANTI-DIY 9.6/10 (Impossible in Word/Excel/Stripe):** Generating strict schema-validated **EN 16931 / XRechnung 3.0 / ZUGFeRD XML** and transmitting over a **certified Peppol Access Point** (which we connect wholesale via Storecove/B2Brouter API!) is impossible for a small business to DIY. Once plugged into their Stripe/WooCommerce/PDF flow, they stay subscribed for years!",
            },
            "plain_english": {
                "one_liner_money": "Starting Jan 2027, European B2B buyers legally reject plain PDF invoices — your tool checks the free public Peppol directory to find unregistered EU small businesses and charges €39/mo to auto-convert their Stripe/PDF bills into legal XRechnung/Peppol XML.",
                "what_it_is": (
                    "Across Europe right now, plain PDF invoices are being outlawed for B2B trade: **Belgium (Jan 2026)**, **Poland KSeF "
                    "(2026)**, **France (Sept 2026/2027)**, and **Germany's issuing mandate hitting 1 January 2027** (days away!). Small "
                    "agencies, freelancers, and WooCommerce/Stripe B2B sellers hate switching their entire accounting system to clunky "
                    "enterprise ERP. Your web app lets them drop in any PDF or connect Stripe -> AI extracts the line items -> your backend "
                    "validates strict **EN 16931 / XRechnung / ZUGFeRD XML** and transmits it straight through a wholesale **Peppol Access "
                    "Point API (Storecove/B2Brouter)** for **€39/month**."
                ),
                "who_pays": "German, French, Belgian, Polish & cross-border EU freelancers, agencies, consultants, and Stripe/WooCommerce B2B merchants who invoice EU companies.",
                "how_they_pay": "Self-serve €29/mo (up to 50 e-invoices) · €49/mo (250 e-invoices + Stripe auto-sync) · €99/mo (accountants/multi-entity) via Stripe/Paddle.",
                "your_profit_math": "300 SMEs at €39/mo = €11,700/mo (~A$19,500/mo). Wholesale Peppol API costs ~€0.05-€0.15/invoice (~€400/mo) -> ~A$18,500/mo net profit with massive multi-year retention!",
                "step_by_step_build": [
                    "Step 1 (Days 1-3): Sign up for a wholesale Peppol Access Point API (Storecove or B2Brouter) so you NEVER have to get Peppol-certified yourself — you piggyback on their certified EU Access Point via REST API.",
                    "Step 2 (Days 4-6): Build a free public tool: 'Free XRechnung / EN 16931 XML Validator + Peppol VAT ID Readiness Checker' (instant SEO magnet across Germany, Belgium, France & Poland!).",
                    "Step 3 (Days 7-9): Build the €39/mo self-serve converter: upload any PDF (or connect Stripe webhook) -> validate against official EN 16931 Schematron rules -> output legal ZUGFeRD hybrid PDF/XML & dispatch via Peppol.",
                    "Step 4 (Day 10+): Run your public Peppol Directory checker against public German/Belgian B2B company registries -> message unregistered SMEs offering a free 3-invoice test conversion.",
                ],
                "your_weekly_job": "4.5 hrs/week: Monitor wholesale Peppol delivery status, keep country mandate landing pages fresh (DE/FR/BE/PL), and scale exact-match local-language Google Search ads.",
                "ai_backend_job": "Extracts structured line items from legacy PDFs, validates 100% deterministic EN 16931/XRechnung XML schemas, dispatches via wholesale Peppol API, and archives 10-year compliant XML receipts.",
                "main_catch": "Never build your own Peppol Access Point from scratch (takes 12 months of certification) — strictly wrap an existing certified wholesale API (Storecove / B2Brouter / ecosio) and own the dead-simple Stripe/PDF SMB UX!",
            },
            "executive_summary": (
                "Unstoppable EU-wide statutory rail (Germany Jan 2027 -> France Sept 2027 -> EU ViDA 2030) with public Peppol-directory lead discovery and near-total DIY impossibility.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified Dec 2026 (invoice-portal.de, peppol.nu, zentricsolutions.com): **4 national EU mandates fire on 1 Jan 2027** "
                "(Germany, Poland, Slovakia, Norway), Belgium Peppol is live, and France SMEs follow Sept 2027. Wrapping wholesale Peppol APIs lets a solo founder launch in 10 days!"
            ),
            "problem_evidence": {
                "icp": "EU freelancers, agencies, and Stripe/WooCommerce B2B sellers invoicing German, French, Belgian & Polish corporate buyers.",
                "pain_point": "Corporate clients legally reject flat PDFs; Stripe & legacy billing tools don't natively output certified XRechnung/Peppol XML.",
                "wtp_signal": "Cannot get paid by B2B clients without compliant EN 16931 XML -> €39/mo is an instant non-negotiable business expense.",
            },
            "market_sizing": {
                "tam": "20M+ EU VAT-registered businesses transitioning to mandatory structured e-invoicing (2026-2030 ViDA).",
                "sam": "2M+ German/French/Belgian/Polish micro-SMEs & Stripe B2B merchants not on heavy enterprise ERP.",
                "som": "350 SMEs @ €39/mo = €13,650/mo (~A$22.5k/mo) solo.",
                "why_now": "**1 January 2027** Germany & Poland KSeF deadlines are literally days away!",
            },
            "unit_economics": {
                "pricing_model": "Free EN 16931 Validator & Peppol Lookup -> €29/mo Starter · €49/mo Stripe Auto-Bridge · €99/mo Pro",
                "cac_estimate": "€25-€45 via German/French/English search ads + public Peppol gap scans",
                "ltv_estimate": "€950+ (24+ month operational billing infrastructure lock-in)",
                "monthly_burn": "€250/mo (hosting + wholesale Peppol API minimums)",
                "breakeven_customers": "7 SMEs cover 100% of fixed infrastructure!",
            },
            "solo_ai_blueprint": {
                "human_role": "4.5 hrs/wk: Manage localized DE/FR/EN search ads, wholesale Peppol API webhooks, and accountant partner referrals.",
                "ai_agents": [
                    {"role": "Peppol Directory Gap Prospector", "stack": "Public Peppol Directory API + EU VAT Format Checker", "task": "Identifies VAT-registered EU B2B sellers missing Peppol endpoints."},
                    {"role": "PDF/Stripe-to-EN16931 XML Engine", "stack": "Deterministic XML Schematron Validator + Storecove/B2Brouter API", "task": "Converts legacy PDFs & Stripe invoices into 100% legal XRechnung/ZUGFeRD/Peppol XML automatically."},
                ],
            },
            "competition": {
                "incumbents": ["DATEV / SAP / OpenText (heavy enterprise ERP)", "Full accounting switches (SevDesk/Lexoffice — forces leaving Stripe/existing tools)"],
                "wedge": "Don't switch accounting — keep Stripe or your PDFs and bolt on a €39/mo compliant XRechnung/Peppol bridge in 3 minutes!",
                "moat": "Embedded inside live B2B invoicing cashflow + 10-year XML archive.",
            },
            "gtm": {
                "channels": ["Free 'XRechnung / ZUGFeRD Validator & Peppol Checker' SEO tool (DE/EN/FR)", "Exact-match Google Search ('Stripe XRechnung automatisch', 'PDF zu XRechnung Converter')", "Proactive Peppol-directory gap scans"],
                "first_10_customers": "Launch the free XRechnung XML Validator + Stripe-to-XRechnung plugin and run €250 exact-match German/English search ads in Week 1.",
                "validation_test_7d": "Run €250 Google Search test on 'Stripe XRechnung' / 'PDF to XRechnung' -> verify >=10 paid €29-€49/mo signups.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.4, "Wrapping Storecove/B2Brouter wholesale API + Schematron validator ships in 7-10 days."),
                "quick_profitability": (9.0, "Jan 1, 2027 deadline creates immediate cashflow urgency across Germany & Poland."),
                "pain_intensity": (9.7, "If your invoice isn't EN 16931 XML, your B2B client literally can't pay you!"),
                "willingness_to_pay": (9.4, "€39/mo to keep getting paid on time without migrating accounting systems."),
                "solo_ai_leverage": (9.5, "95% automated XML validation, conversion, and Peppol routing."),
                "unit_economics": (9.5, "91% gross margin, 15x LTV:CAC, multi-year billing infrastructure stickiness."),
                "distribution_clarity": (9.3, "Public Peppol Directory exposes non-registered VAT IDs + huge local search demand."),
                "market_depth": (9.8, "20M+ EU B2B entities rolling into mandatory e-invoicing through 2030."),
                "timing_catalyst": (9.9, "Germany & Poland 1 Jan 2027 mandates fire in days!"),
                "competitive_wedge": (9.3, "Zero-migration Stripe/PDF bridge beats ripping out accounting software."),
                "retention_quality": (9.7, "ANTI-DIY 9.6/10: Certified Peppol Access Point + EN 16931 XML cannot be DIY'd."),
                "defensibility_moat": (9.2, "Live invoice routing + 10-year statutory archive."),
                "platform_regulatory_resilience": (9.4, "Piggybacks on certified wholesale Peppol Access Point APIs."),
                "capital_efficiency": (9.3, "~US$900 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Validate wholesale Peppol Access Point (Storecove/B2Brouter) onboarding terms & per-invoice pricing on Day 1 before writing code, and focus strictly on **Stripe/WooCommerce/PDF-to-XRechnung & Peppol** so you don't compete head-on with full German bookkeeping suites.",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing (GST-free export).",
                "assumption_ledger": [
                    {"assumption": "Stripe/agency B2B sellers in Germany/Belgium/France pay €39/mo for a drop-in XRechnung/Peppol bridge.", "risk_level": "LOW", "how_to_test": "Launch free XRechnung validator + €250 DE/EN search test in Week 1."},
                ],
                "kill_criteria": [
                    "Narrow exclusively to 'Stripe-to-XRechnung/Peppol Plugin' if generic PDF-upload CAC exceeds €60.",
                ],
            },
        },
        "checklist": [
            {"step": "Activate Storecove or B2Brouter wholesale Peppol Access Point sandbox & confirm per-invoice pricing", "done": False},
            {"step": "Launch free public EN 16931 / XRechnung Validator + Peppol Directory VAT-ID Checker", "done": False},
            {"step": "Ship €29/€49/mo Stripe Webhook + PDF-to-XRechnung/ZUGFeRD/Peppol converter & 10-yr XML vault", "done": False},
            {"step": "Run €250 exact-match German/English Google Search test targeting 'Stripe XRechnung' & 'Peppol bridge'", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "Four EU E-Invoicing Mandates Starting 1 Jan 2027 (Dec 9, 2026)", "url": "https://invoice-portal.de/blog/four-mandates-1-january-2027/"},
            {"source": "stage2_live_research_2026", "title": "EU E-Invoicing Mandates 2027 Country Guide (Nov 2026)", "url": "https://www.peppol.nu/en/blog-items/e-invoicing-mandates-2027/"},
        ],
    },

    # 3. US Multi-State Global Privacy Control (GPC) Enforcement & Proof-Log Shield — Anti-DIY: 9.4/10!
    {
        "title": "US Multi-State Global Privacy Control (GPC) Pixel Blocker & AG Proof-Log Shield (US$49/mo)",
        "tagline": "Visit US e-commerce/SaaS sites with Sec-GPC: 1 enabled to catch Meta/TikTok/Google pixels STILL firing illegally (CA/CO/CT AGs just launched a Dec 9, 2026 bipartisan sweep!) — agencies break DIY fixes constantly, so sites pay US$49/mo for our edge guard + daily audit proof!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated Headless Sec-GPC: 1 Violation Scanner -> US$49-US$149/mo Edge Pixel Guard + Daily AG Audit Proof Log",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "4-6 days",
        "time_to_first_dollar_label": "7-10 days",
        "startup_capital_usd": 600,
        "est_monthly_profit_low": 6000,
        "est_monthly_profit_high": 45000,
        "gross_margin_pct": 95,
        "payback_months": 0.3,
        "ltv_cac_ratio": 12.5,
        "human_hours_per_week": 3.5,
        "automation_ratio_pct": 97,
        "memo": {
            "anti_diy_score": 9.4,
            "scan_find_sell": {
                "how_we_scan": "Headless Playwright visits public US DTC/Shopify/SaaS websites with `Sec-GPC: 1` and `navigator.globalPrivacyControl = true` set -> captures live network requests to `connect.facebook.net`, `analytics.tiktok.com`, `googleads.g.doubleclick.net`, and third-party ad cookies STILL firing after GPC opt-out!",
                "compliance_hook": "On **9 December 2026**, California AG Bonta + bipartisan multi-state AGs (CA, CO, CT + 10+ states) announced a **coordinated Global Privacy Control (GPC) enforcement sweep** (`oag.ca.gov`), fining sites up to **$2,500-$7,500 per intentional violation** (Sephora paid $1.2M; Honda paid $632k!).",
                "why_they_pay_not_diy": "**ANTI-DIY 9.4/10 (Agencies Constantly Break It + Regulators Demand Proof):** Even when a dev configures a cookie banner once, marketing agencies constantly inject new Meta/TikTok/Klaviyo/Pinterest scripts via GTM or Shopify apps that ignore `Sec-GPC: 1`. Our **US$49/mo** 1-line GPC Guard script + **daily headless synthetic verification + immutable timestamped AG-defense proof log** catches broken pixels automatically before an AG scanner or plaintiff lawyer does!",
            },
            "plain_english": {
                "one_liner_money": "Your bot visits US websites pretending to be a privacy-protected browser (Sec-GPC: 1), catches Meta & TikTok ad pixels illegally firing anyway, shows the owner video/network proof, and charges US$49/mo for a 1-line auto-blocker + daily proof log.",
                "what_it_is": (
                    "Just days ago (**9 Dec 2026**), California's Attorney General and a nationwide coalition of state AGs launched a massive "
                    "enforcement sweep fining US websites that ignore **Global Privacy Control (GPC)** browser opt-out signals. Most US "
                    "online stores have 8-15 marketing pixels (Meta, TikTok, Google Ads, Pinterest) firing automatically even when GPC is on. "
                    "OneTrust charges **US$600-US$2,000+/month**. Your bot scans US sites with `Sec-GPC: 1` turned on, catches the exact "
                    "leaking pixels in 10 seconds, and sells a **US$49/month** 1-line GPC Blocker + daily automated compliance monitor & "
                    "timestamped audit log."
                ),
                "who_pays": "US Shopify, WooCommerce, DTC e-commerce brands, SaaS companies, and digital agencies with California/Colorado/Connecticut/Texas traffic.",
                "how_they_pay": "Self-serve Stripe subscription: US$49/mo (1 site: GPC guard script + daily synthetic GPC check + AG proof log) · US$149/mo (up to 10 sites / agencies).",
                "your_profit_math": "250 US stores at US$49/mo = US$12,250/mo (~A$18,800/mo) + 30 agencies at US$149/mo (US$4,470/mo) = US$16,720/mo at 95% margin (~A$25k/mo net profit!).",
                "step_by_step_build": [
                    "Step 1 (Days 1-2): Build a headless Playwright GPC Auditor that visits any URL with `Sec-GPC: 1` enabled and outputs a clean red-flag report listing every ad/tracking pixel & cookie that fired anyway (exact domain + timestamp + screenshot!).",
                    "Step 2 (Days 3-4): Build the lightweight 1-line JS GPC Guard (`gpc-shield.js`) that intercepts & suppresses known ad-tech trackers whenever `navigator.globalPrivacyControl === true`, plus exposes a visible 'Your Privacy Choices (GPC Honored)' badge.",
                    "Step 3 (Day 5): Add the daily automated synthetic GPC check & immutable timestamped Proof-Log PDF (alerts the owner immediately via email/Slack if a marketing app starts leaking again!).",
                    "Step 4 (Day 6+): Scan 1,000 US Shopify/DTC stores daily -> email founders their exact leaking Meta/TikTok pixel evidence alongside the Dec 9, 2026 AG sweep press release -> self-serve US$49/mo signup.",
                ],
                "your_weekly_job": "3.5 hrs/week: Keep the ad-tech tracker signature list fresh, review daily prospect scan conversions, and sign up US privacy/Shopify agencies on the US$149/mo plan.",
                "ai_backend_job": "Scans thousands of public US sites with `Sec-GPC: 1`, captures exact network leak evidence, runs daily synthetic compliance checks for subscribers, and emails instant leak alerts.",
                "main_catch": "Don't promise full legal CCPA/CPRA legal counsel — position strictly as an automated **GPC Signal Enforcement, Pixel-Leak Monitor & Audit Proof Log** tool!",
            },
            "executive_summary": (
                "Razor-sharp Scan-Find-Sell play timed directly to the **9 December 2026** California + Multi-State AG bipartisan GPC enforcement sweep.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified via official `oag.ca.gov` press release (**9 Dec 2026**): California, Colorado, Connecticut, and "
                "nationwide AG partners just announced an active coordinated sweep targeting websites ignoring Global Privacy Control (`Sec-GPC: 1`). Catching leaking "
                "Meta/TikTok pixels deterministically in Playwright creates undeniable proof before pitching a US$49/mo continuous guard!"
            ),
            "problem_evidence": {
                "icp": "US DTC e-commerce brands, Shopify/WooCommerce stores, SaaS sites, and marketing agencies serving CA/CO/CT/12+ privacy-law states.",
                "pain_point": "AG investigators and plaintiff law firms literally run automated `Sec-GPC: 1` browser scripts to catch leaking ad pixels and issue $2,500-$7,500/violation demands.",
                "wtp_signal": "US$49/mo vs OneTrust ($600+/mo) or a $50k+ AG settlement is an effortless business-owner swipe.",
            },
            "market_sizing": {
                "tam": "1M+ US commercial websites serving California, Colorado, Connecticut, Oregon, Texas & 15+ state privacy regimes.",
                "sam": "300,000+ US DTC/Shopify/WooCommerce stores running Meta/TikTok/Google pixels without enterprise CMPs.",
                "som": "300 sites @ US$49-US$149/mo = US$16k-US$25k/mo solo.",
                "why_now": "**9 December 2026** bipartisan nationwide AG GPC enforcement sweep just hit the news!",
            },
            "unit_economics": {
                "pricing_model": "Free 10-Second GPC Pixel-Leak Test -> US$49/mo Single Site · US$149/mo Agency (10 Sites)",
                "cac_estimate": "US$25-US$50 via deterministic GPC leak-proof outreach + search ads",
                "ltv_estimate": "US$880+ (18+ month continuous monitoring & guard retention)",
                "monthly_burn": "US$150/mo (VPS + Playwright workers + CDN for 2KB JS guard)",
                "breakeven_customers": "4 paying sites cover 100% of fixed costs!",
            },
            "solo_ai_blueprint": {
                "human_role": "3.5 hrs/wk: Review outreach performance, update tracker domains, recruit US Shopify/marketing agency partners.",
                "ai_agents": [
                    {"role": "Sec-GPC: 1 Network-Leak Scanner", "stack": "Playwright + Network Request Inspector", "task": "Tests public US sites with GPC enabled and logs exact leaking ad-tech requests."},
                    {"role": "Continuous GPC Monitor & Proof Logger", "stack": "FastAPI + Daily Cron + Signed Audit PDF", "task": "Re-verifies subscriber sites daily and alerts immediately if a new GTM tag leaks."},
                ],
            },
            "competition": {
                "incumbents": ["OneTrust / TrustArc ($600-$2,000+/mo enterprise)", "Generic cookie banners (often misconfigured — still leak Meta/TikTok pixels on first load!)"],
                "wedge": "Proves their *existing* banner is still leaking pixels under `Sec-GPC: 1` + fixes & monitors continuously for US$49/mo!",
                "moat": "Embedded guard script + historical daily compliance proof log.",
            },
            "gtm": {
                "channels": ["Automated `Sec-GPC: 1` scans of US Shopify/DTC stores showing exact leaking pixels", "Exact-match Google Search ('Global Privacy Control compliance Shopify', 'GPC pixel blocker')", "US digital agency partner program (protect all client stores under one US$149/mo dashboard)"],
                "first_10_customers": "Scan 400 US DTC brands -> email exact `Sec-GPC: 1` leaking pixel list + Dec 9, 2026 CA AG sweep link -> convert 10+ on US$49/mo self-serve.",
                "validation_test_7d": "Send 200 live GPC leak reports -> verify >=10% free-report opens and >=4 paid US$49/mo activations.",
            },
            "scorecard": _card({
                "ease_of_setup": (9.2, "Playwright `Sec-GPC: 1` scanner + 2KB JS guard + daily cron ships in 4-6 days."),
                "quick_profitability": (9.3, "Dec 9, 2026 AG sweep creates immediate fear & urgency right now."),
                "pain_intensity": (9.3, "Real AG fines ($632k-$1.2M) + CIPA/wiretap pixel lawsuits."),
                "willingness_to_pay": (9.2, "US$49/mo vs OneTrust $600+/mo."),
                "solo_ai_leverage": (9.7, "97% automated scanning, monitoring, and alerting."),
                "unit_economics": (9.6, "95% gross margin, 12.5x LTV:CAC."),
                "distribution_clarity": (9.6, "Deterministic network proof of illegal pixel firing before you ever email them!"),
                "market_depth": (9.6, "300k+ US DTC/SaaS sites running Meta/TikTok/Google pixels."),
                "timing_catalyst": (9.8, "Bipartisan CA/CO/CT AG GPC sweep announced 9 Dec 2026 (2 weeks ago!)."),
                "competitive_wedge": (9.3, "Catches leaks that standard cookie banners miss + continuous daily proof log."),
                "retention_quality": (9.4, "ANTI-DIY 9.4/10: Agencies add pixels monthly; continuous monitoring + proof log prevents silent regressions."),
                "defensibility_moat": (8.8, "Live JS guard + unbroken daily AG-defense audit history."),
                "platform_regulatory_resilience": (9.5, "100% passive public browser inspection; strictly lawful compliance tooling."),
                "capital_efficiency": (9.6, "~US$600 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Shopify's native Customer Privacy API handles basic GPC if properly configured, so target **WooCommerce, Webflow, custom React/Next.js, and Shopify stores with hardcoded/GTM third-party pixels** that demonstrably FAIL your live `Sec-GPC: 1` scan!",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing.",
                "assumption_ledger": [
                    {"assumption": ">=40% of mid-market US DTC/SaaS sites leak at least 1 ad pixel under `Sec-GPC: 1`.", "risk_level": "LOW", "how_to_test": "Run Playwright GPC scan across 100 US Shopify/WooCommerce stores in Day 1."},
                ],
                "kill_criteria": [
                    "Pivot to US agency white-label monitoring if direct brand conversion is <1% after 300 scan emails.",
                ],
            },
        },
        "checklist": [
            {"step": "Build Playwright `Sec-GPC: 1` network-leak detector + free instant visual report", "done": False},
            {"step": "Build 2KB `gpc-shield.js` edge tracker suppressor + daily synthetic re-checker + AG Proof-Log PDF", "done": False},
            {"step": "Launch US$49/US$149 Stripe checkout & scan 400 US DTC/SaaS domains", "done": False},
            {"step": "Pitch 25 US Shopify/GTM agencies on white-label multi-client GPC monitoring", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "CA AG Bonta + Bipartisan Nationwide AG GPC Privacy Sweep (Dec 9, 2026)", "url": "https://oag.ca.gov/news/press-releases/attorney-general-bonta-nationwide-partners-announce-bipartisan-privacy-sweep"},
        ],
    },

    # 4. EU Cyber Resilience Act (CRA) 24-Hr ENISA Reporting & Live SBOM/VEX Vault — Anti-DIY: 9.5/10!
    {
        "title": "EU Cyber Resilience Act (CRA) 24-Hr ENISA Reporting & Automated SBOM/VEX Vault (€99/mo)",
        "tagline": "Scan commercial GitHub/WordPress/IoT/SaaS vendors selling into the EU for missing security.txt, SBOMs & 24-hr vulnerability intake (mandatory since 11 Sept 2026; full CE/technical file 11 Dec 2027) — impossible to DIY per release!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated Public Vendor/Repo Scan -> €79-€199/mo Hosted CRA Vulnerability Portal, CI SBOM/KEV Matcher & ENISA 24h Exporter",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "6-8 days",
        "time_to_first_dollar_label": "10-14 days",
        "startup_capital_usd": 700,
        "est_monthly_profit_low": 7000,
        "est_monthly_profit_high": 55000,
        "gross_margin_pct": 94,
        "payback_months": 0.4,
        "ltv_cac_ratio": 14.5,
        "human_hours_per_week": 4.0,
        "automation_ratio_pct": 95,
        "memo": {
            "anti_diy_score": 9.5,
            "scan_find_sell": {
                "how_we_scan": "Scan public commercial software/plugin/IoT vendor websites, GitHub releases, and `/.well-known/security.txt` endpoints across EU & global vendors selling digital products into the EU -> flag missing RFC 9116 `security.txt`, missing public vulnerability disclosure portal, and missing CycloneDX/SPDX SBOM manifests.",
                "compliance_hook": "**EU Cyber Resilience Act (CRA):** **11 September 2026** activated mandatory **24-hour early-warning / 72-hour ENISA CSIRT reporting** for actively exploited vulnerabilities; **11 December 2027** brings full CE-marking + technical documentation (**fines up to €15M or 2.5% global turnover**!).",
                "why_they_pay_not_diy": "**ANTI-DIY 9.5/10 (Continuous Lifecycle Mandate):** CRA legally requires continuous **SBOM generation on every software release**, daily matching of every dependency against **CISA KEV / EUVD actively exploited CVEs** (so you don't miss the 24-hour ENISA clock!), a hosted vulnerability intake portal, and pre-formatted ENISA/CSIRT incident filings. Small software/hardware makers cannot maintain that pipeline manually — they pay €99/mo forever!",
            },
            "plain_english": {
                "one_liner_money": "Your bot scans software, WordPress plugin, and smart-device makers selling into Europe to flag missing EU Cyber Resilience Act reporting setup (mandatory since Sept 2026); they pay €99/mo for automated SBOM tracking, 24-hr CVE alerts, and ENISA report exports.",
                "what_it_is": (
                    "Since **11 September 2026**, any company anywhere in the world selling software, desktop apps, WordPress/commercial "
                    "plugins, or connected hardware into Europe must report actively exploited security bugs to **ENISA within 24 hours** — "
                    "and by **11 December 2027** they must maintain full SBOMs (Software Bill of Materials) and CRA technical files or risk "
                    "up to **€15M fines** and EU market bans. Small 5-to-100 person software & hardware teams have zero compliance staff. "
                    "Your SaaS plugs into GitHub/GitLab in 2 minutes, auto-generates CycloneDX SBOMs on every release, watches CISA KEV/EUVD "
                    "24/7 for actively exploited bugs, hosts their public Vulnerability Disclosure Portal, and outputs 1-click ENISA 24h/72h "
                    "notification packets for **€99/month**."
                ),
                "who_pays": "Global & EU commercial software vendors, WordPress/Shopify plugin studios, desktop/mobile app makers, and IoT/connected-hardware SMEs selling into the EU.",
                "how_they_pay": "Self-serve Stripe/Paddle subscription: €79/mo (up to 3 products) · €149/mo (10 products + CI GitHub Action + CRA Annex VII Technical File builder) · €299/mo (enterprise/hardware).",
                "your_profit_math": "180 software/IoT vendors at €99/mo avg = €17,820/mo (~A$29,500/mo). Cloud hosting + free OSV/NVD/CISA KEV feeds = ~€220/mo -> ~A$29,000/mo net profit at 94% margin!",
                "step_by_step_build": [
                    "Step 1 (Days 1-3): Build a free public 'EU CRA Readiness Scanner' (checks `/.well-known/security.txt`, public vulnerability disclosure link, and lets devs paste a `package.json`/`requirements.txt`/SBOM to check active CISA KEV/EUVD exposures in 10 seconds).",
                    "Step 2 (Days 4-6): Build the €99/mo hosted platform: GitHub Action generating CycloneDX SBOMs automatically on every release, daily free OSV.dev + CISA KEV + EUVD vulnerability matcher, hosted `security.yourdomain.com` disclosure intake portal, and 1-click ENISA 24h/72h/14d report generator.",
                    "Step 3 (Day 7): Add the CRA Technical Documentation & CE Declaration of Conformity template generator ready for the 11 Dec 2027 full deadline.",
                    "Step 4 (Day 8+): Scan 1,000 commercial WordPress/Shopify/SaaS/IoT vendor domains missing `security.txt` & CRA pages -> email CTOs/founders their free CRA gap score + Sept 2026 / Dec 2027 timeline.",
                ],
                "your_weekly_job": "4 hrs/week: Keep ENISA CSIRT reporting schemas updated as EU publishes templates, monitor automated vendor scans, and publish CRA dev guides.",
                "ai_backend_job": "Scans vendor domains, matches customer SBOMs against free OSV/CISA KEV/EUVD feeds 24/7, triggers 24-hr early-warning countdown alerts, and drafts ENISA incident reports & VEX advisories.",
                "main_catch": "Free open-source SBOM CLI tools (`syft`, `trivy`) exist — you win because busy SMB CTOs don't want to wire up CI storage, 24-hr KEV alerting, hosted vulnerability portals, and ENISA/CE documentation themselves!",
            },
            "executive_summary": (
                "High-ARPU, ultra-sticky B2B DevSecOps compliance SaaS riding two huge EU statutory deadlines: 11 Sept 2026 (live now!) and 11 Dec 2027 (full CE/SBOM).\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified Nov-Dec 2026 (digital-strategy.ec.europa.eu, itemis.com, boettcher.law): CRA 24h/72h ENISA reporting "
                "went live **11 September 2026** and full CE/SBOM/technical file obligations hit **11 December 2027** with fines up to **€15M or 2.5% turnover** — binding "
                "NON-EU software & connected-hardware vendors selling into the EU."
            ),
            "problem_evidence": {
                "icp": "5-150 person software, plugin, industrial-software, and IoT hardware companies selling into the EU.",
                "pain_point": "24-hour ENISA reporting is live now and full CE/SBOM compliance hits Dec 2027; enterprise security platforms cost €20k-€60k/yr.",
                "wtp_signal": "€99/mo self-serve is 20x cheaper than enterprise AppSec suites and protects EU market access.",
            },
            "market_sizing": {
                "tam": "500,000+ global software & connected-hardware vendors distributing digital products in the EU.",
                "sam": "120,000+ SMB software/plugin/IoT makers without dedicated Product Security / CRA teams.",
                "som": "180 vendors @ €99/mo = €17,820/mo (~A$29.5k/mo) solo.",
                "why_now": "Sept 2026 reporting just went live and 2027 is the mandatory build-out year before the **11 Dec 2027** CE deadline!",
            },
            "unit_economics": {
                "pricing_model": "Free CRA Readiness & SBOM KEV Check -> €79/mo Starter · €149/mo Pro · €299/mo Hardware/Multi-Product",
                "cac_estimate": "€45-€90 via automated `security.txt`/vendor scans + exact-match developer search ads",
                "ltv_estimate": "€2,100+ (22+ month continuous lifecycle retention mandated by CRA)",
                "monthly_burn": "€180/mo (VPS + Postgres/SQLite + free OSV.dev/CISA KEV/EUVD feeds)",
                "breakeven_customers": "3 vendors cover 100% of fixed costs!",
            },
            "solo_ai_blueprint": {
                "human_role": "4 hrs/wk: Keep ENISA reporting templates aligned with official EU releases, manage GitHub Marketplace listing & B2B outreach.",
                "ai_agents": [
                    {"role": "Public Vendor CRA Readiness Prospector", "stack": "HTTP/.well-known/security.txt Scanner + Commercial Software Index", "task": "Identifies commercial software/IoT vendors selling to EU lacking CRA disclosure portals."},
                    {"role": "Continuous SBOM & 24-Hr KEV/EUVD Watcher", "stack": "GitHub Action (CycloneDX) + OSV.dev / CISA KEV API + ENISA Packet Builder", "task": "Monitors customer SBOMs 24/7 and pre-populates 24h/72h ENISA reports if a dependency hits KEV."},
                ],
            },
            "competition": {
                "incumbents": ["Snyk / Veracode / FOSSA ($15k-$50k+/yr enterprise)", "Manual `syft`/`trivy` scripts (no hosted portal, no ENISA 24h workflow, no CE Technical File)"],
                "wedge": "Purpose-built for EU CRA (24h ENISA + hosted disclosure portal + Dec 2027 CE Technical File) at €79-€149/mo self-serve.",
                "moat": "Embedded in CI/CD releases + hosted public vulnerability portal + 5-year CRA technical archive.",
            },
            "gtm": {
                "channels": ["Proactive `/.well-known/security.txt` & CRA gap scans of commercial software/plugin vendors", "GitHub Marketplace app ('EU CRA SBOM & 24h ENISA Guard')", "Exact-match search ('EU Cyber Resilience Act SBOM tool', 'CRA compliance SMB')"],
                "first_10_customers": "List free GitHub Action + scan 300 commercial WordPress/SaaS/IoT vendors selling in EUR -> convert 10 on €79-€149/mo.",
                "validation_test_7d": "Launch free CRA SBOM/KEV Checker + outreach to 150 commercial software founders -> require >=5 paid activations.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.5, "CycloneDX parser + free OSV/CISA KEV API + hosted portal + ENISA template ships in 6-8 days."),
                "quick_profitability": (8.9, "High €79-€199/mo ARPU means just 25 customers = €3k+/mo immediately."),
                "pain_intensity": (9.4, "€15M / 2.5% turnover penalties + blocked EU CE marking by Dec 2027."),
                "willingness_to_pay": (9.4, "Software/hardware CTOs gladly swipe €99/mo vs spending 40 engineering hours."),
                "solo_ai_leverage": (9.5, "95% automated CI scanning, KEV matching, and document generation."),
                "unit_economics": (9.6, "94% gross margin, 14.5x LTV:CAC."),
                "distribution_clarity": (9.1, "Public `security.txt` + GitHub Marketplace + high-intent search."),
                "market_depth": (9.3, "500k+ global digital-product vendors selling into Europe."),
                "timing_catalyst": (9.8, "Reporting live Sept 2026; entire 2027 is the race to the 11 Dec 2027 CE deadline."),
                "competitive_wedge": (9.3, "CRA-native SMB workflow at 1/20th enterprise AppSec cost."),
                "retention_quality": (9.6, "ANTI-DIY 9.5/10: CRA requires continuous lifecycle SBOM & 24-hr monitoring for 5+ years."),
                "defensibility_moat": (9.2, "CI/CD pipeline lock-in + hosted public vulnerability disclosure URL."),
                "platform_regulatory_resilience": (9.6, "100% lawful developer DevSecOps SaaS."),
                "capital_efficiency": (9.4, "~US$700 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Pure cloud SaaS (with no downloadable client/on-prem component) is generally outside CRA unless paired with a digital product — strictly target **downloadable software, WordPress/Shopify/CMS plugins, mobile/desktop apps, SDKs, and connected IoT hardware** where CRA unequivocally applies!",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing.",
                "assumption_ledger": [
                    {"assumption": "Commercial plugin/desktop/IoT SMEs pay €79-€149/mo for turnkey CRA SBOM + ENISA reporting.", "risk_level": "LOW", "how_to_test": "Publish GitHub Action + scan 150 commercial EU/global software vendors in Week 1."},
                ],
                "kill_criteria": [
                    "Focus strictly on IoT/embedded hardware + industrial software OEMs if indie software plugin willingness-to-pay is below €49/mo.",
                ],
            },
        },
        "checklist": [
            {"step": "Build free EU CRA Readiness Scanner (`security.txt` + CycloneDX/package.json KEV checker)", "done": False},
            {"step": "Ship GitHub Action SBOM uploader + daily OSV.dev/CISA KEV/EUVD 24-hr countdown alerter", "done": False},
            {"step": "Build hosted Vulnerability Disclosure Portal + 1-click ENISA 24h/72h & Dec 2027 CE Technical File exporter", "done": False},
            {"step": "Scan 300 commercial plugin/desktop/IoT vendors & publish on GitHub Marketplace", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "European Commission: Cyber Resilience Act Reporting Live 11 Sept 2026", "url": "https://commission.europa.eu/news-and-media/news/safer-and-more-secure-digital-products-2026-09-11_en"},
            {"source": "stage2_live_research_2026", "title": "EU CRA Compliance Roadmap to 11 Dec 2027 (itemis)", "url": "https://www.itemis.com/en/compliance-intelligence/cyber-resilience-act/"},
        ],
    },

    # 5. EU Directive 2023/2673 Mandatory Online Withdrawal Button & Durable-Receipt Widget — Anti-DIY: 9.2/10!
    {
        "title": "EU Mandatory Withdrawal Button & Durable-Receipt Widget (Directive 2023/2673 — €29/mo)",
        "tagline": "Scan global Shopify, WooCommerce & SaaS sites selling to EU consumers to catch missing mandatory June 2026 'Withdraw from Contract' buttons — German warning-letter lawyers are scraping right now, and our €29/mo widget handles the 2-step flow + immutable timestamped receipt!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated EU Store/SaaS Footer Scanner -> €19-€49/mo Hosted 2-Step Withdrawal Widget, 24-Language UI & Durable-Medium Receipt Log",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "3-5 days",
        "time_to_first_dollar_label": "5-10 days",
        "startup_capital_usd": 500,
        "est_monthly_profit_low": 5000,
        "est_monthly_profit_high": 38000,
        "gross_margin_pct": 95,
        "payback_months": 0.3,
        "ltv_cac_ratio": 11.5,
        "human_hours_per_week": 3.0,
        "automation_ratio_pct": 97,
        "memo": {
            "anti_diy_score": 9.2,
            "scan_find_sell": {
                "how_we_scan": "Crawl public Shopify, WooCommerce, Webflow & B2C SaaS sites shipping/selling to EU countries (checking EUR pricing/EU shipping/German/French locales) -> deterministically verify whether a prominent, permanently accessible **'Withdraw from contract' / 'Vertrag widerrufen' / 'Se rétracter'** electronic flow exists on the homepage/footer without forcing login!",
                "compliance_hook": "**EU Directive (EU) 2023/2673 Article 11a** became legally binding on **19 June 2026** across ALL B2C online shops & consumer SaaS selling to EU customers (even non-EU stores!). In Germany, competitor/consumer-association *Abmahnung* warning letters cost **€1,500–€5,000+ per violation** — and failure extends the consumer's return window up to **12 months + 14 days**!",
                "why_they_pay_not_diy": "**ANTI-DIY 9.2/10 (2-Step Legal Flow + Mandatory Automatic Durable-Medium Receipt):** You cannot just slap a `mailto:` link in the footer — Directive 2023/2673 legally requires (1) a permanent no-login `'Withdraw from contract'` button, (2) a `'Confirm withdrawal'` second step, AND (3) an **immediate automatic confirmation on a durable medium (timestamped email + PDF receipt)** proving exact date/time! Dropping in our **€29/mo** 1-line hosted widget / Shopify app handles all 24 EU languages, durable-medium receipts, Shopify/Stripe order lookup, and immutable compliance audit logs in 60 seconds!",
            },
            "plain_english": {
                "one_liner_money": "Since June 19, 2026, EVERY online store & consumer SaaS selling to Europeans must have a special 2-step 'Withdraw from Contract' button with instant timestamped email receipts — your scanner finds stores missing it and sells a €29/mo 1-line widget!",
                "what_it_is": (
                    "On **19 June 2026**, EU Directive 2023/2673 took effect for EVERY e-commerce store and B2C subscription app selling to "
                    "European consumers (even if the store is in the US, UK, or Australia!). Stores MUST display a prominent, no-login "
                    "2-step electronic withdrawal button AND automatically email the customer an official timestamped confirmation receipt. "
                    "In Germany, *Abmahnung* warning-letter lawyers literally scrape online shops to fine non-compliant stores €1,500–€5,000. "
                    "Your bot scans EU-facing Shopify/WooCommerce stores missing the button, shows them they're exposed today, and sells a "
                    "1-line **€29/month** hosted widget that makes them 100% compliant across all 24 EU languages in 2 minutes."
                ),
                "who_pays": "European (especially German, Austrian, French, Dutch) AND global US/UK/AU Shopify, WooCommerce & B2C SaaS stores selling to EU consumers.",
                "how_they_pay": "Self-serve €19/mo (1 store) · €29/mo (Shopify/WooCommerce order webhook + 24 EU languages + durable PDF receipt archive) · €79/mo (agencies/multi-store).",
                "your_profit_math": "450 stores at €29/mo = €13,050/mo (~A$21,800/mo). Hosting + transactional email = ~€150/mo -> ~A$21,500/mo net profit at 95% margin (and bundles directly with GPSRPass!).",
                "step_by_step_build": [
                    "Step 1 (Days 1-2): Build the public EU Withdrawal Button Scanner (checks any store URL for permanent non-gated withdrawal button keywords in EN/DE/FR/NL/ES/IT + checks if it forces login, which violates the Directive!).",
                    "Step 2 (Days 3-4): Build the lightweight 1-line embeddable JS widget + Shopify Theme App Extension implementing the exact statutory 2-step flow (`Withdraw from contract` -> `Confirm withdrawal`) in 24 EU languages + instant durable-medium PDF email receipt + merchant webhook.",
                    "Step 3 (Day 5): Launch €19/€29/€79 Stripe/Shopify Billing + scan 1,000 German/EU/US-to-EU Shopify & WooCommerce stores missing the June 2026 button.",
                ],
                "your_weekly_job": "3 hrs/week: Monitor Shopify App Store installs, run localized DE/EN search ads ('Widerrufsbutton Shopify 2026'), and review automated store scan conversions.",
                "ai_backend_job": "Scans EU-facing stores daily, serves the 24-language hosted widget 24/7, sends instant durable-medium PDF withdrawal receipts, and maintains the merchant's immutable compliance proof log.",
                "main_catch": "Shopify's own *Managed Markets* adds basic compliance only for merchants using Managed Markets (most EU & WooCommerce stores don't!) — target standard Shopify EU/German stores, WooCommerce, Webflow & B2C SaaS!",
            },
            "executive_summary": (
                "Ultra-fast 3-5 day build with massive deterministic scannability and sticky hosted-widget recurring revenue.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified via Shopify Help, K&L Gates (July 2026), and Loyens & Loeff (June 2026): "
                "**Directive (EU) 2023/2673 Article 11a** took effect **19 June 2026** for all B2C distance sellers targeting EU consumers, mandating "
                "a 2-step electronic withdrawal flow + immediate automatic durable-medium receipt."
            ),
            "problem_evidence": {
                "icp": "EU & global Shopify, WooCommerce, Shopware & B2C SaaS businesses selling to European consumers.",
                "pain_point": "German Abmahnung warning-letter risk (€1.5k-€5k) + 12-month extended withdrawal liability if missing the 2-step button & instant receipt.",
                "wtp_signal": "€29/mo hosted widget takes 60 seconds to install vs paying a developer €800+ to build localized 2-step withdrawal & PDF receipt plumbing.",
            },
            "market_sizing": {
                "tam": "1M+ EU & cross-border e-commerce stores and B2C SaaS companies selling into the 27 EU member states.",
                "sam": "400,000+ Shopify/WooCommerce/Webflow stores not using enterprise ERP/Managed Markets.",
                "som": "450 stores @ €29/mo = €13,050/mo (~A$21.8k/mo) solo.",
                "why_now": "Live since **19 June 2026** — enforcement & German Abmahnung wave is active RIGHT NOW!",
            },
            "unit_economics": {
                "pricing_model": "Free Instant EU Withdrawal Button Check -> €19/mo Starter · €29/mo Pro · €79/mo Agency",
                "cac_estimate": "€15-€30 via proactive store scan emails + Shopify App Store + DE/EN search ads",
                "ltv_estimate": "€520+ (18+ month embedded footer widget retention)",
                "monthly_burn": "€120/mo (VPS + Resend email receipts)",
                "breakeven_customers": "5 stores cover 100% of fixed costs!",
            },
            "solo_ai_blueprint": {
                "human_role": "3 hrs/wk: Manage Shopify App Store listing, German/English search ads, and bundle cross-sell with GPSRPass.",
                "ai_agents": [
                    {"role": "EU Storefront Withdrawal Scanner", "stack": "Playwright/HTTP Footer & Locale Crawler", "task": "Finds EU-facing Shopify/WooCommerce stores missing the statutory June 2026 withdrawal button."},
                    {"role": "Hosted 2-Step Widget & Receipt Engine", "stack": "FastAPI + 24-Language Edge JS + Durable PDF Receipt Mailer", "task": "Runs the exact Art. 11a flow, emails timestamped PDF receipts, and logs immutable proof."},
                ],
            },
            "competition": {
                "incumbents": ["Enterprise returns portals like 8returns (€300+/mo)", "Shopify Managed Markets (only for US cross-border Managed Markets users, not native EU/WooCommerce!)"],
                "wedge": "Dead-simple €29/mo 1-line compliant button + 24 languages + automatic durable-medium PDF receipts.",
                "moat": "Embedded live in store footer + cross-sell bundle with GPSRPass!",
            },
            "gtm": {
                "channels": ["Proactive scans of German/EU Shopify & WooCommerce stores", "Shopify App Store + WordPress/WooCommerce Plugin Directory", "Exact-match Google Search ('Widerrufsbutton Shopify 2026', 'EU withdrawal button WooCommerce')"],
                "first_10_customers": "Scan 500 German & EU WooCommerce/Shopify stores missing the June 2026 button -> send free scan link + 1-click €29/mo widget install.",
                "validation_test_7d": "Email 250 non-compliant EU stores + €150 DE search test -> require >=6 paid €29/mo installs.",
            },
            "scorecard": _card({
                "ease_of_setup": (9.5, "Fastest build in Wave 4: scanner + 2-step widget + durable PDF receipt ships in 3-5 days."),
                "quick_profitability": (9.3, "Law is already live (19 June 2026); German Abmahnung fear converts immediately."),
                "pain_intensity": (9.1, "€1.5k-€5k German warning letters + 12-month extended refund liability."),
                "willingness_to_pay": (9.0, "€19-€29/mo is an instant no-brainer vs custom dev work."),
                "solo_ai_leverage": (9.7, "97% automated hosted widget + receipt engine."),
                "unit_economics": (9.5, "95% gross margin, 11.5x LTV:CAC."),
                "distribution_clarity": (9.5, "100% publicly visible on every EU storefront footer!"),
                "market_depth": (9.5, "1M+ EU-facing stores & B2C SaaS."),
                "timing_catalyst": (9.5, "Directive 2023/2673 went live 19 June 2026 — huge non-compliance backlog today."),
                "competitive_wedge": (9.2, "10x cheaper than full returns portals; works on Shopify, WooCommerce & SaaS."),
                "retention_quality": (9.2, "ANTI-DIY 9.2/10: Requires hosted 2-step flow, 24 EU languages, automatic durable-medium PDF receipt & proof log."),
                "defensibility_moat": (8.6, "Live embedded storefront widget + GPSRPass bundle synergy."),
                "platform_regulatory_resilience": (9.4, "100% lawful consumer-rights compliance infrastructure."),
                "capital_efficiency": (9.7, "~US$500 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Shopify may eventually bake a basic native button into core EU checkout — hedge by targeting **WooCommerce, Shopware, Webflow, and B2C SaaS** alongside Shopify AND bundling with GPSRPass/EU Legal Suite!",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle/Shopify Billing.",
                "assumption_ledger": [
                    {"assumption": "Non-compliant German/EU WooCommerce & Shopify stores pay €29/mo for a 1-line hosted Art. 11a widget.", "risk_level": "LOW", "how_to_test": "Scan 250 EU stores + run €150 DE search test in Week 1."},
                ],
                "kill_criteria": [
                    "Bundle directly as an add-on module inside GPSRPass if standalone monthly churn exceeds 8%.",
                ],
            },
        },
        "checklist": [
            {"step": "Build public EU Directive 2023/2673 Withdrawal Button Scanner (EN/DE/FR/NL/ES/IT)", "done": False},
            {"step": "Ship 1-line hosted 2-step Withdrawal Widget + automatic durable-medium PDF email receipt + webhook", "done": False},
            {"step": "Publish WooCommerce plugin + Shopify App + €19/€29/€79 Stripe plans", "done": False},
            {"step": "Scan 500 EU stores missing the button & run €150 German search test ('Widerrufsbutton 2026')", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "K&L Gates: New EU Withdrawal Button Requirement for Global Sellers (July 2026)", "url": "https://www.klgates.com/thought-leadership/New-EU-Withdrawal-Button-Requirement-Practical-Implications-and-Recommendations-for-US-and-Global-Online-Sellers-7-8-2026"},
            {"source": "stage2_live_research_2026", "title": "Shopify Help: EU Right of Withdrawal Directive 2023/2673 (June 19, 2026)", "url": "https://help.shopify.com/en/manual/compliance/legal/eu-right-of-withdrawal"},
        ],
    },

    # 6. EU AI Act Article 50 Chatbot & Synthetic Content Transparency Shield — Anti-DIY: 8.6/10
    {
        "title": "EU AI Act Article 50 Chatbot & C2PA Synthetic-Content Transparency Shield (€49/mo)",
        "tagline": "Scan EU/global websites to detect embedded AI chatbots (Intercom Fin, Drift, Tidio, Voiceflow, Chatbase) missing mandatory Aug/Dec 2026 Article 50 disclosures & C2PA watermarking — weighted slightly lower on single-chatbot DIY, sticky for multi-channel C2PA + Audit Registry!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated AI-Widget Website Scanner -> €49-€149/mo Hosted Art. 50 Disclosure Badge, C2PA Image/Audio Watermarker & AI Registry",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "4-6 days",
        "time_to_first_dollar_label": "7-14 days",
        "startup_capital_usd": 600,
        "est_monthly_profit_low": 4500,
        "est_monthly_profit_high": 32000,
        "gross_margin_pct": 94,
        "payback_months": 0.4,
        "ltv_cac_ratio": 9.5,
        "human_hours_per_week": 3.5,
        "automation_ratio_pct": 96,
        "memo": {
            "anti_diy_score": 8.6,
            "scan_find_sell": {
                "how_we_scan": "Crawl EU & global business websites to deterministically detect third-party AI chat/voice widgets (`intercom`, `tidio`, `chatbase`, `voiceflow`, `drift`, `zendesk`, `botpress`) and inspect whether mandatory **EU AI Act Article 50** human-facing AI disclosure AND machine-readable metadata/C2PA labels are present.",
                "compliance_hook": "**EU AI Act Article 50** took legal effect on **2 August 2026** (provider obligations **2 December 2026**; official EC Guidelines published **1 December 2026**) — penalties reach up to **€15M or 3% of global turnover**!",
                "why_they_pay_not_diy": "**ANTI-DIY 8.6/10 (Honest Split — Weighted Appropriately):** A solo website owner *can* manually type `'Hi, I am an AI bot'` into Intercom themselves (so we deliberately weight simple chatbot-only leads lower!). Where they **CANNOT easily DIY** is **machine-readable C2PA Content Credentials watermarking** for AI-generated marketing images/video/audio + a **hosted public Article 50 AI-Transparency Registry & Audit Trail** across all departments (`€49-€149/mo`)!",
            },
            "plain_english": {
                "one_liner_money": "Your bot detects companies running AI chatbots & AI marketing media across Europe without the mandatory Aug/Dec 2026 EU AI Act Article 50 labels; agencies & brands pay €49-€149/mo for automated C2PA watermarking + a hosted AI Transparency Registry.",
                "what_it_is": (
                    "Since **2 August 2026** (with provider rules live **2 December 2026** and official EU Guidelines dropped **1 December 2026**), "
                    "**Article 50 of the EU AI Act** forces companies interacting with EU users via AI chatbots, AI voice agents, or AI-generated "
                    "marketing images/videos/articles to clearly label them — including **machine-readable cryptographic markings (C2PA)**! "
                    "While a tiny shop can DIY a single chatbot greeting, marketing teams and agencies publishing 50+ AI visuals/videos/posts "
                    "every month cannot manually sign C2PA manifests or maintain an audit register. Your tool scans websites running AI widgets, "
                    "shows their Article 50 gaps, and sells **€49-€149/mo** automated C2PA signing + hosted AI Transparency Trust Page."
                ),
                "who_pays": "EU & global SaaS companies, digital marketing agencies, media publishers, and e-commerce brands using AI chatbots + AI-generated marketing images/video/voice.",
                "how_they_pay": "Self-serve €49/mo (hosted Art. 50 AI Trust Page + auto-C2PA API/dropzone for 500 assets/mo) · €149/mo (agencies/unlimited brands + Shopify/WordPress plugin).",
                "your_profit_math": "200 companies/agencies at €79/mo blended = €15,800/mo (~A$26,300/mo). Server/C2PA signing = ~€180/mo -> ~A$26,000/mo net profit at 94% margin.",
                "step_by_step_build": [
                    "Step 1 (Days 1-2): Build the public EU AI Act Article 50 Website Scanner (detects 25+ AI chat/voice widget signatures + checks for C2PA metadata on hero/product images + checks for public AI Disclosure page).",
                    "Step 2 (Days 3-4): Wrap the official open-source `c2pa-python` library to build a 1-click & API/WordPress/Shopify **Auto-C2PA EU Art. 50 Watermarker** that embeds compliant machine-readable AI provenance into images/audio/video in milliseconds.",
                    "Step 3 (Day 5): Add a hosted **Public AI Transparency Trust Page** (`/ai-trust/{brand}` + 1-line footer badge) logging every deployed AI chatbot, voice agent & marketing workflow.",
                    "Step 4 (Day 6+): Scan 1,000 EU agencies & SaaS sites running AI chat widgets -> send their free Art. 50 scan report + Dec 1, 2026 EC Guidelines summary -> convert to €49/€149/mo.",
                ],
                "your_weekly_job": "3.5 hrs/week: Track EU AI Office Code of Practice updates, manage agency outreach, and publish Art. 50 C2PA tutorials.",
                "ai_backend_job": "Detects AI chat widgets across prospect domains, stamps C2PA Content Credentials via API/WordPress/Shopify, and hosts live Article 50 disclosure registries.",
                "main_catch": "Simple chatbot-only sites may just edit their Intercom greeting for free after your scan — focus conversion messaging squarely on **C2PA machine-readable marking + multi-channel Audit Registry** for agencies, SaaS & publishers!",
            },
            "executive_summary": (
                "Timed directly to the **2 Dec 2026** EU AI Act Article 50 provider milestone & **1 Dec 2026** EC Transparency Guidelines — honestly weighted (`Anti-DIY 8.6/10`) by anchoring retention on C2PA watermarking & hosted AI registries rather than trivial chatbot banners.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified via `digital-strategy.ec.europa.eu` (**25 Nov – 2 Dec 2026**): Article 50 applies since 2 Aug 2026, "
                "provider marking rules took effect **2 Dec 2026**, and official EC Guidelines published **1 Dec 2026** with penalties up to **€15M or 3% turnover**."
            ),
            "problem_evidence": {
                "icp": "EU & global SaaS companies, marketing agencies, publishers, and DTC brands deploying AI chatbots + AI-generated media into Europe.",
                "pain_point": "Manual C2PA cryptographic signing across hundreds of marketing assets & maintaining an Art. 50 audit register is technically painful for non-enterprise teams.",
                "wtp_signal": "€49-€149/mo vs building internal C2PA signing infrastructure or risking national market-surveillance enforcement.",
            },
            "market_sizing": {
                "tam": "1M+ EU-facing brands, agencies, and SaaS companies using AI chat & generative marketing content.",
                "sam": "200,000+ marketing agencies, publishers & mid-market SaaS teams needing automated C2PA + Art. 50 registries.",
                "som": "200 subscribers @ €79/mo = €15,800/mo (~A$26.3k/mo) solo.",
                "why_now": "EC published final Article 50 Transparency Guidelines on **1 December 2026** — enforcement just switched on!",
            },
            "unit_economics": {
                "pricing_model": "Free Art. 50 Website & C2PA Check -> €49/mo Brand · €149/mo Agency (Multi-Client)",
                "cac_estimate": "€30-€60 via automated AI-widget scans + exact-match EU search ads",
                "ltv_estimate": "€950+ (12-16 month retention on hosted trust page + ongoing C2PA API)",
                "monthly_burn": "€160/mo (VPS + C2PA signing + hosting)",
                "breakeven_customers": "4 paying subscribers cover 100% of fixed costs!",
            },
            "solo_ai_blueprint": {
                "human_role": "3.5 hrs/wk: Track EU AI Office Code of Practice updates, recruit EU creative/marketing agencies.",
                "ai_agents": [
                    {"role": "AI-Widget & C2PA Gap Prospector", "stack": "DOM Script Signature Scanner + C2PA Metadata Reader", "task": "Finds EU-facing sites deploying AI chat & unmarked AI assets."},
                    {"role": "Auto-C2PA Signer & Art. 50 Trust Host", "stack": "c2pa-python + FastAPI + WordPress/Shopify Webhook", "task": "Embeds compliant C2PA Content Credentials automatically and hosts live Art. 50 registries."},
                ],
            },
            "competition": {
                "incumbents": ["Enterprise AI governance suites (Credo AI / Holistic AI — €30k+/yr)", "Manual DIY chatbot greetings (fails C2PA machine-readable media rules!)"],
                "wedge": "1-click automated C2PA watermarking + hosted Article 50 Trust Page for €49/mo.",
                "moat": "Embedded C2PA signing API in agency publishing workflows + live hosted Trust Page.",
            },
            "gtm": {
                "channels": ["Proactive AI-widget scans of EU SaaS & agency sites", "WordPress & Shopify C2PA Art. 50 plugin", "Exact-match search ('EU AI Act Article 50 compliance tool', 'C2PA watermark WordPress')"],
                "first_10_customers": "Scan 400 EU digital agencies & SaaS sites running AI chat -> pitch €49/€149/mo C2PA + Art. 50 Trust Page.",
                "validation_test_7d": "Launch free C2PA/Art. 50 scanner + outreach to 200 EU agencies -> require >=4 paid signups.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.9, "`c2pa-python` + widget scanner + hosted trust page ships in 4-6 days."),
                "quick_profitability": (8.6, "Strong Dec 2026 news hook, though some single-chatbot leads will DIY their greeting."),
                "pain_intensity": (8.8, "€15M / 3% turnover headline fine scares EU agency clients & enterprise buyers."),
                "willingness_to_pay": (8.7, "Agencies gladly pay €149/mo to offer 'Art. 50 Compliant AI Media' to all clients."),
                "solo_ai_leverage": (9.6, "96% automated scanning, C2PA stamping, and hosted pages."),
                "unit_economics": (9.3, "94% gross margin, 9.5x LTV:CAC."),
                "distribution_clarity": (9.1, "AI chat widgets are publicly detectable in HTML source."),
                "market_depth": (9.3, "Massive EU agency, publisher & SaaS universe."),
                "timing_catalyst": (9.7, "Provider obligations hit **2 Dec 2026** & EC Guidelines published **1 Dec 2026**!"),
                "competitive_wedge": (8.9, "Automated C2PA stamping + hosted registry beats enterprise €30k tools."),
                "retention_quality": (8.6, "ANTI-DIY 8.6/10: Weighted honestly lower than PCI/Peppol because single-chatbot banners are DIY-able; sticky on C2PA + agency workflows."),
                "defensibility_moat": (8.4, "Hosted Trust Page links + WordPress/Shopify C2PA plugin."),
                "platform_regulatory_resilience": (9.5, "100% lawful transparency tooling aligned with official EC Code of Practice."),
                "capital_efficiency": (9.5, "~US$600 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Single-chatbot SMBs can easily DIY a greeting disclaimer after seeing your free scan — strictly position & price around **automated C2PA cryptographic media signing + hosted multi-channel AI Registry** for marketing agencies, publishers, and SaaS!",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing.",
                "assumption_ledger": [
                    {"assumption": "EU agencies & SaaS brands pay €49-€149/mo for automated C2PA + hosted Art. 50 registry rather than DIYing.", "risk_level": "MEDIUM", "how_to_test": "Outreach to 200 EU agencies with free C2PA/Art. 50 audit in Week 1."},
                ],
                "kill_criteria": [
                    "Pivot strictly to WordPress/Shopify C2PA plugin if agency outbound conversion is <1%.",
                ],
            },
        },
        "checklist": [
            {"step": "Build public EU AI Act Art. 50 Scanner (detects 25+ AI chat widgets + checks image C2PA metadata)", "done": False},
            {"step": "Wrap `c2pa-python` into instant web/API/WordPress auto-C2PA Art. 50 watermarker", "done": False},
            {"step": "Launch hosted Public AI Transparency Trust Page + €49/€149 Stripe plans", "done": False},
            {"step": "Scan & email 200 EU marketing agencies & SaaS sites with live Art. 50 gap reports", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "European Commission: Guidelines on AI Act Article 50 Transparency (Dec 1, 2026)", "url": "https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations"},
            {"source": "stage2_live_research_2026", "title": "EU AI Act Article 50 Enforcement & €15M Fines FAQ (2026)", "url": "https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act"},
        ],
    },

    # 7. UK DMCC Act Drip-Pricing, Fake-Review & Subscription Trap Monitor — Anti-DIY: 8.4/10
    {
        "title": "UK DMCC Act Drip-Pricing, Review-Integrity & Subscription Checkout Monitor (£79/mo)",
        "tagline": "Headless-crawl UK e-commerce, ticketing & subscription funnels to catch hidden checkout fees (drip pricing), pre-ticked add-ons & review-policy gaps — CMA just fined businesses £5.1M+ (incl. £4.2M AA fine) and opened 3 new probes in Nov 2026!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated Checkout-Funnel Crawler -> £79-£199/mo Weekly Checkout & Review-Integrity Guard + CMA Director Evidence Log",
        "scale_tier": "Mid-Market Solo ($15k-$100k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "5-7 days",
        "time_to_first_dollar_label": "7-14 days",
        "startup_capital_usd": 700,
        "est_monthly_profit_low": 5000,
        "est_monthly_profit_high": 35000,
        "gross_margin_pct": 93,
        "payback_months": 0.4,
        "ltv_cac_ratio": 9.8,
        "human_hours_per_week": 4.0,
        "automation_ratio_pct": 95,
        "memo": {
            "anti_diy_score": 8.4,
            "scan_find_sell": {
                "how_we_scan": "Headless Playwright walks public UK product/booking pages into the cart/checkout step -> automatically compares headline product price vs final mandatory checkout price (catching **hidden booking/admin/mandatory delivery fees = drip pricing**), checks for **pre-ticked add-on checkboxes**, fake countdown urgency timers, and missing fake-review prevention policy disclosures!",
                "compliance_hook": "Under the **UK DMCC Act**, the CMA now directly fines businesses **up to 10% of global turnover WITHOUT going to court**! As of **Nov 2026**, CMA has issued **157 warning letters**, fined 4 firms **£5.1M+** (including **£4.2M against the AA**), and opened **3 fresh drip-pricing probes on 18 Nov 2026** (with strict subscription contract rules next!).",
                "why_they_pay_not_diy": "**ANTI-DIY 8.4/10 (Continuous Regression Guard + Director Reasonable-Steps Proof):** A store owner *can* fix one pre-ticked box themselves (hence weighted 8.4 vs PCI's 9.8!), **but** UK DMCC Act fake-review rules explicitly require businesses to demonstrate **ongoing 'reasonable and proportionate steps'** AND marketing teams constantly re-introduce drip fees/countdown timers during seasonal sales. Our **£79/mo weekly automated funnel audit + Review Integrity Scanner + timestamped CMA Defense Log** gives directors documented continuous due diligence!",
            },
            "plain_english": {
                "one_liner_money": "Your bot walks through UK online checkouts catching hidden mandatory fees ('drip pricing'), pre-ticked extras, and fake-review risks that the UK CMA is actively fining millions for — directors pay £79/mo for weekly checkout regression scans + a CMA proof log.",
                "what_it_is": (
                    "The UK's competition watchdog (CMA) now has nuclear direct-fining powers under the **DMCC Act** (up to **10% of global "
                    "turnover** without even going to court!). By November 2026, it has sent **157 warning letters**, handed out **£5.1M+ in "
                    "fines** (including £4.2M to the AA), and opened 3 more drip-pricing probes on 18 Nov 2026. Your automated browser bot "
                    "tests UK retail, travel, ticketing, and subscription sites from product page to checkout, catches hidden mandatory fees "
                    "and pre-ticked extras automatically, and sells a **£79/month** weekly checkout & review-compliance monitor with a "
                    "timestamped CMA 'Reasonable Steps' Evidence Pack."
                ),
                "who_pays": "UK e-commerce retailers, travel/event/ticketing sites, fitness/SaaS subscription brands, and UK digital agencies.",
                "how_they_pay": "Self-serve £79/mo (weekly automated checkout-funnel + review-policy monitor + CMA Director Evidence PDF) · £199/mo (agencies / multi-brand).",
                "your_profit_math": "180 UK brands at £79/mo = £14,220/mo (~A$28,000/mo). Playwright hosting = ~£200/mo -> ~A$27,500/mo net profit at 93% margin.",
                "step_by_step_build": [
                    "Step 1 (Days 1-3): Build a headless Playwright UK Checkout Funnel Auditor that compares headline price vs cart/checkout total (flagging hidden mandatory fees), detects pre-ticked checkboxes, scans fake-urgency countdown scripts, and verifies a public DMCC Fake-Review Policy.",
                    "Step 2 (Days 4-5): Build the £79/mo dashboard: weekly scheduled funnel re-crawls (catching marketing promos that accidentally re-introduce drip pricing), fake-review anomaly alerts, and a downloadable **CMA 'Reasonable Steps' Monthly Director Evidence PDF**.",
                    "Step 3 (Day 6+): Scan 500 UK e-commerce, ticketing, rental & subscription sites -> email founders/directors their exact headline-vs-checkout drip-price screenshot alongside the Nov 2026 £4.2M AA CMA fine!",
                ],
                "your_weekly_job": "4 hrs/week: Track new CMA enforcement letters & subscription-contract commencement dates, monitor UK outbound conversions, and partner with UK e-com agencies.",
                "ai_backend_job": "Walks UK checkout funnels automatically, flags drip-pricing & pre-ticked add-ons with side-by-side screenshots, monitors subscriber sites weekly, and builds monthly CMA compliance evidence logs.",
                "main_catch": "Simple 1-page stores may just uncheck their pre-ticked box for free after seeing your alert — focus targeting on **multi-SKU UK retailers, ticketing/booking platforms, and subscription brands** who need documented ongoing CMA 'reasonable steps' proof!",
            },
            "executive_summary": (
                "High-urgency UK statutory enforcement play riding £5.1M+ in real CMA fines (Nov 2026) — honestly weighted at `Anti-DIY 8.4/10` and positioned around ongoing director 'reasonable steps' proof + regression monitoring.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified Nov-Dec 2026 (ashurstperkinscoie.com, renewful.co.uk, uk.trw.co): CMA enforced drip-pricing rules "
                "against 4 firms (**£5.1M+ fines including £4.2M against the AA**, 157 warning letters), launched 3 more probes on **18 Nov 2026**, and warned UK "
                "subscription businesses to prepare for upcoming DMCC subscription rules."
            ),
            "problem_evidence": {
                "icp": "UK e-commerce stores, ticketing/travel/rental booking platforms, and UK consumer subscription brands.",
                "pain_point": "CMA direct fines up to 10% of turnover + directors must prove 'reasonable and proportionate steps' against fake reviews and drip pricing.",
                "wtp_signal": "£79/mo (£948/yr) for continuous checkout regression checks + director audit log vs £50k-£4.2M CMA fines.",
            },
            "market_sizing": {
                "tam": "350,000+ UK B2C e-commerce, booking, and consumer-subscription businesses.",
                "sam": "80,000+ mid-market UK retailers, ticketing/travel & subscription sites with complex fees/reviews.",
                "som": "180 brands @ £79/mo = £14,220/mo (~A$28k/mo) solo.",
                "why_now": "CMA's **Nov 2026 £4.2M AA fine** + 3 fresh Nov 18 probes + upcoming DMCC subscription rules have UK directors on high alert.",
            },
            "unit_economics": {
                "pricing_model": "Free Instant UK Checkout Drip-Price Scan -> £79/mo Brand · £199/mo Agency",
                "cac_estimate": "£35-£70 via automated checkout-screenshot outreach + UK search ads",
                "ltv_estimate": "£950+ (12+ month continuous monitoring & evidence log retention)",
                "monthly_burn": "£180/mo (UK proxy/VPS + Playwright workers)",
                "breakeven_customers": "3 UK brands cover 100% of fixed costs!",
            },
            "solo_ai_blueprint": {
                "human_role": "4 hrs/wk: Keep DMCC ruleset updated (especially 2027 subscription-reminder rules), manage UK agency partnerships.",
                "ai_agents": [
                    {"role": "UK Drip-Pricing & Pre-Ticked Funnel Crawler", "stack": "Playwright + Price-Diff Screenshotter", "task": "Walks public product->cart flows to spot hidden mandatory fees & pre-ticked boxes."},
                    {"role": "Weekly Regression Watcher & CMA Evidence Builder", "stack": "FastAPI + Scheduled Playwright + PDF Audit Trail", "task": "Re-scans subscriber checkouts weekly and compiles monthly CMA director evidence logs."},
                ],
            },
            "competition": {
                "incumbents": ["UK commercial law firms (£5,000-£15,000 manual website audits)", "Zero automated £79/mo continuous DMCC checkout & review monitors"],
                "wedge": "Visual proof of live drip-pricing on their own site + £79/mo automated weekly regression & CMA proof log.",
                "moat": "Continuous historical CMA 'reasonable steps' audit trail + upcoming DMCC subscription-flow guard.",
            },
            "gtm": {
                "channels": ["Proactive UK checkout-funnel scans with exact headline-vs-cart price screenshots", "Exact-match UK Google Search ('DMCC Act compliance check', 'CMA drip pricing audit')", "UK e-commerce & Shopify agency referrals"],
                "first_10_customers": "Scan 300 UK ticketing, travel, furniture & subscription sites -> send exact drip-pricing / pre-ticked screenshots -> convert 10 on £79/mo.",
                "validation_test_7d": "Send 200 UK checkout audit screenshots -> require >=8% reply/click rate and >=4 paid £79/mo signups.",
            },
            "scorecard": _card({
                "ease_of_setup": (8.6, "Playwright price-diff & checkbox crawler + monthly evidence PDF ships in 5-7 days."),
                "quick_profitability": (8.7, "High £79/mo ARPU + fresh Nov 2026 £4.2M CMA headline."),
                "pain_intensity": (9.1, "Direct 10%-of-turnover CMA fines without court proceedings."),
                "willingness_to_pay": (8.8, "£79/mo vs £5k+ UK legal website review."),
                "solo_ai_leverage": (9.5, "95% automated crawling, screenshot diffing, and monthly PDF evidence."),
                "unit_economics": (9.3, "93% gross margin, 9.8x LTV:CAC."),
                "distribution_clarity": (9.0, "Publicly observable in UK product-to-cart funnels."),
                "market_depth": (8.8, "UK-focused (~350k B2C businesses, extendable to EU Omnibus pricing rules!)."),
                "timing_catalyst": (9.6, "£5.1M+ fines announced Nov 2026 + 3 fresh probes Nov 18, 2026."),
                "competitive_wedge": (9.0, "Automated weekly guard vs one-off £5k legal reviews."),
                "retention_quality": (8.4, "ANTI-DIY 8.4/10: Simple fixes can be DIY'd; sticky on ongoing marketing-promo regression checks + CMA 'reasonable steps' proof."),
                "defensibility_moat": (8.3, "Continuous monthly CMA audit archive + subscription rules expansion."),
                "platform_regulatory_resilience": (9.3, "100% passive public shopping-cart inspection (never places fake orders!)."),
                "capital_efficiency": (9.5, "~US$700 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Never submit fake orders or abuse carts — stop strictly at the public cart/checkout-summary preview! Also expect higher DIY leakage on tiny 5-SKU shops, so focus outreach on **50+ SKU UK retailers, ticketing/booking, and subscription brands**.",
                "payment_platform_risk": "100% clean B2B SaaS Stripe/Paddle billing (GBP GST-free export).",
                "assumption_ledger": [
                    {"assumption": "UK mid-market retailers/booking sites pay £79/mo for ongoing CMA checkout & review monitoring rather than DIYing.", "risk_level": "MEDIUM", "how_to_test": "Send 200 UK checkout drip-pricing screenshots in Week 1."},
                ],
                "kill_criteria": [
                    "Expand scanner to cover EU Omnibus 30-day lowest-price rules too if UK-only conversion is <1.5%.",
                ],
            },
        },
        "checklist": [
            {"step": "Build Playwright UK Headline-vs-Cart Drip-Pricing, Pre-Ticked Extra & Review-Policy Scanner", "done": False},
            {"step": "Build £79/mo Weekly Regression Watcher + Monthly CMA 'Reasonable Steps' Director Evidence PDF", "done": False},
            {"step": "Scan 300 UK ticketing, travel, furniture & subscription sites & send visual gap reports", "done": False},
            {"step": "Add DMCC Subscription Renewal-Reminder Checker ahead of 2027 subscription enforcement", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "UK CMA DMCC Enforcement: £5.1M+ Fines & 3 New Drip-Pricing Probes (Nov 2026)", "url": "https://renewful.co.uk/guides/dmcc-act-fines-subscription-businesses"},
            {"source": "stage2_live_research_2026", "title": "Ashurst: UK Consumer Law A Year of Active Enforcement (Nov 25, 2026)", "url": "https://www.ashurstperkinscoie.com/en/insights/uk-consumer-law-a-year-of-active-enforcement/"},
        ],
    },

    # 8. EU Anti-Greenwashing ("EmpCo" Directive 2024/825) Catalog Guard — Anti-DIY: 7.4/10 (Intentionally Weighted Lower!)
    {
        "title": "EU Anti-Greenwashing 'EmpCo' Product-Catalog & Ad-Copy Guard (Weighted Lower: Anti-DIY 7.4/10)",
        "tagline": "Scan EU-facing Shopify catalogs to flag generic 'eco-friendly', 'climate-neutral' & self-made leaf badges banned since 27 Sept 2026 — transparently weighted LOWER because small 5-SKU stores can DIY edits themselves; only sticky for 100+ SKU brands & agencies!",
        "category": "Scan-Find-Sell Compliance",
        "business_model": "Automated EU Catalog Greenwashing Scanner -> €59-€149/mo Bulk Shopify/WooCommerce Rewriter, Cert-Evidence Linker & Ongoing Guard",
        "scale_tier": "Micro Cash-Flow ($2k-$15k/mo)",
        "edge_profile": "Scan-Find-Sell Compliance",
        "diligence_depth": "deep_vc",
        "setup_time_label": "3-5 days",
        "time_to_first_dollar_label": "7-14 days",
        "startup_capital_usd": 500,
        "est_monthly_profit_low": 3000,
        "est_monthly_profit_high": 18000,
        "gross_margin_pct": 94,
        "payback_months": 0.4,
        "ltv_cac_ratio": 6.5,
        "human_hours_per_week": 3.0,
        "automation_ratio_pct": 96,
        "memo": {
            "anti_diy_score": 7.4,
            "scan_find_sell": {
                "how_we_scan": "Crawl public EU-facing Shopify (`/products.json`) & WooCommerce product catalogs + Meta Ad Library ads -> deterministically flag newly outlawed generic environmental terms (`'eco-friendly'`, `'green'`, `'climate-neutral'`, `'carbon neutral via offsets'`, `'100% sustainable'`, self-made sustainability badges) across hundreds of SKUs in 15 seconds!",
                "compliance_hook": "**EU Empowering Consumers for the Green Transition Directive ('EmpCo', Directive (EU) 2024/825)** took effect across all 27 EU countries on **27 September 2026** — banning unsubstantiated generic green claims and in-house eco labels (triggering national consumer-protection fines & German *Abmahnung* competitor lawsuits!).",
                "why_they_pay_not_diy": "**ANTI-DIY 7.4/10 (Intentionally Weighted Lower — Honest DIY Risk):** On a tiny 5-SKU store, an owner CAN just delete `'eco-friendly'` in 10 minutes after seeing your free scan! That is why this is weighted lower than PCI/Peppol/CRA/GPC. It is ONLY worth selling to **100–5,000 SKU fashion/beauty/home brands & agencies** who need **bulk 1-click Shopify/WooCommerce catalog scanning + compliant AI rewrites + verified third-party certification linking + weekly new-SKU monitoring** (`€59–€149/mo`) — or bundled directly inside **GPSRPass**!",
            },
            "plain_english": {
                "one_liner_money": "Your bot scans 100+ SKU European online stores for newly illegal 'eco-friendly' & 'climate-neutral' wording (banned since 27 Sept 2026); larger catalogs pay €59-€149/mo for bulk compliant rewrites & continuous checks (weighted lower because tiny shops can DIY!).",
                "what_it_is": (
                    "Since **27 September 2026**, the EU's **EmpCo Anti-Greenwashing Directive (2024/825)** banned generic phrases like "
                    "`eco-friendly`, `green`, `climate-neutral`, and self-made leaf badges on EU websites unless backed by an approved "
                    "third-party certification. We are being 100% transparent here: **a small 5-product shop will take your free scan "
                    "and just edit the words themselves**, which is why this ranks lower on Anti-DIY (`7.4/10`). Where it DOES convert "
                    "is **100-to-5,000 SKU apparel, cosmetics, and homeware stores** (and agencies) who pay **€59-€149/month** to bulk-audit "
                    "every SKU, auto-rewrite copy safely in EN/DE/FR, link real ISO/OEKO-TEX/FSC cert IDs, and guard new product drops!"
                ),
                "who_pays": "100+ SKU EU/global fashion, cosmetics, supplement, and homeware Shopify/WooCommerce stores & EU e-commerce agencies (skip tiny <20-SKU stores!).",
                "how_they_pay": "Self-serve €59/mo (up to 500 SKUs) · €149/mo (5,000 SKUs / agencies) OR sold as a +€29/mo add-on inside GPSRPass!",
                "your_profit_math": "150 large-catalog brands at €79/mo blended = €11,850/mo (~A$19.7k/mo) — OR bundle directly into GPSRPass to lift ARPU with near-zero extra CAC!",
                "step_by_step_build": [
                    "Step 1 (Days 1-2): Build the deterministic EU EmpCo Directive 2024/825 Scanner pulling public Shopify `/products.json` catalogs and flagging banned generic claims + unverified offset claims across EN/DE/FR.",
                    "Step 2 (Days 3-4): Build the Shopify/WooCommerce bulk safe-rewrite engine + Certification Evidence Vault (links specific claims to verified third-party cert IDs like GOTS, OEKO-TEX, FSC, EU Ecolabel).",
                    "Step 3 (Day 5): Filter prospect outreach strictly to **>=100 SKU stores** (where manual DIY rewriting takes 20+ hours!) OR embed directly as a module inside **GPSRPass**.",
                ],
                "your_weekly_job": "3 hrs/week: Update banned-phrase dictionaries as German/EU courts issue early EmpCo rulings and monitor bulk-catalog Shopify installs.",
                "ai_backend_job": "Crawls 100+ SKU catalogs, flags risky environmental wording, generates specific verifiable compliant copy rewrites, and monitors newly published SKUs weekly.",
                "main_catch": "**High DIY leakage on small stores (<30 SKUs)** — either strictly filter outreach to 100+ SKU catalogs OR fold this directly into **GPSRPass** as an upsell feature rather than a standalone business!",
            },
            "executive_summary": (
                "Live EU statutory trigger (27 Sept 2026) deliberately weighted LOWER (`Anti-DIY 7.4/10`) because small stores can easily DIY text edits; viable primarily for 100+ SKU catalogs or as a GPSRPass upsell.\n\n"
                "STAGE-2 LIVE VC VERIFICATION (DEC 2026): Verified Oct-Nov 2026 (dpp.cloud, csr-tools.com, aoshearman.com): **Directive (EU) 2024/825 (EmpCo)** "
                "took effect **27 September 2026**, banning generic `'eco-friendly'`/`'climate-neutral'` claims and self-made sustainability badges across the EU."
            ),
            "problem_evidence": {
                "icp": "100-5,000 SKU EU/global apparel, beauty & homeware Shopify/WooCommerce brands and agencies.",
                "pain_point": "Auditing & rewriting 500+ product descriptions, ad copies, and badges across EN/DE/FR manually takes weeks of staff time.",
                "wtp_signal": "€59-€149/mo bulk Shopify rewriter + ongoing new-SKU guard beats 30 hours of manual copy cleanup (note: <30-SKU stores will DIY!).",
            },
            "market_sizing": {
                "tam": "300,000+ EU-facing consumer brands using sustainability language across product catalogs.",
                "sam": "50,000+ larger 100+ SKU DTC/Shopify/WooCommerce brands where manual DIY cleanup is painful.",
                "som": "120-150 brands @ €79/mo = €9.5k-€11.8k/mo (or high-margin add-on inside GPSRPass).",
                "why_now": "EmpCo Directive became enforceable on **27 September 2026** — German competitor Abmahnung wave is starting now.",
            },
            "unit_economics": {
                "pricing_model": "Free Catalog Sample Scan (first 10 SKUs) -> €59/mo (500 SKUs) · €149/mo (5,000 SKUs / Agency)",
                "cac_estimate": "€40-€80 (higher DIY leakage on small stores requires strict >=100 SKU lead filtering!)",
                "ltv_estimate": "€520 (7-9 month retention — higher churn once initial catalog cleanup completes unless bundled with GPSRPass)",
                "monthly_burn": "€120/mo (hosting + LLM bulk rewrite tokens)",
                "breakeven_customers": "3 brands cover fixed costs.",
            },
            "solo_ai_blueprint": {
                "human_role": "3 hrs/wk: Keep EU EmpCo court rulings updated and target 100+ SKU apparel/beauty stores.",
                "ai_agents": [
                    {"role": "Large-Catalog EmpCo Scanner", "stack": "Shopify `/products.json` Crawler + EN/DE/FR Rule Engine", "task": "Filters specifically for 100+ SKU stores with >=20 live EmpCo violations."},
                    {"role": "Bulk Compliant Copy Rewriter", "stack": "LLM + Shopify Admin API Bulk Updater", "task": "Rewrites generic eco claims into specific, verifiable product attributes across 500+ SKUs."},
                ],
            },
            "competition": {
                "incumbents": ["Manual in-house copywriters / ChatGPT (major DIY competitor on small stores!)", "Enterprise ESG legal consultancies (€10k+ audits)"],
                "wedge": "1-click Shopify bulk catalog scanner + safe rewriter + continuous new-SKU guard (best as a GPSRPass module!).",
                "moat": "Low standalone moat -> strongest when bundled into GPSRPass.",
            },
            "gtm": {
                "channels": ["Proactive `/products.json` scans strictly filtered to >=100 SKU EU Shopify stores", "Bundle upsell inside GPSRPass", "Shopify App Store"],
                "first_10_customers": "Scan 300 100+ SKU EU apparel/beauty stores -> show 40+ violating SKUs -> offer 1-click bulk fix at €59/mo.",
                "validation_test_7d": "Email 150 100+ SKU EU stores -> require >=4 paid €59/mo signups (otherwise fold into GPSRPass!).",
            },
            "scorecard": _card({
                "ease_of_setup": (9.2, "Catalog crawler + bulk Shopify rewriter ships in 3-5 days."),
                "quick_profitability": (7.8, "Good initial audit demand, moderated by small-store DIY leakage."),
                "pain_intensity": (8.2, "Live since 27 Sept 2026; German Abmahnung risk for big DTC brands."),
                "willingness_to_pay": (7.6, "Strong on 100+ SKU stores; weak on <30 SKU stores who DIY."),
                "solo_ai_leverage": (9.5, "96% automated crawling & bulk rewriting."),
                "unit_economics": (8.2, "94% margin, but shorter 7-9 mo LTV unless bundled with GPSRPass."),
                "distribution_clarity": (9.0, "100% publicly visible via `/products.json`."),
                "market_depth": (8.1, "Narrowed to 100+ SKU EU brands to avoid DIY leakage."),
                "timing_catalyst": (9.1, "EmpCo Directive went live 27 September 2026."),
                "competitive_wedge": (7.6, "Bulk Shopify automation beats manual editing on big catalogs only."),
                "retention_quality": (7.2, "ANTI-DIY 7.4/10 (Weighted Lower!): Small stores DIY; medium churn after bulk cleanup unless bundled."),
                "defensibility_moat": (7.0, "Better as a GPSRPass upsell than standalone company."),
                "platform_regulatory_resilience": (9.3, "100% lawful marketing-compliance checker."),
                "capital_efficiency": (9.6, "~US$500 startup spend."),
            }),
            "risk_critique": {
                "bear_case": "Classic 'audit-and-DIY' risk on small stores — do NOT waste time pitching <50 SKU shops. Either strictly target 100+ SKU EU apparel/beauty catalogs or ship this as an instant upsell inside **GPSRPass**!",
                "payment_platform_risk": "100% clean Stripe/Shopify Billing.",
                "assumption_ledger": [
                    {"assumption": "100+ SKU EU brands pay €59/mo ongoing rather than doing a 1-month cleanup and cancelling.", "risk_level": "HIGH", "how_to_test": "Test 150 100+ SKU EU stores or bundle directly into GPSRPass."},
                ],
                "kill_criteria": [
                    "Fold into GPSRPass immediately if Month-2 retention on standalone buyers drops below 65%.",
                ],
            },
        },
        "checklist": [
            {"step": "Build `/products.json` EmpCo Directive 2024/825 scanner filtered strictly to >=100 SKU EU stores", "done": False},
            {"step": "Build bulk Shopify safe-rewrite + third-party certification evidence linker", "done": False},
            {"step": "Test standalone €59/mo vs GPSRPass +€29/mo compliance bundle", "done": False},
        ],
        "source_signals": [
            {"source": "stage2_live_research_2026", "title": "EU EmpCo Directive 2024/825 Green Claims Rules Live 27 Sept 2026", "url": "https://www.dpp.cloud/blog-en/green-claims-digital-product-passport"},
        ],
    },
]


def cleanup_wave3_after_deep_dive() -> dict[str, int]:
    """Archive the 5 failed Wave-3 deep-dive deals and append Dec 2026 pivot notes to survivors."""
    init_db()
    archived_failed = 0
    pivoted_survivors = 0

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT id, title, memo_json, pipeline_stage FROM opportunities").fetchall()
        for row in rows:
            title = row["title"]
            memo = json.loads(row["memo_json"] or "{}")

            if title in WAVE3_FAILED_DEEP_DIVES:
                note = WAVE3_FAILED_DEEP_DIVES[title]
                exec_sum = str(memo.get("executive_summary") or "")
                if "ADVERSARIAL STRESS-TEST (FAILED" not in exec_sum:
                    memo["executive_summary"] = f"{note}\n\n{exec_sum}".strip()
                conn.execute(
                    "UPDATE opportunities SET pipeline_stage = 'archived', verdict = 'PASS', memo_json = ? WHERE id = ?",
                    (json.dumps(memo, ensure_ascii=False), row["id"]),
                )
                archived_failed += 1
            elif title in WAVE3_PIVOT_NOTES:
                note = WAVE3_PIVOT_NOTES[title]
                exec_sum = str(memo.get("executive_summary") or "")
                if "DEC 2026 PIVOT APPLIED" not in exec_sum and "DEC 2026 STRESS-TEST NOTE" not in exec_sum:
                    memo["executive_summary"] = f"{exec_sum}\n\n{note}".strip()
                conn.execute(
                    "UPDATE opportunities SET memo_json = ? WHERE id = ?",
                    (json.dumps(memo, ensure_ascii=False), row["id"]),
                )
                pivoted_survivors += 1
        conn.commit()

    return {"archived_failed": archived_failed, "pivoted_survivors": pivoted_survivors}


def ingest_wave4_scan_find_sell() -> dict[str, Any]:
    """Run Wave-3 deep-dive cleanup and publish the 8 Wave-4 Scan-Find-Sell Compliance opportunities."""
    init_db()
    t0 = time.monotonic()

    cleanup = cleanup_wave3_after_deep_dive()

    run_id = create_scrape_run(
        trigger_type="wave4_scan_find_sell_dec2026",
        sources=[
            "pci_dss_401",
            "eu_einvoicing_2027",
            "us_gpc_ag_sweep",
            "eu_cra_2026_2027",
            "eu_withdrawal_2023_2673",
            "eu_ai_act_art50",
            "uk_dmcc_cma",
            "eu_empco_green_claims",
        ],
    )

    sig_new, _ = upsert_signals(WAVE4_SCAN_FIND_SELL_SIGNALS)
    existing_titles = {o["title"].strip().lower() for o in list_opportunities()}

    created = 0
    updated = 0
    for deal in WAVE4_SCAN_FIND_SELL_DEALS:
        normalized = _normalize_opportunity(
            deal,
            source_signals=deal.get("source_signals", []),
            engine_name="stage2_wave4_scan_find_sell_dec2026",
        )
        normalized["diligence_depth"] = "deep_vc"
        normalized["edge_profile"] = deal["edge_profile"]
        normalized["pipeline_stage"] = "inbox"
        if deal["title"].strip().lower() in existing_titles:
            updated += 1
        else:
            created += 1
        save_opportunity(normalized)

    elapsed = time.monotonic() - t0
    summary = (
        f"Wave 4 Scan-Find-Sell Sweep: archived {cleanup['archived_failed']} failed Wave-3 deep-dives, "
        f"updated {cleanup['pivoted_survivors']} Wave-3 survivor memos with Dec 2026 pivots, ingested "
        f"{len(WAVE4_SCAN_FIND_SELL_SIGNALS)} global compliance signals ({sig_new} new), and published "
        f"{created} brand-new Anti-DIY-weighted Scan-Find-Sell opportunities ({updated} refreshed) in {elapsed:.1f}s."
    )
    finish_scrape_run(
        run_id=run_id,
        status="completed",
        signals_fetched=len(WAVE4_SCAN_FIND_SELL_SIGNALS),
        signals_new=sig_new,
        opportunities_created=created,
        duration_seconds=elapsed,
        summary=summary,
        errors=[],
    )
    return {
        **cleanup,
        "signals_new": sig_new,
        "wave4_created": created,
        "wave4_updated": updated,
        "summary": summary,
    }


if __name__ == "__main__":
    print(json.dumps(ingest_wave4_scan_find_sell(), indent=2))
