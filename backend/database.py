"""SQLite persistence layer for SoloVC signals, VC-vetted opportunities, runs, and settings."""

from __future__ import annotations

import json
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

from backend.config import BUNDLED_SEED_DB_PATH, DB_PATH, DEFAULT_SETTINGS


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _bootstrap_seed_db_if_needed() -> None:
    """When deployed with an empty mounted persistent volume, copy bundled seed DB once."""
    if DB_PATH.exists() and DB_PATH.stat().st_size > 0:
        return
    if BUNDLED_SEED_DB_PATH.exists() and BUNDLED_SEED_DB_PATH.resolve() != DB_PATH.resolve():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BUNDLED_SEED_DB_PATH, DB_PATH)


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    _bootstrap_seed_db_if_needed()
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS signals (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                source_category TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                snippet TEXT NOT NULL DEFAULT '',
                author TEXT NOT NULL DEFAULT '',
                engagement_score REAL NOT NULL DEFAULT 0,
                pain_score REAL NOT NULL DEFAULT 0,
                matched_query TEXT NOT NULL DEFAULT '',
                published_at TEXT NOT NULL DEFAULT '',
                fetched_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'new',
                opportunity_id TEXT,
                raw_json TEXT NOT NULL DEFAULT '{}'
            );

            CREATE INDEX IF NOT EXISTS idx_signals_fetched ON signals(fetched_at DESC);
            CREATE INDEX IF NOT EXISTS idx_signals_source ON signals(source);
            CREATE INDEX IF NOT EXISTS idx_signals_status ON signals(status);

            CREATE TABLE IF NOT EXISTS opportunities (
                id TEXT PRIMARY KEY,
                slug TEXT UNIQUE,
                title TEXT NOT NULL,
                tagline TEXT NOT NULL,
                category TEXT NOT NULL,
                business_model TEXT NOT NULL,
                scale_tier TEXT NOT NULL,
                verdict TEXT NOT NULL,
                pipeline_stage TEXT NOT NULL DEFAULT 'inbox',

                -- Core ranking scores (user priority: ease of setup + quick profitability)
                ease_of_setup_score REAL NOT NULL,
                quick_profit_score REAL NOT NULL,
                velocity_rank_score REAL NOT NULL,
                vc_conviction_score REAL NOT NULL,
                automation_ratio_pct INTEGER NOT NULL,

                -- Operational & financial summary fields for fast table sorting/filtering
                setup_time_label TEXT NOT NULL,
                time_to_first_dollar_label TEXT NOT NULL,
                startup_capital_usd INTEGER NOT NULL,
                est_monthly_profit_low INTEGER NOT NULL,
                est_monthly_profit_high INTEGER NOT NULL,
                gross_margin_pct INTEGER NOT NULL,
                payback_months REAL NOT NULL,
                ltv_cac_ratio REAL NOT NULL,
                human_hours_per_week REAL NOT NULL,

                -- Full institutional VC Investment Memo (structured JSON)
                memo_json TEXT NOT NULL,
                checklist_json TEXT NOT NULL DEFAULT '[]',
                source_signals_json TEXT NOT NULL DEFAULT '[]',

                vetting_engine TEXT NOT NULL DEFAULT 'local',
                user_notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_opp_velocity ON opportunities(velocity_rank_score DESC);
            CREATE INDEX IF NOT EXISTS idx_opp_vc ON opportunities(vc_conviction_score DESC);
            CREATE INDEX IF NOT EXISTS idx_opp_stage ON opportunities(pipeline_stage);

            CREATE TABLE IF NOT EXISTS scrape_runs (
                id TEXT PRIMARY KEY,
                trigger_type TEXT NOT NULL,
                started_at TEXT NOT NULL,
                finished_at TEXT,
                status TEXT NOT NULL,
                sources_json TEXT NOT NULL DEFAULT '[]',
                signals_fetched INTEGER NOT NULL DEFAULT 0,
                signals_new INTEGER NOT NULL DEFAULT 0,
                opportunities_created INTEGER NOT NULL DEFAULT 0,
                duration_seconds REAL NOT NULL DEFAULT 0,
                summary TEXT NOT NULL DEFAULT '',
                errors_json TEXT NOT NULL DEFAULT '[]'
            );

            CREATE TABLE IF NOT EXISTS deep_dive_queue (
                key TEXT PRIMARY KEY,
                item_type TEXT NOT NULL,
                title TEXT NOT NULL,
                extra TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )

        # Safe additive migrations for existing SQLite databases
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(opportunities)").fetchall()}
        if "diligence_depth" not in cols:
            conn.execute("ALTER TABLE opportunities ADD COLUMN diligence_depth TEXT NOT NULL DEFAULT 'deep_vc'")
        if "edge_profile" not in cols:
            conn.execute("ALTER TABLE opportunities ADD COLUMN edge_profile TEXT NOT NULL DEFAULT 'B2B & Compliance'")

        # Ensure default settings exist
        now = utc_now()
        for key, value in DEFAULT_SETTINGS.items():
            row = conn.execute("SELECT key FROM settings WHERE key = ?", (key,)).fetchone()
            if not row:
                conn.execute(
                    "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?)",
                    (key, json.dumps(value), now),
                )


def get_all_settings() -> dict[str, Any]:
    with get_conn() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    result = dict(DEFAULT_SETTINGS)
    for row in rows:
        try:
            result[row["key"]] = json.loads(row["value"])
        except json.JSONDecodeError:
            result[row["key"]] = row["value"]
    return result


def update_settings(updates: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    with get_conn() as conn:
        for key, value in updates.items():
            if key not in DEFAULT_SETTINGS:
                continue
            conn.execute(
                """
                INSERT INTO settings (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                """,
                (key, json.dumps(value), now),
            )
    return get_all_settings()


def upsert_signals(signals: list[dict[str, Any]]) -> tuple[int, list[dict[str, Any]]]:
    """Insert unique signals by URL. Returns (new_count, inserted_signals)."""
    new_items: list[dict[str, Any]] = []
    now = utc_now()
    with get_conn() as conn:
        for s in signals:
            url = (s.get("url") or "").strip()
            if not url:
                continue
            existing = conn.execute("SELECT id FROM signals WHERE url = ?", (url,)).fetchone()
            if existing:
                continue
            sig_id = s.get("id") or f"sig_{uuid.uuid4().hex[:12]}"
            rec = {
                "id": sig_id,
                "source": s.get("source", "unknown"),
                "source_category": s.get("source_category", "community"),
                "title": (s.get("title") or "Untitled signal")[:300],
                "url": url,
                "snippet": (s.get("snippet") or "")[:1200],
                "author": (s.get("author") or "")[:120],
                "engagement_score": float(s.get("engagement_score", 0)),
                "pain_score": float(s.get("pain_score", 0)),
                "matched_query": (s.get("matched_query") or "")[:200],
                "published_at": s.get("published_at") or now,
                "fetched_at": now,
                "status": "new",
                "opportunity_id": None,
                "raw_json": json.dumps(s.get("raw", {})),
            }
            conn.execute(
                """
                INSERT INTO signals (
                    id, source, source_category, title, url, snippet, author,
                    engagement_score, pain_score, matched_query, published_at,
                    fetched_at, status, opportunity_id, raw_json
                ) VALUES (
                    :id, :source, :source_category, :title, :url, :snippet, :author,
                    :engagement_score, :pain_score, :matched_query, :published_at,
                    :fetched_at, :status, :opportunity_id, :raw_json
                )
                """,
                rec,
            )
            new_items.append(rec)
    return len(new_items), new_items


def list_signals(
    source: str | None = None,
    status: str | None = None,
    search: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if source and source != "all":
        clauses.append("source = ?")
        params.append(source)
    if status and status != "all":
        clauses.append("status = ?")
        params.append(status)
    if search:
        clauses.append("(title LIKE ? OR snippet LIKE ? OR matched_query LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like, like])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"SELECT * FROM signals {where} ORDER BY pain_score DESC, engagement_score DESC, fetched_at DESC LIMIT ?"
    params.append(limit)
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def get_signal(signal_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM signals WHERE id = ?", (signal_id,)).fetchone()
    return dict(row) if row else None


def mark_signal_status(signal_id: str, status: str, opportunity_id: str | None = None) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE signals SET status = ?, opportunity_id = COALESCE(?, opportunity_id) WHERE id = ?",
            (status, opportunity_id, signal_id),
        )


def save_opportunity(opp: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    opp_id = opp.get("id") or f"opp_{uuid.uuid4().hex[:12]}"
    slug = opp.get("slug") or f"{opp_id}"
    record = {
        "id": opp_id,
        "slug": slug,
        "title": opp["title"],
        "tagline": opp["tagline"],
        "category": opp["category"],
        "business_model": opp["business_model"],
        "scale_tier": opp["scale_tier"],
        "verdict": opp["verdict"],
        "pipeline_stage": opp.get("pipeline_stage", "inbox"),
        "ease_of_setup_score": float(opp["ease_of_setup_score"]),
        "quick_profit_score": float(opp["quick_profit_score"]),
        "velocity_rank_score": float(opp["velocity_rank_score"]),
        "vc_conviction_score": float(opp["vc_conviction_score"]),
        "automation_ratio_pct": int(opp["automation_ratio_pct"]),
        "setup_time_label": opp["setup_time_label"],
        "time_to_first_dollar_label": opp["time_to_first_dollar_label"],
        "startup_capital_usd": int(opp["startup_capital_usd"]),
        "est_monthly_profit_low": int(opp["est_monthly_profit_low"]),
        "est_monthly_profit_high": int(opp["est_monthly_profit_high"]),
        "gross_margin_pct": int(opp["gross_margin_pct"]),
        "payback_months": float(opp["payback_months"]),
        "ltv_cac_ratio": float(opp["ltv_cac_ratio"]),
        "human_hours_per_week": float(opp["human_hours_per_week"]),
        "memo_json": json.dumps(opp["memo"]),
        "checklist_json": json.dumps(opp.get("checklist", [])),
        "source_signals_json": json.dumps(opp.get("source_signals", [])),
        "vetting_engine": opp.get("vetting_engine", "local"),
        "user_notes": opp.get("user_notes", ""),
        "diligence_depth": opp.get("diligence_depth", "deep_vc"),
        "edge_profile": opp.get("edge_profile", "B2B & Compliance"),
        "created_at": opp.get("created_at") or now,
        "updated_at": now,
    }
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO opportunities (
                id, slug, title, tagline, category, business_model, scale_tier, verdict,
                pipeline_stage, ease_of_setup_score, quick_profit_score, velocity_rank_score,
                vc_conviction_score, automation_ratio_pct, setup_time_label,
                time_to_first_dollar_label, startup_capital_usd, est_monthly_profit_low,
                est_monthly_profit_high, gross_margin_pct, payback_months, ltv_cac_ratio,
                human_hours_per_week, memo_json, checklist_json, source_signals_json,
                vetting_engine, user_notes, diligence_depth, edge_profile, created_at, updated_at
            ) VALUES (
                :id, :slug, :title, :tagline, :category, :business_model, :scale_tier, :verdict,
                :pipeline_stage, :ease_of_setup_score, :quick_profit_score, :velocity_rank_score,
                :vc_conviction_score, :automation_ratio_pct, :setup_time_label,
                :time_to_first_dollar_label, :startup_capital_usd, :est_monthly_profit_low,
                :est_monthly_profit_high, :gross_margin_pct, :payback_months, :ltv_cac_ratio,
                :human_hours_per_week, :memo_json, :checklist_json, :source_signals_json,
                :vetting_engine, :user_notes, :diligence_depth, :edge_profile, :created_at, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                tagline = excluded.tagline,
                category = excluded.category,
                business_model = excluded.business_model,
                scale_tier = excluded.scale_tier,
                verdict = excluded.verdict,
                ease_of_setup_score = excluded.ease_of_setup_score,
                quick_profit_score = excluded.quick_profit_score,
                velocity_rank_score = excluded.velocity_rank_score,
                vc_conviction_score = excluded.vc_conviction_score,
                automation_ratio_pct = excluded.automation_ratio_pct,
                setup_time_label = excluded.setup_time_label,
                time_to_first_dollar_label = excluded.time_to_first_dollar_label,
                startup_capital_usd = excluded.startup_capital_usd,
                est_monthly_profit_low = excluded.est_monthly_profit_low,
                est_monthly_profit_high = excluded.est_monthly_profit_high,
                gross_margin_pct = excluded.gross_margin_pct,
                payback_months = excluded.payback_months,
                ltv_cac_ratio = excluded.ltv_cac_ratio,
                human_hours_per_week = excluded.human_hours_per_week,
                memo_json = excluded.memo_json,
                checklist_json = excluded.checklist_json,
                source_signals_json = excluded.source_signals_json,
                vetting_engine = excluded.vetting_engine,
                diligence_depth = excluded.diligence_depth,
                edge_profile = excluded.edge_profile,
                updated_at = excluded.updated_at
            """,
            record,
        )
    return get_opportunity(opp_id)  # type: ignore[return-value]


def _hydrate_opportunity(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["memo"] = json.loads(d.pop("memo_json", "{}"))
    d["checklist"] = json.loads(d.pop("checklist_json", "[]"))
    d["source_signals"] = json.loads(d.pop("source_signals_json", "[]"))
    return d


def list_opportunities(
    sort_by: str = "velocity",
    scale_tier: str | None = None,
    verdict: str | None = None,
    stage: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if scale_tier and scale_tier != "all":
        clauses.append("scale_tier = ?")
        params.append(scale_tier)
    if verdict and verdict != "all":
        clauses.append("verdict = ?")
        params.append(verdict)
    if stage and stage != "all":
        clauses.append("pipeline_stage = ?")
        params.append(stage)
    if search:
        clauses.append("(title LIKE ? OR tagline LIKE ? OR category LIKE ? OR business_model LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like, like, like])

    order_map = {
        "velocity": "velocity_rank_score DESC, quick_profit_score DESC, ease_of_setup_score DESC",
        "quick_profit": "quick_profit_score DESC, velocity_rank_score DESC",
        "ease_of_setup": "ease_of_setup_score DESC, startup_capital_usd ASC",
        "vc_score": "vc_conviction_score DESC, velocity_rank_score DESC",
        "lowest_capital": "startup_capital_usd ASC, velocity_rank_score DESC",
        "highest_upside": "est_monthly_profit_high DESC, vc_conviction_score DESC",
        "newest": "created_at DESC",
    }
    order_sql = order_map.get(sort_by, order_map["velocity"])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"SELECT * FROM opportunities {where} ORDER BY {order_sql}"

    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_hydrate_opportunity(r) for r in rows]


def get_opportunity(opp_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    return _hydrate_opportunity(row) if row else None


def update_opportunity_fields(
    opp_id: str,
    pipeline_stage: str | None = None,
    user_notes: str | None = None,
    checklist: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    updates: list[str] = ["updated_at = ?"]
    params: list[Any] = [utc_now()]
    if pipeline_stage is not None:
        updates.append("pipeline_stage = ?")
        params.append(pipeline_stage)
    if user_notes is not None:
        updates.append("user_notes = ?")
        params.append(user_notes)
    if checklist is not None:
        updates.append("checklist_json = ?")
        params.append(json.dumps(checklist))
    params.append(opp_id)
    with get_conn() as conn:
        conn.execute(f"UPDATE opportunities SET {', '.join(updates)} WHERE id = ?", params)
    return get_opportunity(opp_id)


def delete_opportunity(opp_id: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM opportunities WHERE id = ?", (opp_id,))
    return cur.rowcount > 0


def create_scrape_run(trigger_type: str, sources: list[str]) -> str:
    run_id = f"run_{uuid.uuid4().hex[:10]}"
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO scrape_runs (id, trigger_type, started_at, status, sources_json)
            VALUES (?, ?, ?, 'running', ?)
            """,
            (run_id, trigger_type, utc_now(), json.dumps(sources)),
        )
    return run_id


def finish_scrape_run(
    run_id: str,
    status: str,
    signals_fetched: int,
    signals_new: int,
    opportunities_created: int,
    duration_seconds: float,
    summary: str,
    errors: list[str],
) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE scrape_runs
            SET finished_at = ?, status = ?, signals_fetched = ?, signals_new = ?,
                opportunities_created = ?, duration_seconds = ?, summary = ?, errors_json = ?
            WHERE id = ?
            """,
            (
                utc_now(),
                status,
                signals_fetched,
                signals_new,
                opportunities_created,
                round(duration_seconds, 2),
                summary,
                json.dumps(errors),
                run_id,
            ),
        )


def list_scrape_runs(limit: int = 25) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM scrape_runs ORDER BY started_at DESC LIMIT ?", (limit,)
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["sources"] = json.loads(d.pop("sources_json", "[]"))
        d["errors"] = json.loads(d.pop("errors_json", "[]"))
        out.append(d)
    return out


def list_deep_dive_queue() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT key, item_type AS type, title, extra, created_at FROM deep_dive_queue ORDER BY created_at ASC"
        ).fetchall()
    return [dict(r) for r in rows]


def toggle_deep_dive_queue(key: str, item_type: str, title: str, extra: str = "") -> tuple[bool, list[dict[str, Any]]]:
    """Toggle an item in the shared server-side Deep-Dive Queue. Returns (is_now_queued, full_queue)."""
    with get_conn() as conn:
        existing = conn.execute("SELECT key FROM deep_dive_queue WHERE key = ?", (key,)).fetchone()
        if existing:
            conn.execute("DELETE FROM deep_dive_queue WHERE key = ?", (key,))
            queued = False
        else:
            conn.execute(
                "INSERT INTO deep_dive_queue (key, item_type, title, extra, created_at) VALUES (?, ?, ?, ?, ?)",
                (key, item_type, title[:300], (extra or "")[:400], utc_now()),
            )
            queued = True
    return queued, list_deep_dive_queue()


def remove_deep_dive_queue_key(key: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM deep_dive_queue WHERE key = ?", (key,))


def clear_deep_dive_queue() -> int:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM deep_dive_queue")
    return int(cur.rowcount)


def archive_active_opportunities(include_shortlisted: bool = False) -> int:
    """Move active opportunities into 'archived' without ever deleting records."""
    now = utc_now()
    with get_conn() as conn:
        if include_shortlisted:
            cur = conn.execute(
                "UPDATE opportunities SET pipeline_stage = 'archived', updated_at = ? "
                "WHERE pipeline_stage NOT IN ('archived', 'passed')",
                (now,),
            )
        else:
            cur = conn.execute(
                "UPDATE opportunities SET pipeline_stage = 'archived', updated_at = ? "
                "WHERE pipeline_stage = 'inbox'",
                (now,),
            )
    return int(cur.rowcount)


def get_dashboard_stats() -> dict[str, Any]:
    with get_conn() as conn:
        total_opps = conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
        active_count = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE pipeline_stage NOT IN ('archived', 'passed')"
        ).fetchone()[0]
        archived_count = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE pipeline_stage = 'archived'"
        ).fetchone()[0]
        passed_count = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE pipeline_stage = 'passed'"
        ).fetchone()[0]
        unreviewed_count = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE pipeline_stage = 'inbox'"
        ).fetchone()[0]
        strong_invest = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE verdict IN ('STRONG INVEST', 'INVEST')"
        ).fetchone()[0]
        shortlisted = conn.execute(
            "SELECT COUNT(*) FROM opportunities WHERE pipeline_stage IN ('shortlisted', 'diligence', 'building')"
        ).fetchone()[0]
        avg_velocity = conn.execute(
            "SELECT COALESCE(ROUND(AVG(velocity_rank_score), 1), 0) FROM opportunities"
        ).fetchone()[0]
        active_avg_velocity = conn.execute(
            "SELECT COALESCE(ROUND(AVG(velocity_rank_score), 1), 0) FROM opportunities "
            "WHERE pipeline_stage NOT IN ('archived', 'passed')"
        ).fetchone()[0]
        total_signals = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        new_signals = conn.execute("SELECT COUNT(*) FROM signals WHERE status = 'new'").fetchone()[0]
        queue_count = conn.execute("SELECT COUNT(*) FROM deep_dive_queue").fetchone()[0]
        last_run_row = conn.execute(
            "SELECT * FROM scrape_runs ORDER BY started_at DESC LIMIT 1"
        ).fetchone()
    last_run = None
    if last_run_row:
        last_run = dict(last_run_row)
        last_run["sources"] = json.loads(last_run.pop("sources_json", "[]"))
        last_run["errors"] = json.loads(last_run.pop("errors_json", "[]"))
    return {
        "total_opportunities": total_opps,
        "active_count": active_count,
        "archived_count": archived_count,
        "passed_count": passed_count,
        "unreviewed_count": unreviewed_count,
        "investable_count": strong_invest,
        "shortlisted_count": shortlisted,
        "avg_velocity_score": avg_velocity,
        "active_avg_velocity_score": active_avg_velocity or avg_velocity,
        "total_signals": total_signals,
        "new_signals": new_signals,
        "queue_count": queue_count,
        "last_run": last_run,
    }
