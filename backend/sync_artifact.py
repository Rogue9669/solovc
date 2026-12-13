"""Inject live SoloVC SQLite database snapshot into the standalone HTML artifact."""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from backend.database import (
    get_dashboard_stats,
    init_db,
    list_opportunities,
    list_scrape_runs,
    list_signals,
)
from backend.vetting.seed_portfolio import seed_initial_portfolio_if_empty

DEFAULT_ARTIFACT_HTML = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c6caccaf-f598-4a7d-b2a9-62e0751b0a92/solovc_dashboard.html"
)


def sync_artifact(target_html: Path = DEFAULT_ARTIFACT_HTML, signals_limit: int = 50) -> dict:
    init_db()
    seed_initial_portfolio_if_empty()

    raw_signals = list_signals(limit=signals_limit)
    compact_signals = [
        {
            "id": s["id"],
            "source": s["source"],
            "source_category": s["source_category"],
            "title": s["title"],
            "url": s["url"],
            "snippet": (s["snippet"] or "")[:360],
            "pain_score": s["pain_score"],
            "engagement_score": s["engagement_score"],
            "matched_query": s["matched_query"],
            "status": s["status"],
        }
        for s in raw_signals
    ]

    payload = {
        "stats": get_dashboard_stats(),
        "opportunities": list_opportunities(sort_by="velocity"),
        "signals": compact_signals,
        "runs": list_scrape_runs(limit=15),
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }

    html = target_html.read_text(encoding="utf-8")
    # Escape </script> inside JSON safely
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    pattern = r'(<script id="solovc-data" type="application/json">)(.*?)(</script>)'
    updated, count = re.subn(pattern, lambda m: f"{m.group(1)}{safe_json}{m.group(3)}", html, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError("Could not find <script id='solovc-data'> block in artifact HTML")

    target_html.write_text(updated, encoding="utf-8")
    return {
        "artifact": str(target_html),
        "opportunities": len(payload["opportunities"]),
        "signals": len(payload["signals"]),
        "bytes": len(updated.encode("utf-8")),
    }


if __name__ == "__main__":
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ARTIFACT_HTML
    print(json.dumps(sync_artifact(out_path), indent=2))
