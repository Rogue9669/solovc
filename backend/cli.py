"""CLI runner for SoloVC (use from terminal, cron, or Antigravity scheduled tasks)."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from backend.database import (
    get_dashboard_stats,
    init_db,
    list_opportunities,
    list_scrape_runs,
    list_signals,
    mark_signal_status,
    save_opportunity,
)
from backend.scrapers.orchestrator import run_scout_pipeline
from backend.vetting.engine import _normalize_opportunity, vet_opportunity
from backend.vetting.rubric import render_memo_markdown
from backend.vetting.seed_portfolio import seed_initial_portfolio_if_empty


async def _cmd_scout(vet_limit: int) -> None:
    init_db()
    res = await run_scout_pipeline(trigger_type="scheduled_antigravity", auto_vet_limit=vet_limit)
    print(json.dumps(res, indent=2))


async def _cmd_vet(title: str, desc: str) -> None:
    init_db()
    opp = await vet_opportunity(idea_text=desc, title_hint=title)
    saved = save_opportunity(opp)
    print(render_memo_markdown(saved))


def _cmd_list(sort_by: str) -> None:
    init_db()
    seed_initial_portfolio_if_empty()
    opps = list_opportunities(sort_by=sort_by)
    for i, o in enumerate(opps, 1):
        print(
            f"{i:>2}. [{o['verdict']:<13}] Vel:{o['velocity_rank_score']:>5.1f} | VC:{o['vc_conviction_score']:>5.1f} | "
            f"Setup:{o['setup_time_label']:<11} | 1st$:{o['time_to_first_dollar_label']:<10} | "
            f"${o['startup_capital_usd']:>4} | {o['title']}"
        )


def _cmd_top_signals(limit: int) -> None:
    init_db()
    sigs = list_signals(status="new", limit=limit)
    compact = [
        {
            "id": s["id"],
            "source": s["source"],
            "pain_score": s["pain_score"],
            "engagement_score": s["engagement_score"],
            "title": s["title"],
            "url": s["url"],
            "snippet": s["snippet"][:400],
            "matched_query": s["matched_query"],
        }
        for s in sigs
    ]
    print(json.dumps(compact, indent=2))


def _cmd_ingest_json(file_path: str, engine_name: str) -> None:
    init_db()
    raw_data = json.loads(Path(file_path).read_text(encoding="utf-8"))
    items = raw_data if isinstance(raw_data, list) else [raw_data]
    saved_ids = []
    for item in items:
        source_signals = item.get("source_signals", [])
        normalized = _normalize_opportunity(item, source_signals, engine_name)
        saved = save_opportunity(normalized)
        saved_ids.append({"id": saved["id"], "title": saved["title"], "velocity": saved["velocity_rank_score"], "verdict": saved["verdict"]})
        for sig in source_signals:
            if isinstance(sig, dict) and sig.get("id"):
                mark_signal_status(sig["id"], "vetted", saved["id"])
    print(json.dumps({"ingested": len(saved_ids), "opportunities": saved_ids}, indent=2))


def _cmd_dump_json(signals_limit: int) -> None:
    init_db()
    seed_initial_portfolio_if_empty()
    payload = {
        "stats": get_dashboard_stats(),
        "opportunities": list_opportunities(sort_by="velocity"),
        "signals": list_signals(limit=signals_limit),
        "runs": list_scrape_runs(limit=15),
    }
    print(json.dumps(payload))


def main() -> None:
    parser = argparse.ArgumentParser(description="SoloVC CLI — Autonomous Solo+AI VC Scout")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scout = sub.add_parser("scout", help="Run online scrapers and optionally auto-vet top signals")
    p_scout.add_argument("--vet", type=int, default=0, help="Max new high-pain signals to auto-vet locally")

    p_vet = sub.add_parser("vet", help="Run VC vetting on an idea")
    p_vet.add_argument("--title", required=True)
    p_vet.add_argument("--desc", required=True)

    p_list = sub.add_parser("list", help="List ranked opportunities")
    p_list.add_argument("--sort", default="velocity", choices=["velocity", "quick_profit", "ease_of_setup", "vc_score", "lowest_capital", "highest_upside"])

    p_top = sub.add_parser("top-signals", help="Print top unvetted signals as JSON for LLM vetting")
    p_top.add_argument("--limit", type=int, default=15)

    p_ing = sub.add_parser("ingest-json", help="Ingest LLM-vetted VC memo JSON into SQLite")
    p_ing.add_argument("--file", required=True)
    p_ing.add_argument("--engine", default="antigravity-google-llm")

    p_dump = sub.add_parser("dump-json", help="Dump full database state as JSON for dashboard export")
    p_dump.add_argument("--signals-limit", type=int, default=60)

    args = parser.parse_args()
    if args.command == "scout":
        asyncio.run(_cmd_scout(args.vet))
    elif args.command == "vet":
        asyncio.run(_cmd_vet(args.title, args.desc))
    elif args.command == "list":
        _cmd_list(args.sort)
    elif args.command == "top-signals":
        _cmd_top_signals(args.limit)
    elif args.command == "ingest-json":
        _cmd_ingest_json(args.file, args.engine)
    elif args.command == "dump-json":
        _cmd_dump_json(args.signals_limit)


if __name__ == "__main__":
    main()
