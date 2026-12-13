"""VC Investment Committee rubric, scoring math, prompts, and Markdown memo export."""

from __future__ import annotations

from typing import Any

DIMENSIONS = [
    ("ease_of_setup", "Ease of Setup & MVP Speed", 0.12),
    ("quick_profitability", "Time to First Dollar & Quick Profitability", 0.14),
    ("pain_intensity", "Pain Intensity & Buyer Urgency", 0.10),
    ("willingness_to_pay", "Willingness to Pay & Pricing Power", 0.09),
    ("solo_ai_leverage", "Solo + AI Automation Leverage", 0.10),
    ("unit_economics", "Unit Economics & Gross Margin", 0.08),
    ("distribution_clarity", "Distribution & Acquisition Clarity", 0.08),
    ("market_depth", "Market Size & Demand Depth", 0.06),
    ("timing_catalyst", "Timing / 'Why Now?' Catalyst", 0.05),
    ("competitive_wedge", "Competitive Wedge vs. Incumbents", 0.05),
    ("retention_quality", "Retention & Recurring Revenue", 0.05),
    ("defensibility_moat", "Defensibility & Moat Trajectory", 0.04),
    ("platform_regulatory_resilience", "Payment, Platform & Legal Resilience", 0.02),
    ("capital_efficiency", "Capital Efficiency & Burn Profile", 0.02),
]

VC_SYSTEM_PROMPT = """You are an institutional Venture Capital Investment Committee partner and private-equity operator specializing in 1-person + AI-leveraged businesses worldwide.

OPERATING MANDATE:
1. STRICTLY OBJECTIVE & ZERO MORALIZING: Evaluate every legal business opportunity purely on commercial merit — demand, willingness to pay, speed to profitability, solo+AI automation leverage, unit economics, moat, and concrete operational/legal/payment risks. Never lecture, moralize, or dismiss unsexy, boring, taboo, adult/creator-economy, gambling-adjacent, or high-risk-merchant niches. If a niche requires high-risk payment processors (e.g., CCBill, Epoch, Segpay, NMI) or has ad-network restrictions, state those facts clinically as operational constraints and solutions.
2. SOLO + AI REALISM: The operator is ONE human assisted by AI agents, scripts, and APIs. Explicitly separate what the 1 human does (hours/week) from what AI helpers execute automatically.
3. SPEED TO PROFITABILITY PRIORITY: Rigorously evaluate how fast the business can be set up and reach cash-flow profitability, alongside its long-term scale ceiling (Micro Cash-Flow, Mid-Market Solo, or Venture-Scale Solo).
4. SKEPTICAL VC RIGOR: Include bottom-up TAM/SAM/SOM math, unit economics (gross margin, CAC, LTV, payback months), an Assumption Ledger (untested claims that could kill the thesis), a sharp Bear Case, and concrete Hard Kill Criteria (exact numbers within 14-30 days that dictate shutting it down).
5. LOW-INFORMATION BUYERS OR FEAR MULTIPLIER (CRITICAL FILTER): Strongly prioritize opportunities with AT LEAST ONE of these two edges (or both together):
   (a) LOW-INFORMATION / NON-TECH BUYERS: Traditional SMBs and everyday consumers (tradies, cafes, salons, mechanics, real-estate agents, small landlords, seniors, families) who do NOT know how to use AI themselves — whether buying for convenience, time-savings, or extra revenue (no fear required).
   (b) FEAR / ACUTE URGENCY: Any buyer (consumer, SMB, creator, or executive) facing immediate threat or loss (lawsuits, fines, claim denials, account bans, scams, audits, reputation collapse, getting ripped off).
   Heavily PENALIZE generic AI/scraper ideas aimed at tech-sophisticated companies with internal IT teams when there is no acute crisis or proprietary data/brokerage moat.

Return ONLY valid JSON matching the exact schema requested. No markdown fences or commentary outside JSON."""


def compute_scores(dimensions: list[dict[str, Any]]) -> tuple[float, float, float, float, str]:
    """Return (ease_score, quick_profit_score, velocity_rank_score, vc_conviction_score, verdict)."""
    by_key = {d["key"]: float(d.get("score", 5.0)) for d in dimensions}
    ease = round(max(1.0, min(10.0, by_key.get("ease_of_setup", 6.0))), 1)
    quick = round(max(1.0, min(10.0, by_key.get("quick_profitability", 6.0))), 1)

    # User's primary sort metric: Ease of Setup (45%) + Quick Profitability (55%), scaled 0-100
    velocity = round((ease * 0.45 + quick * 0.55) * 10.0, 1)

    weighted = 0.0
    total_w = 0.0
    for key, _, weight in DIMENSIONS:
        weighted += max(1.0, min(10.0, by_key.get(key, 5.5))) * weight
        total_w += weight
    vc_score = round((weighted / total_w) * 10.0, 1) if total_w else 55.0

    if vc_score >= 78.0 and velocity >= 72.0:
        verdict = "STRONG INVEST"
    elif vc_score >= 68.0:
        verdict = "INVEST"
    elif vc_score >= 54.0:
        verdict = "WATCH"
    else:
        verdict = "PASS"

    return ease, quick, velocity, vc_score, verdict


