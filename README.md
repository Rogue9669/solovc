# SoloVC — Autonomous Solo+AI Deal Sourcing & VC Vetting Terminal

**SoloVC** continuously monitors online communities, product launches, software complaints, GitHub trends, and macro news for **one-person + AI business opportunities**, then runs every candidate through an **institutional Venture Capital Investment Committee vetting pipeline**.

## Key Capabilities
- **Ongoing Automated Online Scouting (APScheduler + CLI):** Scrapes Hacker News (Algolia API), Reddit pain points (keyless search RSS), Product Hunt launches, G2/Capterra/App-Store complaint gaps, Google News/YC RFS/regulatory shifts, GitHub rising automation repos, and an integrated `mvanhorn/last30days-skill` deep-social adapter.
- **Ranked by Ease of Setup & Quick Profitability:** Default sort uses a **Quick-Profit Velocity Score** (45% Ease of Setup + 55% Speed to First Dollar / Profitability), with instant switching to Fastest Profitability, Easiest Setup, Highest VC Conviction, Lowest Startup Capital, or Highest Monthly Profit.
- **Supports Every Scale Tier:** Evaluates `Micro Cash-Flow ($2k–$15k/mo)`, `Mid-Market Solo ($15k–$100k/mo)`, and `Venture-Scale Solo ($1M+ ARR)` plays side-by-side.
- **Institutional VC Vetting Rubric (Zero Moralizing):**
  - 14-dimension weighted VC Scorecard & IC Verdict (`STRONG INVEST` / `INVEST` / `WATCH` / `PASS`)
  - Bottom-up TAM / SAM / SOM & Unit Economics (Gross Margin, CAC, LTV, Payback, Break-Even)
  - Explicit **1 Human vs. AI Helpers** Operating Blueprint & Automation Ratio %
  - Competitive Wedge, GTM First-10-Customers Playbook & 7-Day Pre-Build Smoke Test
  - Bear Case, **Objective Payment/Platform/Regulatory Reality** (including high-risk processor routing like CCBill/Epoch/NMI where relevant), Assumption Ledger, and Hard Kill Criteria
  - Interactive 14-Day Launch Checklist & one-click Markdown VC Memo export (`.md`)
- **Works Out of the Box + Pluggable LLMs:** Ships with a built-in signal-grounded VC heuristic engine (zero API keys required) and upgrades cleanly via the Settings UI to **OpenAI**, **Anthropic**, **Google Gemini**, or **local Ollama**.

## Quick Start
```bash
cd /home/antigravity/solovc
pip install -r requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

## CLI / Cron Usage
```bash
# Run a live multi-source online scrape and auto-vet top 3 new high-pain signals
python3 -m backend.cli scout --vet 3

# List ranked opportunities in terminal
python3 -m backend.cli list --sort velocity

# Vet a custom idea directly and print a Markdown VC Investment Memo
python3 -m backend.cli vet --title "My Idea" --desc "Detailed context..."
```
