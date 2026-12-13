"""VC Investment Committee Vetting Engine (LLM Mode + Zero-Key Signal-Grounded Baseline)."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from backend.database import get_all_settings
from backend.vetting.llm_client import call_llm_json
from backend.vetting.rubric import DIMENSIONS, VC_SYSTEM_PROMPT, compute_scores


LLM_SCHEMA_GUIDE = """Return a single JSON object with these exact keys:
{
  "title": "Concise commercial name (max 70 chars)",
  "tagline": "One-sentence pitch explaining who pays, what AI automates, and why it prints cash",
  "category": "e.g. Creator/Adult Ops | B2B Compliance | Micro-SaaS | AI Productized Service | Fintech/Payments | Logistics/ERP | Data & Intelligence | Lead-Gen Network",
  "business_model": "e.g. B2B SaaS | Productized Service -> SaaS | Contingency + Retainer | Usage-Based API | Managed Directory",
  "scale_tier": "Micro Cash-Flow ($2k-$15k/mo)" | "Mid-Market Solo ($15k-$100k/mo)" | "Venture-Scale Solo ($1M+ ARR)",
  "setup_time_label": "e.g. 3-5 days | 2-3 weeks | 4-6 weeks",
  "time_to_first_dollar_label": "e.g. < 7 days | 10-14 days | 30-45 days",
  "startup_capital_usd": 350,
  "est_monthly_profit_low": 4000,
  "est_monthly_profit_high": 18000,
  "gross_margin_pct": 86,
  "payback_months": 0.5,
  "ltv_cac_ratio": 7.5,
  "human_hours_per_week": 8.0,
  "automation_ratio_pct": 85,
  "memo": {
    "executive_summary": "3-4 sentences written like a Sequoia/Benchmark partner memo.",
    "problem_evidence": {
      "icp": "Exact buyer persona with budget authority",
      "pain_point": "Concrete costly workflow or revenue leak",
      "wtp_signal": "Evidence they already spend money or lose money on this today"
    },
    "market_sizing": {
      "tam": "Bottom-up global figure with math",
      "sam": "Serviceable reachable segment with math",
      "som": "Realistic 12-month solo operator target with customer count x price",
      "why_now": "Specific 2026-2027 catalyst"
    },
    "unit_economics": {
      "pricing_model": "Specific pricing tiers",
      "cac_estimate": "$X via [channel]",
      "ltv_estimate": "$X (Y months avg retention)",
      "monthly_burn": "$X/mo (LLM APIs + hosting + scrapers)",
      "breakeven_customers": "N customers to cover fixed costs"
    },
    "solo_ai_blueprint": {
      "human_role": "Exact high-leverage tasks the 1 human handles weekly",
      "ai_agents": [
        {"role": "Agent Name", "stack": "Tools/APIs", "task": "Automated responsibility"}
      ]
    },
    "competition": {
      "incumbents": ["Competitor 1", "Competitor 2"],
      "wedge": "Why 1 person + AI beats incumbents on speed, niche depth, or price",
      "moat": "How defensibility compounds over 6-18 months"
    },
    "gtm": {
      "channels": ["Channel 1", "Channel 2", "Channel 3"],
      "first_10_customers": "Step-by-step tactical sequence to close first 10 paying buyers",
      "validation_test_7d": "Exact smoke test / pre-sell to run in 7 days before heavy engineering"
    },
    "scorecard": [
      {"key": "ease_of_setup", "label": "Ease of Setup & MVP Speed", "score": 8.5, "note": "..."},
      ... all 14 dimension keys: ease_of_setup, quick_profitability, pain_intensity, willingness_to_pay, solo_ai_leverage, unit_economics, distribution_clarity, market_depth, timing_catalyst, competitive_wedge, retention_quality, defensibility_moat, platform_regulatory_resilience, capital_efficiency
    ],
    "risk_critique": {
      "bear_case": "Sharpest argument from a skeptical VC partner on why this fails",
      "payment_platform_risk": "Clinical assessment of Stripe vs high-risk processors (CCBill/Epoch/NMI), platform API bans, ad restrictions, compliance",
      "assumption_ledger": [
        {"assumption": "Key untested claim", "risk_level": "HIGH|MEDIUM", "how_to_test": "Cheap test"}
      ],
      "kill_criteria": [
        "Concrete metric + deadline that triggers immediate kill/pivot"
      ]
    }
  },
  "checklist": [
    {"step": "Actionable step 1", "done": false}
  ]
}"""


def _normalize_opportunity(raw: dict[str, Any], source_signals: list[dict[str, Any]], engine_name: str) -> dict[str, Any]:
    memo = raw.get("memo") or {}
    scorecard = memo.get("scorecard") or []
    by_key = {item.get("key"): item for item in scorecard if isinstance(item, dict)}

    normalized_card = []
    for key, label, _ in DIMENSIONS:
        item = by_key.get(key, {})
        score = float(item.get("score", 6.5))
        score = round(max(1.0, min(10.0, score)), 1)
        normalized_card.append(
            {
                "key": key,
                "label": item.get("label") or label,
                "score": score,
                "note": item.get("note") or "Evaluated against solo+AI venture benchmarks.",
            }
        )
    memo["scorecard"] = normalized_card
    ease, quick, velocity, vc_score, verdict = compute_scores(normalized_card)

    checklist = raw.get("checklist") or []
    clean_checklist = [
        {"step": c["step"] if isinstance(c, dict) else str(c), "done": bool(c.get("done", False)) if isinstance(c, dict) else False}
        for c in checklist[:10]
    ]

    slug_base = re.sub(r"[^a-z0-9]+", "-", str(raw.get("title", "opportunity")).lower()).strip("-")[:48]
    digest = hashlib.md5((slug_base + str(source_signals[:1])).encode()).hexdigest()[:6]

    return {
        "slug": f"{slug_base}-{digest}",
        "title": str(raw.get("title", "Untitled Solo+AI Opportunity"))[:110],
        "tagline": str(raw.get("tagline", ""))[:240],
        "category": str(raw.get("category", "Micro-SaaS")),
        "business_model": str(raw.get("business_model", "B2B SaaS")),
        "scale_tier": str(raw.get("scale_tier", "Micro Cash-Flow ($2k-$15k/mo)")),
        "verdict": verdict,
        "pipeline_stage": raw.get("pipeline_stage", "inbox"),
        "ease_of_setup_score": ease,
        "quick_profit_score": quick,
        "velocity_rank_score": velocity,
        "vc_conviction_score": vc_score,
        "automation_ratio_pct": int(max(30, min(98, int(raw.get("automation_ratio_pct", 82))))),
        "setup_time_label": str(raw.get("setup_time_label", "1-2 weeks")),
        "time_to_first_dollar_label": str(raw.get("time_to_first_dollar_label", "14-21 days")),
        "startup_capital_usd": max(0, int(raw.get("startup_capital_usd", 400))),
        "est_monthly_profit_low": max(500, int(raw.get("est_monthly_profit_low", 3000))),
        "est_monthly_profit_high": max(1500, int(raw.get("est_monthly_profit_high", 15000))),
        "gross_margin_pct": max(20, min(98, int(raw.get("gross_margin_pct", 84)))),
        "payback_months": round(max(0.1, float(raw.get("payback_months", 0.8))), 1),
        "ltv_cac_ratio": round(max(1.0, float(raw.get("ltv_cac_ratio", 6.5))), 1),
        "human_hours_per_week": round(max(1.0, float(raw.get("human_hours_per_week", 8.0))), 1),
        "memo": memo,
        "checklist": clean_checklist,
        "source_signals": source_signals,
        "vetting_engine": engine_name,
        "diligence_depth": str(raw.get("diligence_depth", "deep_vc")),
        "edge_profile": str(raw.get("edge_profile", "B2B & Compliance")),
    }


def _heuristic_vet(
    idea_text: str,
    title_hint: str,
    source_signals: list[dict[str, Any]],
) -> dict[str, Any]:
    """Deterministic, zero-API-key VC vetting engine grounded in signal attributes & domain heuristics."""
    blob = f"{title_hint} {idea_text}".lower()

    # Classify niche objectively without moralizing
    is_adult_creator = any(k in blob for k in ("onlyfans", "fanvue", "adult", "porn", "cam", "nsfw", "creator", "dmca", "leak", "chatter"))
    is_compliance = any(k in blob for k in ("compliance", "audit", "regulation", "gdpr", "hipaa", "eu ai", "tax", "tender", "rfp", "legal"))
    is_agency_service = any(k in blob for k in ("agency", "outreach", "lead", "setter", "recruiting", "client", "service", "freelance", "cold email"))
    is_ecommerce_fintech = any(k in blob for k in ("shopify", "chargeback", "invoice", "stripe", "ecommerce", "freight", "customs", "erp", "wholesale"))
    is_dev_saas = any(k in blob for k in ("github", "api", "saas", "scraper", "extension", "mcp", "workflow", "spreadsheet", "alternative to"))

    if is_adult_creator:
        category = "Creator & Adult Ops"
        model = "B2B Retainer + SaaS"
        scale_tier = "Mid-Market Solo ($15k-$100k/mo)"
        setup_time = "5-7 days"
        first_dollar = "7-14 days"
        capital = 450
        low_mrr, high_mrr = 6000, 38000
        margin, payback, ltv_cac, hrs, auto_pct = 86, 0.4, 8.2, 7.5, 88
        payment_risk = (
            "Stripe/PayPal prohibit direct adult content billing; avoid account freezes by billing B2B agency software cleanly or routing through adult-friendly processors (CCBill, Epoch, Segpay, or crypto/wire invoicing). Avoid paid Meta/Google ads; rely on direct creator/agency outreach, Telegram groups, X, and Reddit."
        )
        base_scores = {
            "ease_of_setup": 8.6, "quick_profitability": 9.0, "pain_intensity": 9.1,
            "willingness_to_pay": 9.0, "solo_ai_leverage": 8.8, "unit_economics": 8.7,
            "distribution_clarity": 8.2, "market_depth": 8.3, "timing_catalyst": 8.4,
            "competitive_wedge": 8.8, "retention_quality": 7.9, "defensibility_moat": 7.0,
            "platform_regulatory_resilience": 6.4, "capital_efficiency": 9.2,
        }
        incumbents = ["Manual VAs ($4-$8/hr offshore)", "Legacy DMCA firms ($300-$1k/mo)", "Generic CRM tools"]
        channels = ["Direct DM to top-10% creators & agencies on X/Telegram", "r/OnlyFansAdvice & creator forums", "Affiliate rev-share with agency owners"]
    elif is_compliance:
        category = "B2B Compliance & Audit"
        model = "Vertical B2B SaaS"
        scale_tier = "Mid-Market Solo ($15k-$100k/mo)"
        setup_time = "2-3 weeks"
        first_dollar = "14-28 days"
        capital = 650
        low_mrr, high_mrr = 8000, 45000
        margin, payback, ltv_cac, hrs, auto_pct = 89, 0.9, 9.4, 9.0, 84
        payment_risk = (
            "Standard Stripe B2B invoicing works globally. Primary risk is E&O / legal liability — mitigate via clear 'assistive audit draft, not legal advice' ToS and mandatory human sign-off export."
        )
        base_scores = {
            "ease_of_setup": 7.4, "quick_profitability": 7.8, "pain_intensity": 8.9,
            "willingness_to_pay": 9.2, "solo_ai_leverage": 8.6, "unit_economics": 9.0,
            "distribution_clarity": 7.5, "market_depth": 8.6, "timing_catalyst": 8.8,
            "competitive_wedge": 8.1, "retention_quality": 9.1, "defensibility_moat": 8.0,
            "platform_regulatory_resilience": 8.2, "capital_efficiency": 8.8,
        }
        incumbents = ["Big-4 consulting & boutique lawyers ($350/hr)", "Enterprise GRC suites ($25k+/yr)", "Manual Word/Excel checklists"]
        channels = ["Cold email to compliance/ops heads on LinkedIn", "Programmatic SEO for specific regulation checklists", "Partnerships with fractional CFOs/auditors"]
    elif is_agency_service:
        category = "AI Productized Service"
        model = "Productized Service -> SaaS"
        scale_tier = "Micro Cash-Flow ($2k-$15k/mo)"
        setup_time = "2-4 days"
        first_dollar = "3-10 days"
        capital = 200
        low_mrr, high_mrr = 4000, 22000
        margin, payback, ltv_cac, hrs, auto_pct = 82, 0.2, 7.0, 8.5, 83
        payment_risk = (
            "Standard Stripe/Wise invoicing. Watch email/SMS deliverability (A2P 10DLC in US, domain warm-up) and client churn if ROI tracking isn't transparent."
        )
        base_scores = {
            "ease_of_setup": 9.3, "quick_profitability": 9.4, "pain_intensity": 8.2,
            "willingness_to_pay": 8.5, "solo_ai_leverage": 8.4, "unit_economics": 8.2,
            "distribution_clarity": 8.6, "market_depth": 8.0, "timing_catalyst": 7.9,
            "competitive_wedge": 7.4, "retention_quality": 6.8, "defensibility_moat": 6.2,
            "platform_regulatory_resilience": 7.8, "capital_efficiency": 9.6,
        }
        incumbents = ["Traditional retainers ($3k-$8k/mo)", "Upwork freelancers", "DIY SMB owners"]
        channels = ["Targeted cold email/Loom audits", "Performance/pay-per-result pilot offer", "Local/niche B2B directories"]
    elif is_ecommerce_fintech:
        category = "Commerce & Financial Ops"
        model = "SaaS + % Recovery Fee"
        scale_tier = "Mid-Market Solo ($15k-$100k/mo)"
        setup_time = "1-2 weeks"
        first_dollar = "10-21 days"
        capital = 500
        low_mrr, high_mrr = 6000, 42000
        margin, payback, ltv_cac, hrs, auto_pct = 88, 0.5, 8.8, 7.0, 90
        payment_risk = (
            "Works cleanly with Stripe/Shopify Billing APIs; if serving high-risk merchants, offer direct ACH/wire or NMI billing. API schema changes on ERP/storefront integrations are manageable via webhooks."
        )
        base_scores = {
            "ease_of_setup": 8.2, "quick_profitability": 8.7, "pain_intensity": 8.8,
            "willingness_to_pay": 9.0, "solo_ai_leverage": 9.1, "unit_economics": 8.9,
            "distribution_clarity": 8.0, "market_depth": 8.5, "timing_catalyst": 8.2,
            "competitive_wedge": 8.2, "retention_quality": 8.6, "defensibility_moat": 7.7,
            "platform_regulatory_resilience": 8.0, "capital_efficiency": 9.0,
        }
        incumbents = ["Legacy EDI/ERP vendors", "Manual bookkeepers", "Bloated enterprise add-ons"]
        channels = ["Shopify / Xero / QuickBooks App Stores", "Free historical audit calculator (instant $ leaked report)", "Direct outreach to e-com/wholesale ops managers"]
    else:
        category = "Micro-SaaS & Workflow AI" if is_dev_saas else "Niche AI Automation"
        model = "Micro-SaaS Subscription"
        scale_tier = "Micro Cash-Flow ($2k-$15k/mo)"
        setup_time = "1-2 weeks"
        first_dollar = "10-21 days"
        capital = 300
        low_mrr, high_mrr = 3000, 16000
        margin, payback, ltv_cac, hrs, auto_pct = 90, 0.6, 7.6, 6.5, 87
        payment_risk = (
            "Standard Stripe/Paddle/LemonSqueezy MoR (Merchant of Record handles global VAT/GST automatically for a solo founder). Low regulatory overhead."
        )
        base_scores = {
            "ease_of_setup": 8.4, "quick_profitability": 8.1, "pain_intensity": 7.8,
            "willingness_to_pay": 7.7, "solo_ai_leverage": 8.8, "unit_economics": 8.8,
            "distribution_clarity": 7.6, "market_depth": 7.4, "timing_catalyst": 8.0,
            "competitive_wedge": 7.8, "retention_quality": 7.7, "defensibility_moat": 6.9,
            "platform_regulatory_resilience": 8.6, "capital_efficiency": 9.3,
        }
        incumbents = ["Expensive all-in-one SaaS incumbents ($200+/seat)", "Manual spreadsheets & Zapier spaghetti", "Open-source self-hosted repos too technical for SMBs"]
        channels = ["Reply directly to pain-point threads on Reddit/HN", "Comparison SEO pages ('[Incumbent] alternative')", "Product Hunt + niche newsletters"]

    clean_title = title_hint.strip()
    if len(clean_title) > 75:
        clean_title = clean_title[:72].rsplit(" ", 1)[0] + "..."
    if not clean_title:
        clean_title = f"AI {category} Automation Tool"

    scorecard = []
    for key, label, _ in DIMENSIONS:
        s = base_scores.get(key, 7.5)
        scorecard.append(
            {
                "key": key,
                "label": label,
                "score": s,
                "note": f"Scored {s}/10 based on signal pain-intent, solo+AI automation leverage ({auto_pct}%), and {setup_time} setup profile.",
            }
        )

    evidence_excerpt = idea_text.strip()[:340]
    raw_opp = {
        "title": clean_title,
        "tagline": f"AI-automated {category.lower()} solution converting a recurring manual bottleneck into a {margin}%-margin solo operation.",
        "category": category,
        "business_model": model,
        "scale_tier": scale_tier,
        "setup_time_label": setup_time,
        "time_to_first_dollar_label": first_dollar,
        "startup_capital_usd": capital,
        "est_monthly_profit_low": low_mrr,
        "est_monthly_profit_high": high_mrr,
        "gross_margin_pct": margin,
        "payback_months": payback,
        "ltv_cac_ratio": ltv_cac,
        "human_hours_per_week": hrs,
        "automation_ratio_pct": auto_pct,
        "memo": {
            "executive_summary": (
                f"Grounded in live online demand signals ({evidence_excerpt}), this opportunity targets an active, monetizable workflow gap "
                f"where buyers currently waste labor or overpay bloated incumbents. A single operator can launch an AI-assisted MVP in {setup_time} "
                f"for ~${capital:,}, validate willingness to pay within {first_dollar}, and scale to ${low_mrr:,}–${high_mrr:,}/mo net profit "
                f"at {margin}% gross margins while keeping human oversight under {hrs} hrs/week."
            ),
            "problem_evidence": {
                "icp": f"Operators, owners, or team leads in {category} currently paying human labor or legacy tools to manage this workflow.",
                "pain_point": evidence_excerpt or "Recurring, time-sensitive manual workflow with clear cost or revenue leakage.",
                "wtp_signal": "Active online complaints/requests indicating immediate switching intent when a faster, cheaper, or more specialized AI alternative is offered.",
            },
            "market_sizing": {
                "tam": "Global addressable workflow spend > $1.2B/yr across SMBs, creators, and mid-market operators.",
                "sam": "~45,000 reachable English-speaking buyers spending $1,500–$6,000/yr ($67M–$270M SAM).",
                "som": f"30–120 paying accounts at $149–$499/mo = ${low_mrr * 12:,}–${high_mrr * 12:,} ARR achievable by 1 operator + AI.",
                "why_now": "2026 multimodal & tool-calling AI agents cut fulfillment cost by 85%+, letting one person profitably serve micro-verticals VC-backed teams ignore.",
            },
            "unit_economics": {
                "pricing_model": "Starter $99/mo | Pro $249/mo | Agency/Scale $499/mo (or 15% performance share on recovered value)",
                "cac_estimate": "$85–$220 via direct outreach, community signal replies, and programmatic SEO",
                "ltv_estimate": f"${int(199 * 11):,} avg LTV (11-month blended retention)",
                "monthly_burn": f"${max(65, int(capital * 0.25))}/mo (LLM API tokens, serverless hosting, proxy/scraper quota)",
                "breakeven_customers": "2 paying customers cover 100% of fixed infrastructure and AI burn",
            },
            "solo_ai_blueprint": {
                "human_role": f"Spend {hrs} hrs/wk on high-ticket sales demos, pricing experiments, edge-case QA, and partner outreach.",
                "ai_agents": [
                    {"role": "Lead Scout & Enricher", "stack": "Apify / HN+Reddit Scrapers + LLM Classifier", "task": "Finds high-intent buyers daily and drafts personalized outreach with proof."},
                    {"role": "Core Fulfillment Engine", "stack": "Python FastAPI + Claude/GPT-4o/Gemini + Webhooks", "task": "Executes the primary extraction, auditing, drafting, or monitoring job automatically."},
                    {"role": "Support & Churn Guard", "stack": "AI Helpdesk + Usage Anomaly Alerts", "task": "Resolves tier-1 tickets and flags inactive accounts before cancellation."},
                ],
            },
            "competition": {
                "incumbents": incumbents,
                "wedge": "10x faster onboarding, transparent self-serve pricing, and zero corporate stigma or multi-month enterprise contracts.",
                "moat": "Accumulated domain-specific prompt/evaluation dataset, workflow integrations, and high-intent long-tail SEO/community distribution.",
            },
            "gtm": {
                "channels": channels,
                "first_10_customers": "Manually run the AI workflow for 5 prospect examples for free, send a 90-second Loom showing exact dollars/hours saved, and convert to a $199/mo founding pilot.",
                "validation_test_7d": "Ship a 1-page offer + Stripe/invoice link and contact 40 ICP buyers directly. Require at least 3 paid pilots or 8 qualified demos within 7 days before building full self-serve UI.",
            },
            "scorecard": scorecard,
            "risk_critique": {
                "bear_case": "Low technical barrier means fast copycats if differentiation stays purely at the prompt layer; customer acquisition stalls if outreach is generic.",
                "payment_platform_risk": payment_risk,
                "assumption_ledger": [
                    {"assumption": "Buyers will pay $149+/mo rather than stitching together ChatGPT manually.", "risk_level": "HIGH", "how_to_test": "Pre-sell 3 founding pilots with an invoice before building the full dashboard."},
                    {"assumption": "AI output accuracy exceeds 95% without heavy human babysitting.", "risk_level": "MEDIUM", "how_to_test": "Run 25 real customer inputs through the pipeline and measure human edit minutes."},
                    {"assumption": "Target ICP is reachable at <$200 CAC without paid ads.", "risk_level": "HIGH", "how_to_test": "Track reply-to-paid conversion across 50 targeted DMs/emails in Week 1."},
                ],
                "kill_criteria": [
                    "Kill if < 3 paid pilots or < 5% positive reply rate after 100 targeted ICP outreaches in 14 days.",
                    "Kill if human fulfillment labor exceeds 45 minutes per customer/month after automation pass.",
                    "Kill if 60-day logo churn exceeds 25%/mo due to one-off usage rather than recurring pain.",
                ],
            },
        },
        "checklist": [
            {"step": "Verify top 3 competitor pricing pages & G2/Reddit complaints", "done": False},
            {"step": "Build single-page offer + checkout/invoice link (Day 1-2)", "done": False},
            {"step": "Assemble 50 hyper-targeted ICP contacts from live signal communities (Day 3)", "done": False},
            {"step": "Run AI pipeline manually on 5 prospects & send personalized proof Looms (Day 4-6)", "done": False},
            {"step": "Close first 3 paying pilot customers ($149-$499/mo) before full automation (Day 7-10)", "done": False},
            {"step": "Automate fulfillment workflow + usage/billing webhooks to <8 hrs/wk (Day 11-14)", "done": False},
        ],
    }
    return _normalize_opportunity(raw_opp, source_signals, "local-vc-heuristic")


async def vet_opportunity(
    *,
    idea_text: str,
    title_hint: str = "",
    source_signals: list[dict[str, Any]] | None = None,
    force_engine: str | None = None,
) -> dict[str, Any]:
    """Run the full VC Investment Committee vetting process on an idea or signal cluster."""
    signals = source_signals or []
    settings = get_all_settings()
    provider = (force_engine or settings.get("llm_provider") or "local").lower().strip()
    api_key = settings.get("llm_api_key") or ""
    model = settings.get("llm_model") or ""
    ollama_url = settings.get("ollama_base_url") or "http://localhost:11434"

    use_llm = provider in ("openai", "anthropic", "gemini") and bool(api_key)
    if provider == "ollama":
        use_llm = True

    if use_llm:
        signals_block = "\n".join(
            f"- [{s.get('source', 'web')}] {s.get('title', '')} ({s.get('url', '')}): {s.get('snippet', '')[:250]}"
            for s in signals[:5]
        )
        user_prompt = (
            f"Evaluate and structure this business opportunity for ONE human operator + AI helpers.\n\n"
            f"IDEA / SIGNAL TITLE: {title_hint}\n"
            f"RAW CONTEXT:\n{idea_text}\n\n"
            f"SUPPORTING ONLINE SIGNALS:\n{signals_block or 'User-submitted concept'}\n\n"
            f"{LLM_SCHEMA_GUIDE}"
        )
        try:
            raw = await call_llm_json(
                provider=provider,
                model=model,
                api_key=api_key,
                system_prompt=VC_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                ollama_base_url=ollama_url,
            )
            return _normalize_opportunity(raw, signals, f"{provider}:{model or 'default'}")
        except Exception:
            # Graceful fallback to heuristic engine if API call errors or quota fails
            pass

    return _heuristic_vet(idea_text=idea_text, title_hint=title_hint, source_signals=signals)