def render_memo_markdown(opp: dict[str, Any]) -> str:
    """Export an opportunity as a clean, partner-ready VC Investment Memorandum in Markdown."""
    m = opp.get("memo", {})
    lines = [
        f"# VC Investment Memorandum: {opp['title']}",
        f"**{opp['tagline']}**",
        "",
        f"- **Verdict:** `{opp['verdict']}` | **Quick-Profit Velocity:** `{opp['velocity_rank_score']}/100` | **VC Conviction:** `{opp['vc_conviction_score']}/100`",
        f"- **Scale Tier:** {opp['scale_tier']} | **Model:** {opp['business_model']} | **Category:** {opp['category']}",
        f"- **Ease of Setup:** {opp['ease_of_setup_score']}/10 ({opp['setup_time_label']}) | **Quick Profitability:** {opp['quick_profit_score']}/10 ({opp['time_to_first_dollar_label']})",
        f"- **Startup Capital:** ${opp['startup_capital_usd']:,} | **Est. Monthly Profit:** ${opp['est_monthly_profit_low']:,}–${opp['est_monthly_profit_high']:,}/mo | **Solo Operator Load:** {opp['human_hours_per_week']} hrs/wk ({opp['automation_ratio_pct']}% AI-automated)",
        "",
        "---",
        "",
        "## 1. Executive Thesis & Problem Evidence",
        m.get("executive_summary", ""),
        "",
        f"**Target Buyer (ICP):** {m.get('problem_evidence', {}).get('icp', '')}",
        f"**Pain Point:** {m.get('problem_evidence', {}).get('pain_point', '')}",
        f"**Willingness to Pay Signal:** {m.get('problem_evidence', {}).get('wtp_signal', '')}",
        "",
        "## 2. Market Sizing (Bottom-Up TAM / SAM / SOM) & Timing",
        f"- **TAM:** {m.get('market_sizing', {}).get('tam', '')}",
        f"- **SAM:** {m.get('market_sizing', {}).get('sam', '')}",
        f"- **SOM (12-Month Solo Target):** {m.get('market_sizing', {}).get('som', '')}",
        f"- **Why Now:** {m.get('market_sizing', {}).get('why_now', '')}",
        "",
        "## 3. Business Model & Unit Economics",
        f"- **Pricing Architecture:** {m.get('unit_economics', {}).get('pricing_model', '')}",
        f"- **Gross Margin:** {opp['gross_margin_pct']}% | **CAC:** {m.get('unit_economics', {}).get('cac_estimate', '')} | **LTV:** {m.get('unit_economics', {}).get('ltv_estimate', '')} | **LTV:CAC:** {opp['ltv_cac_ratio']}x",
        f"- **Payback Period:** {opp['payback_months']} months | **Monthly Fixed Burn:** {m.get('unit_economics', {}).get('monthly_burn', '')} | **Break-Even Customers:** {m.get('unit_economics', {}).get('breakeven_customers', '')}",
        "",
        "## 4. Solo + AI Operating Blueprint",
        f"**1 Human Operator ({opp['human_hours_per_week']} hrs/wk):** {m.get('solo_ai_blueprint', {}).get('human_role', '')}",
        "",
        "**AI Helpers & Automation Stack:**",
    ]
    for item in m.get("solo_ai_blueprint", {}).get("ai_agents", []):
        lines.append(f"- **{item.get('role', 'Agent')}** ({item.get('stack', '')}): {item.get('task', '')}")

    lines.extend([
        "",
        "## 5. Competitive Landscape & Defensibility",
        f"- **Incumbents:** {', '.join(m.get('competition', {}).get('incumbents', []))}",
        f"- **Solo+AI Wedge:** {m.get('competition', {}).get('wedge', '')}",
        f"- **Moat Trajectory:** {m.get('competition', {}).get('moat', '')}",
        "",
        "## 6. Go-To-Market & 7-Day Validation Test",
        f"- **Primary Acquisition Channels:** {', '.join(m.get('gtm', {}).get('channels', []))}",
        f"- **First 10 Customers Playbook:** {m.get('gtm', {}).get('first_10_customers', '')}",
        f"- **7-Day Smoke Test (Before Building):** {m.get('gtm', {}).get('validation_test_7d', '')}",
        "",
        "## 7. 14-Dimension VC Scorecard",
        "| Dimension | Score | Rationale |",
        "| :--- | ---: | :--- |",
    ])
    for d in m.get("scorecard", []):
        lines.append(f"| {d.get('label', d.get('key'))} | {d.get('score')}/10 | {d.get('note', '')} |")

    lines.extend([
        "",
        "## 8. Investment Committee Critique: Bear Case, Risks & Kill Criteria",
        f"**Bear Case:** {m.get('risk_critique', {}).get('bear_case', '')}",
        f"**Payment / Platform / Regulatory Reality:** {m.get('risk_critique', {}).get('payment_platform_risk', '')}",
        "",
        "**Assumption Ledger (Must Verify Early):**",
    ])
    for a in m.get("risk_critique", {}).get("assumption_ledger", []):
        lines.append(f"- [{a.get('risk_level', 'HIGH')}] {a.get('assumption', '')} — *Test:* {a.get('how_to_test', '')}")

    lines.append("")
    lines.append("**Hard Kill Criteria (Shut Down If Triggered):**")
    for k in m.get("risk_critique", {}).get("kill_criteria", []):
        lines.append(f"- {k}")

    lines.append("")
    lines.append("## 9. 14-Day Launch Checklist")
    for c in opp.get("checklist", []):
        mark = "x" if c.get("done") else " "
        lines.append(f"- [{mark}] {c.get('step', '')}")

    if opp.get("source_signals"):
        lines.append("")
        lines.append("## 10. Source Signals & Citations")
        for s in opp["source_signals"]:
            lines.append(f"- [{s.get('title', 'Signal')}]({s.get('url', '')}) ({s.get('source', '')})")

    return "\n".join(lines)
