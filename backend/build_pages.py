"""Build a 100% standalone, mobile-first static HTML dashboard in docs/index.html for GitHub Pages."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from backend.config import ROOT_DIR
from backend.database import (
    get_dashboard_stats,
    init_db,
    list_opportunities,
    list_scrape_runs,
    list_signals,
)
from backend.vetting.plain_english import (
    build_plain_english_guide,
    classify_market_scope,
    get_built_repo_label,
)
from backend.vetting.seed_portfolio import seed_initial_portfolio_if_empty

DOCS_DIR = ROOT_DIR / "docs"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>SoloVC — High-Edge Solo+AI Opportunity Radar &amp; VC Committee</title>
  <meta name="description" content="Wide-net 1-person + AI opportunity radar (high-edge, arbitrage, vice ops, lead-gen, B2B) with 2-stage deep VC diligence, ranked by ease of setup and quick profitability." />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='5' fill='%23182C46'/%3E%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' fill='white' font-family='Georgia,serif' font-size='15' font-weight='600'%3ESV%3C/text%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-canvas: #F6F5F1;
      --bg-surface: #FFFFFF;
      --bg-subtle: #EFEDE7;
      --bg-hover: #FAF9F6;
      --ink-primary: #141413;
      --ink-secondary: #4A4741;
      --ink-muted: #767168;
      --border: #E5E1D8;
      --border-strong: #CCC6B8;
      --navy: #182C46;
      --navy-hover: #0F1E32;
      --strong-fg: #14532D;
      --strong-bg: #E7F4EC;
      --invest-fg: #115E59;
      --invest-bg: #E8F5F3;
      --watch-fg: #92400E;
      --watch-bg: #FEF4E4;
      --pass-fg: #991B1B;
      --pass-bg: #FDECEC;
      --edge-fg: #7C2D12;
      --edge-bg: #FFEDD5;
      --serif: 'Newsreader', Georgia, 'Times New Roman', serif;
      --sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0;
      background: var(--bg-canvas);
      color: var(--ink-primary);
      font-family: var(--sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }
    .mono { font-family: var(--mono); font-variant-numeric: tabular-nums; }
    .hidden { display: none !important; }

    /* Top Header */
    .topbar { position: sticky; top: 0; z-index: 30; background: var(--bg-surface); border-bottom: 1px solid var(--border); }
    .topbar-inner {
      max-width: 1360px; margin: 0 auto; padding: 10px 16px;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    }
    .brand { display: flex; align-items: center; gap: 10px; }
    .brand-mark {
      width: 30px; height: 30px; border-radius: 5px; background: var(--navy); color: #fff;
      font-family: var(--serif); font-weight: 600; font-size: 14px;
      display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    }
    .brand-title { margin: 0; font-family: var(--serif); font-size: 18px; font-weight: 600; line-height: 1.1; }
    .brand-sub { display: block; font-size: 11px; color: var(--ink-muted); }

    .nav { display: flex; gap: 4px; overflow-x: auto; -webkit-overflow-scrolling: touch; }
    .tab-btn {
      border: 1px solid transparent; background: transparent; color: var(--ink-secondary);
      font-family: var(--sans); font-size: 13px; font-weight: 500;
      padding: 6px 11px; border-radius: 6px; cursor: pointer; white-space: nowrap;
      display: inline-flex; align-items: center; gap: 6px;
    }
    .tab-btn:hover { background: var(--bg-subtle); color: var(--ink-primary); }
    .tab-btn.active { background: var(--navy); color: #fff; }
    .tab-count { font-family: var(--mono); font-size: 11px; padding: 1px 6px; border-radius: 10px; background: rgba(20,20,19,0.08); }
    .tab-btn.active .tab-count { background: rgba(255,255,255,0.18); color: #fff; }

    /* Deep-Dive Queue Bar */
    .queue-bar {
      position: sticky; top: 53px; z-index: 25;
      background: var(--navy); color: #fff;
      padding: 10px 16px;
      border-bottom: 1px solid rgba(255,255,255,0.12);
    }
    .queue-inner {
      max-width: 1360px; margin: 0 auto;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
      font-size: 12.5px;
    }

    /* Main Container */
    .container { max-width: 1360px; margin: 0 auto; padding: 16px 16px 72px; }
    .toast {
      margin-bottom: 12px; padding: 10px 14px; border-radius: 6px;
      background: var(--strong-bg); color: var(--strong-fg); border: 1px solid #B7DEC4;
      font-size: 12.5px; display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }

    /* KPI Strip */
    .kpi-grid {
      display: grid; grid-template-columns: repeat(4, 1fr);
      background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px;
      margin-bottom: 14px; overflow: hidden;
    }
    .kpi-cell { padding: 12px 14px; border-right: 1px solid var(--border); }
    .kpi-cell:last-child { border-right: none; }
    .kpi-lbl { font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-muted); }
    .kpi-val { font-size: 20px; font-weight: 600; line-height: 1.25; margin-top: 2px; }
    .kpi-meta { font-size: 11.5px; color: var(--ink-secondary); }

    /* Controls & Edge Chips */
    .chip-strip {
      display: flex; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch;
      padding-bottom: 4px; margin-bottom: 10px;
    }
    .edge-chip {
      border: 1px solid var(--border-strong); background: var(--bg-surface); color: var(--ink-secondary);
      font-size: 12px; font-weight: 500; padding: 5px 11px; border-radius: 999px; cursor: pointer; white-space: nowrap;
    }
    .edge-chip.active { background: var(--navy); border-color: var(--navy); color: #fff; }

    .toolbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 12px; }
    .toolbar-group { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
    .input, .select, .textarea {
      font-family: var(--sans); font-size: 13px; color: var(--ink-primary);
      background: var(--bg-surface); border: 1px solid var(--border-strong); border-radius: 6px;
      padding: 7px 10px; outline: none;
    }
    .input:focus, .select:focus, .textarea:focus { border-color: var(--navy); }
    .search { width: 240px; }

    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 5px;
      padding: 6px 11px; border-radius: 6px; font-size: 12px; font-weight: 500;
      cursor: pointer; border: 1px solid transparent; text-decoration: none; white-space: nowrap;
    }
    .btn-primary { background: var(--navy); color: #fff; }
    .btn-primary:hover { background: var(--navy-hover); }
    .btn-secondary { background: var(--bg-surface); color: var(--ink-primary); border-color: var(--border-strong); }
    .btn-secondary:hover { background: var(--bg-subtle); }
    .btn-queued { background: var(--strong-bg); color: var(--strong-fg); border-color: #A7D7B9; }
    .btn-shortlist-active { background: #FEF3C7; color: #92400E; border-color: #F59E0B; }
    .btn-pass-active { background: var(--pass-bg); color: var(--pass-fg); border-color: #F3B7B7; }
    .btn-pass-idle { background: var(--bg-surface); color: var(--ink-muted); border-color: var(--border-strong); }
    .btn-pass-idle:hover { background: var(--pass-bg); color: var(--pass-fg); border-color: #F3B7B7; }
    .btn-light { background: #fff; color: var(--navy); }
    .btn-outline-light { background: transparent; color: #fff; border-color: rgba(255,255,255,0.35); }
    .action-row { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }

    .triage-strip {
      display: flex; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch;
      margin-bottom: 10px; padding-bottom: 2px;
    }
    .triage-btn {
      border: 1px solid var(--border-strong); background: var(--bg-surface); color: var(--ink-secondary);
      font-size: 12.5px; font-weight: 600; padding: 6px 12px; border-radius: 6px; cursor: pointer; white-space: nowrap;
      display: inline-flex; align-items: center; gap: 6px;
    }
    .triage-btn.active { background: var(--navy); border-color: var(--navy); color: #fff; }
    .triage-btn.t-short.active { background: #92400E; border-color: #92400E; color: #fff; }
    .triage-btn.t-pass.active { background: var(--pass-fg); border-color: var(--pass-fg); color: #fff; }
    .triage-btn.t-arch.active { background: var(--ink-secondary); border-color: var(--ink-secondary); color: #fff; }
    .triage-cnt { font-family: var(--mono); font-size: 11px; padding: 1px 6px; border-radius: 10px; background: rgba(20,20,19,0.08); }
    .triage-btn.active .triage-cnt { background: rgba(255,255,255,0.2); color: #fff; }

    /* Badges & Meters */
    .badge {
      display: inline-flex; align-items: center; padding: 2px 7px; border-radius: 4px;
      font-family: var(--mono); font-size: 10.5px; font-weight: 600; letter-spacing: 0.02em; white-space: nowrap;
    }
    .b-strong { background: var(--strong-bg); color: var(--strong-fg); }
    .b-invest { background: var(--invest-bg); color: var(--invest-fg); }
    .b-watch { background: var(--watch-bg); color: var(--watch-fg); }
    .b-pass { background: var(--pass-bg); color: var(--pass-fg); }
    .b-edge { background: var(--edge-bg); color: var(--edge-fg); }
    .b-neutral { background: var(--bg-subtle); color: var(--ink-secondary); }
    .b-depth-deep { background: #E6EDF6; color: var(--navy); }
    .b-depth-s1 { background: #F5F2EA; color: #6B5B3E; border: 1px dashed #C7BFA9; }

    .meter-track { height: 5px; background: var(--bg-subtle); border-radius: 3px; overflow: hidden; margin-top: 4px; }
    .meter-fill { height: 100%; background: var(--navy); border-radius: 3px; }
    .meter-fill.high { background: var(--strong-fg); }

    /* Desktop Deal Table */
    .table-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; overflow-x: auto; }
    table.deal-table { width: 100%; border-collapse: collapse; min-width: 1040px; text-align: left; }
    .deal-table th {
      font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;
      color: var(--ink-muted); padding: 10px 12px; background: var(--bg-hover); border-bottom: 1px solid var(--border);
    }
    .deal-table td { padding: 12px; border-bottom: 1px solid var(--border); vertical-align: middle; }
    .deal-table tbody tr { cursor: pointer; }
    .deal-table tbody tr:hover { background: var(--bg-hover); }
    .deal-table tbody tr:last-child td { border-bottom: none; }
    .deal-title { font-family: var(--serif); font-size: 15.5px; font-weight: 600; line-height: 1.25; margin-bottom: 4px; }
    .deal-sub { font-size: 11.5px; color: var(--ink-muted); display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }

    /* Mobile Deal Cards */
    .mobile-cards { display: none; flex-direction: column; gap: 10px; }
    .m-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 13px 14px; }
    .m-card-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 6px; }
    .m-card-metrics {
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
      margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--border);
    }
    .m-card-foot {
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      margin-top: 10px; padding-top: 9px; border-top: 1px solid var(--border);
    }
    .m-metric-lbl { display: block; font-size: 10px; text-transform: uppercase; color: var(--ink-muted); }
    .m-metric-val { font-family: var(--mono); font-size: 12px; font-weight: 600; }

    /* Full VC Memo Master-Detail View */
    .memo-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 18px 20px; margin-bottom: 14px; }
    .memo-topbar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;
      padding-bottom: 12px; margin-bottom: 12px; border-bottom: 1px solid var(--border);
    }
    .memo-title { margin: 8px 0 4px; font-family: var(--serif); font-size: 24px; font-weight: 600; line-height: 1.2; }
    .memo-tagline { margin: 0; font-size: 14px; color: var(--ink-secondary); }
    .memo-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 18px; }
    .memo-kpi { background: var(--bg-hover); border: 1px solid var(--border); border-radius: 6px; padding: 9px 11px; }
    .memo-sec { padding-top: 16px; margin-top: 16px; border-top: 1px solid var(--border); }
    .memo-sec:first-of-type { border-top: none; margin-top: 0; padding-top: 0; }
    .memo-h3 { margin: 0 0 8px; font-family: var(--serif); font-size: 18px; font-weight: 600; }
    .memo-p { margin: 0 0 10px; color: var(--ink-secondary); line-height: 1.6; }
    .kv { display: grid; grid-template-columns: 155px 1fr; gap: 6px 12px; font-size: 13px; }
    .kv-k { font-weight: 600; color: var(--ink-primary); }
    .kv-v { color: var(--ink-secondary); }
    .callout { padding: 11px 13px; border-radius: 6px; background: var(--bg-subtle); margin: 10px 0; font-size: 13px; }
    .callout.warn { background: var(--watch-bg); color: #5C2808; }
    .callout.danger { background: var(--pass-bg); color: #6B1414; }
    .sub-table-wrap { overflow-x: auto; margin-top: 8px; }
    .sub-table { width: 100%; border-collapse: collapse; font-size: 12.5px; min-width: 520px; }
    .sub-table th { text-align: left; font-size: 10.5px; text-transform: uppercase; color: var(--ink-muted); padding: 6px 8px; border-bottom: 1px solid var(--border-strong); }
    .sub-table td { padding: 8px; border-bottom: 1px solid var(--border); color: var(--ink-secondary); vertical-align: top; }
    .sub-table td:first-child { font-weight: 600; color: var(--ink-primary); }
    .score-row { display: grid; grid-template-columns: 220px 90px 40px 1fr; gap: 8px 12px; align-items: center; padding: 5px 0; font-size: 12.5px; }
    .chk-row { display: flex; align-items: flex-start; gap: 9px; padding: 8px 0; border-bottom: 1px solid var(--border); font-size: 13px; cursor: pointer; }
    .chk-row:last-child { border-bottom: none; }
    .chk-row.done span { text-decoration: line-through; color: var(--ink-muted); }

    /* Plain-English Playbook Card */
    .deal-plain { font-size: 12px; color: var(--ink-secondary); margin: 4px 0 6px; line-height: 1.4; max-width: 560px; }
    .pe-wrap {
      background: #FBFDFB; border: 1.5px solid #B7DEC4; border-radius: 10px;
      padding: 18px 20px; margin-bottom: 18px;
    }
    .pe-kicker {
      display: inline-block; font-family: var(--mono); font-size: 10.5px; font-weight: 600;
      text-transform: uppercase; letter-spacing: 0.06em; color: var(--strong-fg);
      background: var(--strong-bg); padding: 3px 8px; border-radius: 4px; margin-bottom: 8px;
    }
    .pe-title { margin: 0 0 8px; font-family: var(--serif); font-size: 20px; font-weight: 600; color: var(--ink-primary); }
    .pe-lead { margin: 0 0 14px; font-size: 14px; color: var(--ink-primary); line-height: 1.6; }
    .pe-subh { margin: 14px 0 8px; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--navy); }
    .pe-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
    .pe-grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
    .pe-mini {
      background: #FFFFFF; border: 1px solid var(--border); border-radius: 7px; padding: 11px 13px;
      font-size: 13px; color: var(--ink-secondary); line-height: 1.5;
    }
    .pe-mini strong { display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--navy); margin-bottom: 4px; }
    .pe-steps { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
    .pe-step {
      background: #FFFFFF; border: 1px solid var(--border); border-left: 3px solid var(--navy);
      border-radius: 6px; padding: 9px 12px; font-size: 13px; color: var(--ink-primary); line-height: 1.5;
    }
    .pe-catch {
      margin-top: 12px; padding: 10px 13px; border-radius: 6px;
      background: var(--watch-bg); border: 1px solid #F2D3A0; color: #5C2808; font-size: 13px; line-height: 1.5;
    }
    .vc-divider {
      display: flex; align-items: center; gap: 10px; margin: 20px 0 14px;
      font-family: var(--mono); font-size: 11px; font-weight: 600; text-transform: uppercase;
      letter-spacing: 0.06em; color: var(--ink-muted);
    }
    .vc-divider::before, .vc-divider::after { content: ""; flex: 1; height: 1px; background: var(--border-strong); }

    /* Signals & Runs */
    .list-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
    .sig-row { padding: 13px 15px; border-bottom: 1px solid var(--border); display: flex; gap: 12px; align-items: flex-start; }
    .sig-row:last-child { border-bottom: none; }
    .pain-box { width: 52px; flex-shrink: 0; text-align: center; background: var(--bg-subtle); border-radius: 6px; padding: 6px 4px; }
    .sig-link { color: var(--navy); font-weight: 600; text-decoration: none; display: block; margin: 3px 0; line-height: 1.35; }
    .sig-link:hover { text-decoration: underline; }
    .sig-snip { margin: 0; font-size: 12.5px; color: var(--ink-secondary); }
    .run-row { padding: 12px 15px; border-bottom: 1px solid var(--border); font-size: 12.5px; }
    .run-row:last-child { border-bottom: none; }

    @media (max-width: 840px) {
      .kpi-grid { grid-template-columns: repeat(2, 1fr); }
      .kpi-cell:nth-child(2) { border-right: none; }
      .kpi-cell:nth-child(1), .kpi-cell:nth-child(2) { border-bottom: 1px solid var(--border); }
      .table-card { display: none; }
      .mobile-cards { display: flex; }
      .search { width: 100%; }
      .toolbar-group { width: 100%; }
      .memo-kpis { grid-template-columns: repeat(2, 1fr); }
      .pe-grid-3, .pe-grid-2 { grid-template-columns: 1fr; }
      .pe-wrap { padding: 14px; }
      .kv { grid-template-columns: 1fr; gap: 2px; }
      .kv-k { margin-top: 6px; }
      .score-row { grid-template-columns: 1fr 70px 36px; }
      .score-note { grid-column: 1 / -1; font-size: 11.5px; color: var(--ink-muted); }
      .memo-title { font-size: 20px; }
      .memo-card { padding: 14px; }
      .sig-row { flex-direction: column; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <span class="brand-mark">SV</span>
        <div>
          <h1 class="brand-title">SoloVC</h1>
          <span class="brand-sub">Wide-Net High-Edge Radar &amp; 2-Stage VC Desk</span>
        </div>
      </div>
      <nav class="nav" aria-label="Primary Navigation">
        <button class="tab-btn active" data-tab="deals">Opportunities <span class="tab-count" id="cnt-deals">0</span></button>
        <button class="tab-btn" data-tab="signals">Live Signals <span class="tab-count" id="cnt-signals">0</span></button>
        <button class="tab-btn" data-tab="scout">Scout Log</button>
      </nav>
    </div>
  </header>

  <!-- Sticky Stage-2 Deep-Dive Queue Bar -->
  <div id="queue-bar" class="queue-bar hidden">
    <div class="queue-inner">
      <div>
        <strong id="queue-count">0</strong> queued for <strong>Stage-2 Deep VC Research</strong>
        <span style="opacity:0.8;"> — copy &amp; paste into Antigravity chat to run live competitor/payout/legal diligence</span>
      </div>
      <div style="display:flex; gap:6px; align-items:center;">
        <button id="btn-copy-queue" class="btn btn-light">Copy Deep-Dive Prompt</button>
        <button id="btn-clear-queue" class="btn btn-outline-light">Clear</button>
      </div>
    </div>
  </div>

  <main class="container">
    <div id="toast" class="toast hidden"></div>

    <!-- DEAL BOOK / WIDE-NET RADAR -->
    <section id="view-deals">
      <div class="kpi-grid">
        <div class="kpi-cell">
          <div class="kpi-lbl">Active New Opportunities</div>
          <div class="kpi-val mono" id="kpi-total">—</div>
          <div class="kpi-meta" id="kpi-depth">— deep VC · — archived</div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-lbl">Avg Quick-Profit Velocity</div>
          <div class="kpi-val mono" id="kpi-vel">—</div>
          <div class="kpi-meta">45% Ease + 55% Fast Profit</div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-lbl">Shortlisted / Passed</div>
          <div class="kpi-val mono" id="kpi-triage">0 / 0</div>
          <div class="kpi-meta" id="kpi-queued-meta">0 queued for Deep Dive</div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-lbl">Live Online Signals</div>
          <div class="kpi-val mono" id="kpi-sigs">—</div>
          <div class="kpi-meta" id="kpi-sync">10 radar modules monitored</div>
        </div>
      </div>

      <!-- Triage Filter Strip (Active / Shortlisted / Unreviewed / Not Interested / Archived) -->
      <div class="triage-strip" id="triage-strip">
        <button class="triage-btn active" data-triage="active">All Active <span class="triage-cnt" id="tc-active">0</span></button>
        <button class="triage-btn t-short" data-triage="shortlisted">★ Shortlisted <span class="triage-cnt" id="tc-short">0</span></button>
        <button class="triage-btn" data-triage="unreviewed">Unreviewed <span class="triage-cnt" id="tc-unrev">0</span></button>
        <button class="triage-btn t-pass" data-triage="passed">✕ Not Interested <span class="triage-cnt" id="tc-pass">0</span></button>
        <button class="triage-btn t-arch" data-triage="archived">📦 Archived <span class="triage-cnt" id="tc-arch">0</span></button>
        <button id="btn-copy-shortlist" class="btn btn-secondary" style="margin-left:auto;" title="Copy all shortlisted deals to clipboard to paste into chat">📋 Copy Shortlist</button>
      </div>

      <!-- Edge Profile Filter Chips -->
      <div class="chip-strip" id="edge-chips">
        <button class="edge-chip active" data-edge="all">All Profiles</button>
        <button class="edge-chip" data-edge="Scan-Find-Sell Compliance">Scan-Find-Sell Compliance</button>
        <button class="edge-chip" data-edge="Tech / AI-Infra / GEO">Global Digital / App Assets</button>
        <button class="edge-chip" data-edge="Capital-Backed / Micro-PE">Capital-Backed / Asset Ops</button>
        <button class="edge-chip" data-edge="AU Regulatory Catalyst">AU Regulatory Catalyst</button>
        <button class="edge-chip" data-edge="Fear & Low-Tech">Fear &amp; Urgency</button>
        <button class="edge-chip" data-edge="Low-Tech / Non-AI">Low-Tech / Non-AI</button>
        <button class="edge-chip" data-edge="High-Edge / Grey-Mkt">High-Edge / Grey-Mkt</button>
        <button class="edge-chip" data-edge="Vice / Adult / Gaming">Vice / Adult / Gaming</button>
        <button class="edge-chip" data-edge="Arbitrage & Sniping">Arbitrage &amp; Sniping</button>
        <button class="edge-chip" data-edge="Lead-Gen / Pay-Per-Call">Lead-Gen / Pay-Per-Call</button>
        <button class="edge-chip" data-edge="Shovel-Selling">Shovel-Selling</button>
        <button class="edge-chip" data-edge="B2B & Compliance">B2B &amp; Compliance</button>
      </div>

      <div class="toolbar">
        <div class="toolbar-group">
          <input id="deal-search" type="search" class="input search" placeholder="Search PCI, Peppol, GPC, CRA, EU, UK, US…" />
          <select id="geo-filter" class="select">
            <option value="all">All Markets (Global + AU)</option>
            <option value="Global (USD)">Global / Worldwide (USD)</option>
            <option value="US / Global Remote">US / Global Remote</option>
            <option value="Australia Local">Australia Local</option>
          </select>
          <select id="built-filter" class="select">
            <option value="all">All Ops (Incl. Built)</option>
            <option value="unbuilt">Unbuilt Only (Hide 17 Built Repos)</option>
            <option value="built">Already Built Repos Only</option>
          </select>
          <select id="depth-filter" class="select">
            <option value="all">Stage 1 + Stage 2 (All)</option>
            <option value="deep_vc">Stage 2: Full VC Memos Only</option>
            <option value="screened">Stage 1: Screened Radar Only</option>
          </select>
          <select id="cap-filter" class="select">
            <option value="all">All Capital Budgets</option>
            <option value="bootstrapped">Bootstrapped (&lt;$2k)</option>
            <option value="growth">Growth Float ($2k–$15k)</option>
            <option value="micrope">Acquisition / Micro-PE ($15k+)</option>
          </select>
          <select id="tier-filter" class="select">
            <option value="all">All Sizes</option>
            <option value="Micro Cash-Flow">Micro ($2k–$15k/mo)</option>
            <option value="Mid-Market Solo">Mid-Market ($15k–$100k/mo)</option>
            <option value="Venture-Scale Solo">Venture ($1M+ ARR)</option>
          </select>
        </div>
        <div class="toolbar-group">
          <select id="sort-select" class="select">
            <option value="velocity">Sort: Ease + Quick Profit</option>
            <option value="quick_profit">Sort: Fastest Profitability</option>
            <option value="ease_of_setup">Sort: Easiest Setup</option>
            <option value="vc_score">Sort: Highest VC Conviction</option>
            <option value="lowest_capital">Sort: Lowest Startup Cost</option>
            <option value="highest_upside">Sort: Highest Monthly Profit</option>
          </select>
        </div>
      </div>

      <div class="table-card">
        <table class="deal-table">
          <thead>
            <tr>
              <th style="width:32px;">#</th>
              <th>Opportunity, Edge Profile &amp; Depth</th>
              <th>Verdict</th>
              <th style="width:132px;">Velocity</th>
              <th>Setup / 1st $</th>
              <th>Est. Profit / Cap</th>
              <th>VC</th>
              <th style="width:276px;">Triage &amp; Deep Dive</th>
            </tr>
          </thead>
          <tbody id="deal-tbody"></tbody>
        </table>
      </div>
      <div id="mobile-cards" class="mobile-cards"></div>
    </section>

    <!-- FULL VC MEMORANDUM / STAGE-1 CARD VIEW -->
    <section id="view-memo" class="hidden">
      <div class="memo-card">
        <div class="memo-topbar">
          <button id="btn-back" class="btn btn-secondary">← Back to List</button>
          <div style="display:flex; flex-wrap:wrap; gap:6px; align-items:center;">
            <button id="btn-memo-shortlist" class="btn btn-secondary">★ Shortlist</button>
            <button id="btn-memo-pass" class="btn btn-pass-idle">✕ Not Interested</button>
            <button id="btn-memo-archive" class="btn btn-secondary">📦 Archive</button>
            <button id="btn-memo-queue" class="btn btn-secondary">+ Deep Dive</button>
            <select id="memo-stage" class="select">
              <option value="inbox">Unreviewed</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="diligence">Due Diligence</option>
              <option value="building">Building</option>
              <option value="passed">Not Interested</option>
              <option value="archived">Archived</option>
            </select>
            <button id="btn-export" class="btn btn-primary">Export .md</button>
          </div>
        </div>
        <div id="memo-badges" style="display:flex; flex-wrap:wrap; gap:6px;"></div>
        <h2 id="memo-title" class="memo-title"></h2>
        <p id="memo-tagline" class="memo-tagline"></p>
      </div>
      <div id="memo-body" class="memo-card"></div>
    </section>

    <!-- LIVE SIGNALS -->
    <section id="view-signals" class="hidden">
      <div class="toolbar">
        <div class="toolbar-group">
          <input id="sig-search" type="search" class="input search" placeholder="Filter AUSTRAC, OAIC, TGA, Shopify, Lloyds, Acquire…" />
          <select id="sig-source" class="select">
            <option value="all">All Sources</option>
            <option value="au_austrac">AU Reg: AUSTRAC AML/CTF</option>
            <option value="au_oaic">AU Reg: OAIC Privacy &amp; AI</option>
            <option value="au_tga">AU Reg: TGA Infringements</option>
            <option value="au_accc">AU Reg: ACCC Enforcement</option>
            <option value="au_legislation">AU Reg: Federal Register / ATO</option>
            <option value="au_austender">AU Gov: AusTender OCDS API</option>
            <option value="shopify_xero_gaps">Ecosystem: Shopify &amp; Xero Gaps</option>
            <option value="reddit_arctic_shift">Ecosystem: Arctic Shift Reddit</option>
            <option value="micro_pe_deals">Capital: Micro-PE / Acquire.com</option>
            <option value="ad_library_winners">Capital: Ad-Library &amp; Lead Arb</option>
            <option value="vc_rfs_consensus">Tech: VC RFS &amp; Deal Flow</option>
            <option value="ai_infra_finops">Tech: AI-Infra / GEO / FinOps</option>
            <option value="fear_insurance">Fear: Denied Insurance Claims</option>
            <option value="fear_scams">Fear: Elder &amp; Family Scams</option>
            <option value="fear_bans">Fear: Account Bans &amp; Suspensions</option>
            <option value="fear_smb_fines">Fear: SMB Lawsuits &amp; Fines</option>
            <option value="fear_property">Fear: HOA / Landlord / Property</option>
            <option value="fear_bills">Fear: Medical &amp; Surprise Bills</option>
            <option value="fear_bureaucracy">Fear: Visa / NDIS / Fines</option>
            <option value="fear_ripoff">Fear: Repair &amp; Quote Rip-Offs</option>
            <option value="bhw">BlackHatWorld</option>
            <option value="affiliate_arb">Affiliate / CPA / SEO</option>
            <option value="betting_arb">+EV Betting &amp; Polymarket</option>
            <option value="high_risk_ops">High-Risk Merchants / ISO</option>
            <option value="adult_creator">Adult &amp; Creator Ops</option>
            <option value="igaming_cpa">iGaming &amp; Prop-Firm CPA</option>
            <option value="deal_teardowns">Flippa / Acquire Teardowns</option>
            <option value="lead_arb">Pay-Per-Call &amp; Lead Arb</option>
            <option value="asset_arb">Surplus / Liquidation Arb</option>
            <option value="reputation_ops">Reputation &amp; Removal</option>
            <option value="outbound_infra">Outbound Infra</option>
            <option value="hackernews">Hacker News</option>
            <option value="reddit">Reddit</option>
            <option value="producthunt">Product Hunt</option>
            <option value="review_gaps">Review &amp; App Gaps</option>
            <option value="news_trends">Macro News</option>
            <option value="github">GitHub Repos</option>
          </select>
        </div>
      </div>
      <div id="signals-list" class="list-card"></div>
    </section>

    <!-- SCOUT LOG -->
    <section id="view-scout" class="hidden">
      <div class="memo-card">
        <h2 class="memo-h3">2-Stage Wide-Net Sourcing &amp; On-Demand Deep VC Workflow (Tier 1–4 Upgraded)</h2>
        <p class="memo-p"><strong>Stage 1 (10-Module Radar):</strong> Monitors official Australian statutory &amp; procurement feeds (AUSTRAC, OAIC, TGA RSS, ACCC, Federal Register API, AusTender OCDS), Ecosystem &amp; App-Store gaps (Arctic Shift Reddit, Shopify/Xero delistings &amp; price hikes), Capital-Backed deals (Acquire.com Micro-PE multiples, Meta/TikTok Ad-Library 90-day winners, AU liquidation auctions), plus HN, Reddit, Product Hunt, GitHub, and High-Edge forums.</p>
        <p class="memo-p"><strong>Stage 2 (Deep VC Research on Your Picks):</strong> Tap <strong>+ Deep Dive</strong> on any opportunity (or raw live signal) that catches your eye, tap <strong>Copy Deep-Dive Prompt</strong> in the top navy bar, and paste it into Antigravity chat to trigger full live-web competitor verification, exact payout/processor rails, legal bounds, and a 14-dimension VC Investment Committee memo pushed straight back here.</p>
      </div>
      <div class="list-card" id="runs-list"></div>
    </section>
  </main>

  <script id="solovc-data" type="application/json">__SOLOVC_JSON__</script>
  <script>
    const DATA = JSON.parse(document.getElementById('solovc-data').textContent || '{}');
    const KEY = 'solovc_pages_state_v3';
    const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; } })();
    const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch {} };

    const getQueue = () => saved._queue || [];
    const isQueued = (key) => getQueue().some((x) => x.key === key);
    function toggleQueue(item) {
      let q = getQueue();
      if (q.some((x) => x.key === item.key)) {
        q = q.filter((x) => x.key !== item.key);
      } else {
        q = [...q, item];
      }
      saved._queue = q;
      persist();
      updateQueueBar();
      updateKPIs();
      renderDeals();
      renderSignals();
      if (activeOpp && activeOpp.id === item.key) syncMemoQueueBtn();
    }

    const getStage = (o) => (saved[o.id] && saved[o.id].stage) || o.pipeline_stage || 'inbox';
    const setStage = (id, stage) => { saved[id] = { ...(saved[id] || {}), stage }; persist(); };
    const getNotes = (o) => (saved[o.id] && saved[o.id].notes !== undefined) ? saved[o.id].notes : (o.user_notes || '');
    const setNotes = (id, notes) => { saved[id] = { ...(saved[id] || {}), notes }; persist(); };
    const getChecks = (o) => (saved[o.id] && saved[o.id].checks) || o.checklist || [];
    const setChecks = (id, checks) => { saved[id] = { ...(saved[id] || {}), checks }; persist(); };

    const esc = (s) => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    const fmtM = (n) => { const v = Number(n || 0); return v >= 1000 ? '$' + (v % 1000 === 0 ? `${v/1000}k` : `${(v/1000).toFixed(1)}k`) : '$' + v.toLocaleString(); };
    const bCls = (v) => {
      const u = (v || '').toUpperCase();
      if (u === 'STRONG INVEST') return 'b-strong';
      if (u === 'INVEST') return 'b-invest';
      if (u === 'WATCH') return 'b-watch';
      return 'b-pass';
    };

    function toast(msg, undoFn = null) {
      const t = document.getElementById('toast');
      t.innerHTML = `<span>${esc(msg)}</span><div style="display:flex;gap:6px;align-items:center;">${undoFn ? '<button id="btn-toast-undo" class="btn btn-primary" style="padding:3px 9px;font-size:11px;">Undo</button>' : ''}<button class="btn btn-secondary" style="padding:3px 8px;font-size:11px;" onclick="this.parentElement.parentElement.classList.add('hidden')">OK</button></div>`;
      t.classList.remove('hidden');
      if (undoFn) {
        document.getElementById('btn-toast-undo').addEventListener('click', () => {
          t.classList.add('hidden');
          undoFn();
        });
      }
      clearTimeout(t._tm);
      t._tm = setTimeout(() => t.classList.add('hidden'), 5000);
    }

    const F = { triage: 'active', search: '', edge: 'all', geo: 'all', built: 'all', depth: 'all', cap: 'all', tier: 'all', sort: 'velocity' };
    const SF = { search: '', source: 'all' };
    let activeOpp = null;

    function toggleShortlist(id) {
      const opp = (DATA.opportunities || []).find((x) => x.id === id);
      if (!opp) return;
      const prev = getStage(opp);
      const next = prev === 'shortlisted' ? 'inbox' : 'shortlisted';
      setStage(id, next);
      updateKPIs();
      renderDeals();
      if (activeOpp && activeOpp.id === id) syncMemoActionBtns();
      toast(next === 'shortlisted' ? `★ Shortlisted "${opp.title}" to review later.` : `Removed "${opp.title}" from Shortlist.`);
    }

    function togglePass(id) {
      const opp = (DATA.opportunities || []).find((x) => x.id === id);
      if (!opp) return;
      const prev = getStage(opp);
      const next = prev === 'passed' ? 'inbox' : 'passed';
      setStage(id, next);
      updateKPIs();
      renderDeals();
      if (activeOpp && activeOpp.id === id) syncMemoActionBtns();
      if (next === 'passed') {
        toast(`Marked "${opp.title}" as Not Interested (hidden from Active feed).`, () => {
          setStage(id, prev);
          updateKPIs();
          renderDeals();
          if (activeOpp && activeOpp.id === id) syncMemoActionBtns();
        });
      } else {
        toast(`Restored "${opp.title}" to Active feed.`);
      }
    }

    function toggleArchive(id) {
      const opp = (DATA.opportunities || []).find((x) => x.id === id);
      if (!opp) return;
      const prev = getStage(opp);
      const next = prev === 'archived' ? 'inbox' : 'archived';
      setStage(id, next);
      updateKPIs();
      renderDeals();
      if (activeOpp && activeOpp.id === id) syncMemoActionBtns();
      if (next === 'archived') {
        toast(`Archived "${opp.title}" (kept safely under 📦 Archived).`, () => {
          setStage(id, prev);
          updateKPIs();
          renderDeals();
          if (activeOpp && activeOpp.id === id) syncMemoActionBtns();
        });
      } else {
        toast(`Restored "${opp.title}" from Archive to Active feed.`);
      }
    }

    function updateQueueBar() {
      const q = getQueue();
      document.getElementById('queue-count').textContent = q.length;
      document.getElementById('queue-bar').classList.toggle('hidden', q.length === 0);
    }

    function showView(v) {
      ['deals', 'memo', 'signals', 'scout'].forEach((id) => {
        document.getElementById(`view-${id}`).classList.toggle('hidden', id !== v);
      });
      const tab = v === 'memo' ? 'deals' : v;
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b.dataset.tab === tab));
    }

    function updateKPIs() {
      const opps = DATA.opportunities || [];
      const archN = opps.filter((o) => getStage(o) === 'archived').length;
      const passN = opps.filter((o) => getStage(o) === 'passed').length;
      const activeOpps = opps.filter((o) => {
        const s = getStage(o);
        return s !== 'passed' && s !== 'archived';
      });
      const activeN = activeOpps.length;
      const activeDeepN = activeOpps.filter((o) => (o.diligence_depth || 'deep_vc') === 'deep_vc').length;
      const shortN = opps.filter((o) => ['shortlisted', 'diligence', 'building'].includes(getStage(o))).length;
      const unrevN = opps.filter((o) => getStage(o) === 'inbox').length;
      const velPool = activeOpps.length ? activeOpps : opps;
      const avgV = velPool.length ? (velPool.reduce((a, b) => a + Number(b.velocity_rank_score || 0), 0) / velPool.length).toFixed(1) : '0';
      const totSigs = (DATA.stats && DATA.stats.total_signals) || (DATA.signals || []).length;

      document.getElementById('cnt-deals').textContent = activeN;
      document.getElementById('cnt-signals').textContent = totSigs;
      document.getElementById('kpi-total').textContent = activeN;
      document.getElementById('kpi-depth').textContent = `${activeDeepN} deep VC · ${archN} archived`;
      document.getElementById('kpi-vel').textContent = `${avgV}/100`;
      document.getElementById('kpi-triage').textContent = `${shortN} / ${passN}`;
      document.getElementById('kpi-queued-meta').textContent = `${getQueue().length} queued for Deep Dive`;
      document.getElementById('kpi-sigs').textContent = `${totSigs} signals`;
      document.getElementById('tc-active').textContent = activeN;
      document.getElementById('tc-short').textContent = shortN;
      document.getElementById('tc-unrev').textContent = unrevN;
      document.getElementById('tc-pass').textContent = passN;
      document.getElementById('tc-arch').textContent = archN;
      if (DATA.exported_at) {
        document.getElementById('kpi-sync').textContent = `Global Wave-3 · Updated ${new Date(DATA.exported_at).toLocaleDateString([], { month:'short', day:'numeric' })}`;
      }
    }

    function getFilteredDeals() {
      let list = [...(DATA.opportunities || [])];
      if (F.triage === 'active') list = list.filter((d) => { const s = getStage(d); return s !== 'passed' && s !== 'archived'; });
      else if (F.triage === 'shortlisted') list = list.filter((d) => ['shortlisted', 'diligence', 'building'].includes(getStage(d)));
      else if (F.triage === 'unreviewed') list = list.filter((d) => getStage(d) === 'inbox');
      else if (F.triage === 'passed') list = list.filter((d) => getStage(d) === 'passed');
      else if (F.triage === 'archived') list = list.filter((d) => getStage(d) === 'archived');

      if (F.edge !== 'all') list = list.filter((d) => (d.edge_profile || '') === F.edge);
      if (F.geo !== 'all') list = list.filter((d) => (d.market_scope || 'Global (USD)') === F.geo);
      if (F.built === 'unbuilt') list = list.filter((d) => !d.built_repo);
      else if (F.built === 'built') list = list.filter((d) => Boolean(d.built_repo));
      if (F.depth !== 'all') list = list.filter((d) => (d.diligence_depth || 'deep_vc') === F.depth);
      if (F.cap === 'bootstrapped') list = list.filter((d) => Number(d.startup_capital_usd || 0) < 2000);
      else if (F.cap === 'growth') list = list.filter((d) => { const c = Number(d.startup_capital_usd || 0); return c >= 2000 && c < 15000; });
      else if (F.cap === 'micrope') list = list.filter((d) => Number(d.startup_capital_usd || 0) >= 15000);
      if (F.tier !== 'all') list = list.filter((d) => (d.scale_tier || '').includes(F.tier));
      if (F.search.trim()) {
        const q = F.search.trim().toLowerCase();
        list = list.filter((d) => `${d.title} ${d.tagline} ${d.category} ${d.business_model} ${d.edge_profile} ${d.market_scope || ''} ${d.built_repo || ''}`.toLowerCase().includes(q));
      }
      const S = {
        velocity: (a, b) => b.velocity_rank_score - a.velocity_rank_score || b.quick_profit_score - a.quick_profit_score,
        quick_profit: (a, b) => b.quick_profit_score - a.quick_profit_score,
        ease_of_setup: (a, b) => b.ease_of_setup_score - a.ease_of_setup_score,
        vc_score: (a, b) => b.vc_conviction_score - a.vc_conviction_score,
        lowest_capital: (a, b) => a.startup_capital_usd - b.startup_capital_usd,
        highest_upside: (a, b) => b.est_monthly_profit_high - a.est_monthly_profit_high,
      };
      list.sort(S[F.sort] || S.velocity);
      return list;
    }

    function depthBadge(d) {
      return (d.diligence_depth || 'deep_vc') === 'deep_vc'
        ? `<span class="badge b-depth-deep">Stage 2: Full VC</span>`
        : `<span class="badge b-depth-s1">Stage 1: Screened</span>`;
    }

    function geoBadge(d) {
      const m = d.market_scope || 'Global (USD)';
      const cls = m === 'Global (USD)' ? 'b-invest' : 'b-neutral';
      return `<span class="badge ${cls}">${esc(m)}</span>`;
    }

    function builtBadge(d) {
      return d.built_repo ? `<span class="badge b-strong">Built: ${esc(d.built_repo)}</span>` : '';
    }

    function antiDiyBadge(d) {
      const score = d.memo && d.memo.anti_diy_score;
      if (score === undefined || score === null) return '';
      const n = Number(score);
      const cls = n >= 9.0 ? 'b-strong' : n >= 8.2 ? 'b-invest' : 'b-watch';
      return `<span class="badge ${cls}" title="Why prospects PAY us instead of fixing it themselves">Anti-DIY ${n.toFixed(1)}/10</span>`;
    }

    function renderDeals() {
      const deals = getFilteredDeals();
      const tbody = document.getElementById('deal-tbody');
      const mCards = document.getElementById('mobile-cards');

      if (!deals.length) {
        const emptyMsg = F.triage === 'shortlisted'
          ? 'No shortlisted deals yet. Tap ★ Shortlist on any opportunity to save it here for later review.'
          : F.triage === 'passed'
          ? 'No deals marked as Not Interested yet.'
          : F.triage === 'archived'
          ? 'No archived opportunities.'
          : 'No opportunities match your filters.';
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:32px;color:var(--ink-muted);">${emptyMsg}</td></tr>`;
        mCards.innerHTML = `<div class="m-card" style="text-align:center;color:var(--ink-muted);">${emptyMsg}</div>`;
        return;
      }

      tbody.innerHTML = deals.map((d, i) => {
        const qd = isQueued(d.id);
        const stg = getStage(d);
        const isShort = ['shortlisted', 'diligence', 'building'].includes(stg);
        const isPass = stg === 'passed';
        const isArch = stg === 'archived';
        const plainOneLiner = (d.plain_english && d.plain_english.one_liner_money) || d.tagline || '';
        return `
          <tr data-opp="${esc(d.id)}">
            <td class="mono" style="color:var(--ink-muted);">${i + 1}</td>
            <td>
              <div class="deal-title">${esc(d.title)}</div>
              ${plainOneLiner ? `<div class="deal-plain">${esc(plainOneLiner)}</div>` : ''}
              <div class="deal-sub">
                ${geoBadge(d)}
                ${builtBadge(d)}
                ${antiDiyBadge(d)}
                ${depthBadge(d)}
                <span class="badge b-edge">${esc(d.edge_profile || 'General')}</span>
              </div>
            </td>
            <td><span class="badge ${bCls(d.verdict)}">${esc(d.verdict)}</span></td>
            <td>
              <div style="display:flex;justify-content:space-between;font-size:12px;" class="mono"><strong>${Number(d.velocity_rank_score).toFixed(1)}</strong><span style="color:var(--ink-muted);">E:${d.ease_of_setup_score} P:${d.quick_profit_score}</span></div>
              <div class="meter-track"><div class="meter-fill ${d.velocity_rank_score >= 82 ? 'high' : ''}" style="width:${Math.min(100, d.velocity_rank_score)}%"></div></div>
            </td>
            <td style="white-space:nowrap;"><div class="mono" style="font-weight:500;">${esc(d.setup_time_label)}</div><div style="font-size:11.5px;color:var(--ink-muted);">1st $: ${esc(d.time_to_first_dollar_label)}</div></td>
            <td style="white-space:nowrap;"><div class="mono" style="font-weight:500;">${fmtM(d.est_monthly_profit_low)}–${fmtM(d.est_monthly_profit_high)}/mo</div><div style="font-size:11.5px;color:var(--ink-muted);">Cap $${Number(d.startup_capital_usd).toLocaleString()} · ${d.automation_ratio_pct}% AI</div></td>
            <td class="mono" style="font-weight:600;">${Number(d.vc_conviction_score).toFixed(1)}</td>
            <td>
              <div class="action-row">
                ${isArch
                  ? `<button class="btn btn-primary" data-arch-opp="${esc(d.id)}" title="Restore back to All Active">↺ Unarchive</button>
                     <button class="btn btn-secondary" data-short-opp="${esc(d.id)}" title="Move directly to Shortlist">☆ Shortlist</button>`
                  : `<button class="btn ${isShort ? 'btn-shortlist-active' : 'btn-secondary'}" data-short-opp="${esc(d.id)}" title="Shortlist for later review">${isShort ? '★ Saved' : '☆ Shortlist'}</button>
                     <button class="btn ${isPass ? 'btn-pass-active' : 'btn-pass-idle'}" data-pass-opp="${esc(d.id)}" title="Mark Not Interested">${isPass ? '↺ Restore' : '✕ Pass'}</button>
                     <button class="btn btn-secondary" data-arch-opp="${esc(d.id)}" title="Archive this opportunity">📦</button>
                     <button class="btn ${qd ? 'btn-queued' : 'btn-secondary'}" data-q-opp="${esc(d.id)}" title="Queue for Stage-2 Deep VC Research">${qd ? '✓ Queued' : '+ Deep'}</button>`}
              </div>
            </td>
          </tr>
        `;
      }).join('');

      mCards.innerHTML = deals.map((d, i) => {
        const qd = isQueued(d.id);
        const stg = getStage(d);
        const isShort = ['shortlisted', 'diligence', 'building'].includes(stg);
        const isPass = stg === 'passed';
        const isArch = stg === 'archived';
        const plainOneLiner = (d.plain_english && d.plain_english.one_liner_money) || d.tagline || '';
        return `
          <div class="m-card" data-opp="${esc(d.id)}">
            <div class="m-card-top">
              <div class="deal-title" style="margin:0;"><span class="mono" style="color:var(--ink-muted);font-size:12px;margin-right:5px;">#${i + 1}</span>${esc(d.title)}</div>
              <span class="badge ${bCls(d.verdict)}">${esc(d.verdict)}</span>
            </div>
            ${plainOneLiner ? `<div class="deal-plain" style="margin-top:6px;">${esc(plainOneLiner)}</div>` : ''}
            <div class="deal-sub" style="margin-top:4px;">
              ${geoBadge(d)}
              ${builtBadge(d)}
              ${antiDiyBadge(d)}
              ${depthBadge(d)}
              <span class="badge b-edge">${esc(d.edge_profile || 'General')}</span>
            </div>
            <div class="m-card-metrics">
              <div><span class="m-metric-lbl">Velocity</span><span class="m-metric-val">${Number(d.velocity_rank_score).toFixed(1)}/100</span></div>
              <div><span class="m-metric-lbl">Setup / 1st $</span><span class="m-metric-val">${esc(d.setup_time_label)}</span></div>
              <div><span class="m-metric-lbl">Profit / Mo</span><span class="m-metric-val">${fmtM(d.est_monthly_profit_low)}–${fmtM(d.est_monthly_profit_high)}</span></div>
            </div>
            <div class="m-card-foot">
              <div class="action-row" style="width:100%; justify-content:space-between;">
                ${isArch
                  ? `<div class="action-row">
                       <button class="btn btn-primary" data-arch-opp="${esc(d.id)}">↺ Unarchive</button>
                       <button class="btn btn-secondary" data-short-opp="${esc(d.id)}">☆ Shortlist</button>
                     </div>`
                  : `<div class="action-row">
                       <button class="btn ${isShort ? 'btn-shortlist-active' : 'btn-secondary'}" data-short-opp="${esc(d.id)}">${isShort ? '★ Shortlisted' : '☆ Shortlist'}</button>
                       <button class="btn ${isPass ? 'btn-pass-active' : 'btn-pass-idle'}" data-pass-opp="${esc(d.id)}">${isPass ? '↺ Restore' : '✕ Pass'}</button>
                       <button class="btn btn-secondary" data-arch-opp="${esc(d.id)}" title="Archive">📦</button>
                     </div>
                     <button class="btn ${qd ? 'btn-queued' : 'btn-secondary'}" data-q-opp="${esc(d.id)}">${qd ? '✓ Queued' : '+ Deep'}</button>`}
              </div>
            </div>
          </div>
        `;
      }).join('');

      document.querySelectorAll('[data-short-opp]').forEach((btn) => {
        btn.addEventListener('click', (e) => { e.stopPropagation(); toggleShortlist(btn.dataset.shortOpp); });
      });
      document.querySelectorAll('[data-pass-opp]').forEach((btn) => {
        btn.addEventListener('click', (e) => { e.stopPropagation(); togglePass(btn.dataset.passOpp); });
      });
      document.querySelectorAll('[data-arch-opp]').forEach((btn) => {
        btn.addEventListener('click', (e) => { e.stopPropagation(); toggleArchive(btn.dataset.archOpp); });
      });
      document.querySelectorAll('[data-q-opp]').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          const opp = (DATA.opportunities || []).find((x) => x.id === btn.dataset.qOpp);
          if (opp) toggleQueue({ key: opp.id, type: 'opportunity', title: opp.title, extra: opp.edge_profile });
        });
      });

      document.querySelectorAll('[data-opp]').forEach((el) => {
        el.addEventListener('click', () => openMemo(el.dataset.opp));
      });
    }

    function syncMemoActionBtns() {
      if (!activeOpp) return;
      const stg = getStage(activeOpp);
      const isShort = ['shortlisted', 'diligence', 'building'].includes(stg);
      const isPass = stg === 'passed';
      const isArch = stg === 'archived';
      const qd = isQueued(activeOpp.id);

      document.getElementById('memo-stage').value = stg;

      const sb = document.getElementById('btn-memo-shortlist');
      sb.className = isShort ? 'btn btn-shortlist-active' : 'btn btn-secondary';
      sb.textContent = isShort ? '★ Shortlisted' : '☆ Shortlist';

      const pb = document.getElementById('btn-memo-pass');
      pb.className = isPass ? 'btn btn-pass-active' : 'btn btn-pass-idle';
      pb.textContent = isPass ? '↺ Restore to Active' : '✕ Not Interested';

      const ab = document.getElementById('btn-memo-archive');
      ab.className = isArch ? 'btn btn-primary' : 'btn btn-secondary';
      ab.textContent = isArch ? '↺ Unarchive' : '📦 Archive';

      const qb = document.getElementById('btn-memo-queue');
      qb.className = qd ? 'btn btn-queued' : 'btn btn-secondary';
      qb.textContent = qd ? '✓ Queued for Deep VC' : '+ Deep Dive';
    }

    function syncMemoQueueBtn() { syncMemoActionBtns(); }

    function openMemo(id) {
      const o = (DATA.opportunities || []).find((x) => x.id === id);
      if (!o) return;
      activeOpp = o;
      const m = o.memo || {}, pe = m.problem_evidence || {}, ms = m.market_sizing || {}, ue = m.unit_economics || {}, bp = m.solo_ai_blueprint || {}, comp = m.competition || {}, gtm = m.gtm || {}, rc = m.risk_critique || {};
      const checks = getChecks(o);

      document.getElementById('memo-badges').innerHTML = `
        ${depthBadge(o)}
        <span class="badge b-edge">${esc(o.edge_profile || 'General')}</span>
        <span class="badge ${bCls(o.verdict)}">${esc(o.verdict)}</span>
        <span class="badge b-neutral">Velocity ${Number(o.velocity_rank_score).toFixed(1)}/100</span>
        <span class="badge b-neutral">VC ${Number(o.vc_conviction_score).toFixed(1)}/100</span>
        <span class="badge b-neutral">${esc(o.scale_tier)}</span>
      `;
      document.getElementById('memo-title').textContent = o.title;
      document.getElementById('memo-tagline').textContent = o.tagline;
      syncMemoActionBtns();

      const stage1Banner = (o.diligence_depth === 'screened')
        ? `<div class="callout warn"><strong>Stage-1 Rapid Triage Card:</strong> This opportunity was captured in the wide-net sweep. Tap <strong>+ Queue Deep VC Dive</strong> above and paste the prompt into Antigravity chat to trigger full live-web competitor pricing, exact payout/processor verification, legal boundaries, and an institutional Stage-2 VC Investment Memo.</div>`
        : '';

      const rawSummary = String(m.executive_summary || '');
      const s2Marker = 'STAGE-2 LIVE VC VERIFICATION (DEC 2026):';
      let summaryHtml = '';
      if (rawSummary.includes(s2Marker)) {
        const [basePart, verifiedPart] = rawSummary.split(s2Marker);
        summaryHtml = `
          <p class="memo-p">${esc(basePart.trim())}</p>
          <div class="callout" style="border-left:3px solid var(--navy);background:#EEF3F9;">
            <strong>Stage-2 Live VC Verification (Dec 2026):</strong> ${esc(verifiedPart.trim())}
          </div>
        `;
      } else {
        summaryHtml = `<p class="memo-p" style="white-space:pre-line;">${esc(rawSummary)}</p>`;
      }

      const citations = (o.source_signals || []).filter((s) => s && s.url);
      const citationsHtml = citations.length ? `
        <div class="memo-sec">
          <h3 class="memo-h3">8. Verified 2026 Sources &amp; Live Citations</h3>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${citations.map((c) => `
              <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:baseline;font-size:13px;">
                <span class="badge ${c.source === 'stage2_live_research_2026' ? 'b-depth-deep' : 'b-neutral'}">${c.source === 'stage2_live_research_2026' ? 'Live 2026 Verified' : esc(c.source || 'Signal')}</span>
                <a class="sig-link" style="display:inline;margin:0;" href="${esc(c.url)}" target="_blank" rel="noopener noreferrer">${esc(c.title || c.url)} ↗</a>
              </div>
            `).join('')}
          </div>
        </div>
      ` : '';

      const sfs = m.scan_find_sell || null;
      const scanFindSellHtml = sfs ? `
        <div class="pe-wrap" id="scan-find-sell-box" style="background:#F4F8FD;border-color:#BDD4EE;">
          <span class="pe-kicker" style="background:#E6EDF6;color:var(--navy);">Scan → Find → Sell Compliance Wedge · Anti-DIY ${Number(m.anti_diy_score || 0).toFixed(1)}/10</span>
          <h3 class="pe-title">1. How We Scrape Leads · 2. Compliance Hook · 3. Why They Pay Instead of DIY</h3>
          <div class="pe-grid-3">
            <div class="pe-mini"><strong>1. Automated Lead Scan</strong>${esc(sfs.how_we_scan)}</div>
            <div class="pe-mini"><strong>2. Statutory Hook &amp; Fines</strong>${esc(sfs.compliance_hook)}</div>
            <div class="pe-mini"><strong>3. Why They Can't Just DIY</strong>${esc(sfs.why_they_pay_not_diy)}</div>
          </div>
        </div>
      ` : '';

      const pg = o.plain_english || {};
      const plainEnglishHtml = pg.what_it_is ? `
        ${scanFindSellHtml}
        <div class="pe-wrap" id="plain-english-playbook">
          <span class="pe-kicker">Plain-English Playbook · Zero Jargon</span>
          <h3 class="pe-title">How This Works, How You Build It &amp; How You Make Money</h3>
          <p class="pe-lead">${esc(pg.what_it_is)}</p>

          <div class="pe-subh">How the Money Actually Lands in Your Bank</div>
          <div class="pe-grid-3">
            <div class="pe-mini"><strong>1. Who Pays You</strong>${esc(pg.who_pays)}</div>
            <div class="pe-mini"><strong>2. Price &amp; How They Pay</strong>${esc(pg.how_they_pay)}</div>
            <div class="pe-mini"><strong>3. Realistic Profit Math</strong>${esc(pg.your_profit_math)}</div>
          </div>

          <div class="pe-subh">Step-by-Step: How to Set It Up &amp; Get Your First Dollar</div>
          <ol class="pe-steps">
            ${(pg.step_by_step_build || []).map((st) => `<li class="pe-step">${esc(st)}</li>`).join('')}
          </ol>

          <div class="pe-subh">Your Real Week Once It's Running</div>
          <div class="pe-grid-2">
            <div class="pe-mini"><strong>What YOU Actually Do (${o.human_hours_per_week} hrs/wk)</strong>${esc(pg.your_weekly_job)}</div>
            <div class="pe-mini"><strong>What AI Does in the Background (${o.automation_ratio_pct}%)</strong>${esc(pg.ai_backend_job)}</div>
          </div>

          ${pg.main_catch ? `<div class="pe-catch"><strong>Main Catch to Watch Out For:</strong> ${esc(pg.main_catch)}</div>` : ''}
        </div>
        <div class="vc-divider">Full VC Due Diligence &amp; Deep Numbers Below</div>
      ` : '';

      document.getElementById('memo-body').innerHTML = `
        ${stage1Banner}
        ${plainEnglishHtml}
        <div class="memo-kpis">
          <div class="memo-kpi"><div class="kpi-lbl">Ease of Setup</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.ease_of_setup_score}/10 (${esc(o.setup_time_label)})</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Quick Profit</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.quick_profit_score}/10 (${esc(o.time_to_first_dollar_label)})</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Startup Capital</div><div class="mono" style="font-weight:600;margin-top:2px;">$${Number(o.startup_capital_usd).toLocaleString()}</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Est. Monthly Profit</div><div class="mono" style="font-weight:600;margin-top:2px;">${fmtM(o.est_monthly_profit_low)}–${fmtM(o.est_monthly_profit_high)}</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Gross Margin</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.gross_margin_pct}%</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">LTV : CAC</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.ltv_cac_ratio}x</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Payback</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.payback_months} mo</div></div>
          <div class="memo-kpi"><div class="kpi-lbl">Solo + AI Split</div><div class="mono" style="font-weight:600;margin-top:2px;">${o.automation_ratio_pct}% AI · ${o.human_hours_per_week}h/wk</div></div>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">1. Investment Thesis &amp; Problem Evidence</h3>
          ${summaryHtml}
          <div class="kv">
            <div class="kv-k">Target Buyer (ICP)</div><div class="kv-v">${esc(pe.icp)}</div>
            <div class="kv-k">Acute Pain / Angle</div><div class="kv-v">${esc(pe.pain_point)}</div>
            <div class="kv-k">Willingness to Pay</div><div class="kv-v">${esc(pe.wtp_signal)}</div>
          </div>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">2. Bottom-Up Market Sizing &amp; Unit Economics</h3>
          <div class="kv">
            <div class="kv-k">TAM (Global)</div><div class="kv-v">${esc(ms.tam)}</div>
            <div class="kv-k">SAM (Reachable)</div><div class="kv-v">${esc(ms.sam)}</div>
            <div class="kv-k">SOM (12-Mo Solo)</div><div class="kv-v">${esc(ms.som)}</div>
            <div class="kv-k">Why Now</div><div class="kv-v">${esc(ms.why_now)}</div>
            <div class="kv-k">Pricing Model</div><div class="kv-v">${esc(ue.pricing_model)}</div>
            <div class="kv-k">CAC / LTV</div><div class="kv-v">${esc(ue.cac_estimate)} · ${esc(ue.ltv_estimate)}</div>
            <div class="kv-k">Monthly Burn</div><div class="kv-v">${esc(ue.monthly_burn)} (Break-even: ${esc(ue.breakeven_customers)})</div>
          </div>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">3. Solo + AI Operating Blueprint (1 Human + AI Helpers)</h3>
          <div class="callout"><strong>1 Human Operator (${o.human_hours_per_week} hrs/wk):</strong> ${esc(bp.human_role)}</div>
          <div class="sub-table-wrap">
            <table class="sub-table">
              <thead><tr><th>AI Helper Role</th><th>Stack / APIs</th><th>Automated Responsibility</th></tr></thead>
              <tbody>${(bp.ai_agents || []).map((a) => `<tr><td>${esc(a.role)}</td><td class="mono" style="font-size:11.5px;">${esc(a.stack)}</td><td>${esc(a.task)}</td></tr>`).join('')}</tbody>
            </table>
          </div>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">4. Competition, Wedge &amp; 7-Day Smoke Test</h3>
          <div class="kv">
            <div class="kv-k">Incumbents</div><div class="kv-v">${esc((comp.incumbents || []).join(' · '))}</div>
            <div class="kv-k">Solo+AI Wedge</div><div class="kv-v">${esc(comp.wedge)}</div>
            <div class="kv-k">Moat Trajectory</div><div class="kv-v">${esc(comp.moat)}</div>
            <div class="kv-k">GTM Channels</div><div class="kv-v">${esc((gtm.channels || []).join(' · '))}</div>
            <div class="kv-k">First 10 Customers</div><div class="kv-v">${esc(gtm.first_10_customers)}</div>
          </div>
          <div class="callout"><strong>7-Day Pre-Build Validation Test:</strong> ${esc(gtm.validation_test_7d)}</div>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">5. 14-Dimension Institutional VC Scorecard</h3>
          ${(m.scorecard || []).map((s) => `
            <div class="score-row">
              <div style="font-weight:500;">${esc(s.label)}</div>
              <div class="meter-track" style="margin:0;"><div class="meter-fill ${s.score >= 8.5 ? 'high' : ''}" style="width:${s.score * 10}%"></div></div>
              <div class="mono" style="font-weight:600;text-align:right;">${Number(s.score).toFixed(1)}</div>
              <div class="score-note" style="color:var(--ink-muted);">${esc(s.note)}</div>
            </div>
          `).join('')}
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">6. IC Critique: Bear Case, Payment/Platform Risk &amp; Kill Criteria</h3>
          <div class="callout danger"><strong>Bear Case:</strong> ${esc(rc.bear_case)}</div>
          <div class="callout warn"><strong>Payment, Platform &amp; Regulatory Reality:</strong> ${esc(rc.payment_platform_risk)}</div>
          <div class="sub-table-wrap">
            <table class="sub-table">
              <thead><tr><th>Risk</th><th>Untested Assumption</th><th>Fastest Validation Test</th></tr></thead>
              <tbody>${(rc.assumption_ledger || []).map((a) => `<tr><td><span class="badge ${a.risk_level === 'HIGH' ? 'b-pass' : 'b-watch'}">${esc(a.risk_level || 'HIGH')}</span></td><td style="color:var(--ink-primary);">${esc(a.assumption)}</td><td>${esc(a.how_to_test)}</td></tr>`).join('')}</tbody>
            </table>
          </div>
          <ul style="margin:12px 0 0;padding-left:18px;color:var(--ink-secondary);font-size:13px;">
            ${(rc.kill_criteria || []).map((k) => `<li style="margin-bottom:5px;"><strong style="color:var(--pass-fg);">Kill:</strong> ${esc(k)}</li>`).join('')}
          </ul>
        </div>

        <div class="memo-sec">
          <h3 class="memo-h3">7. Interactive 14-Day Launch Checklist &amp; Notes</h3>
          <div>
            ${checks.map((c, idx) => `<label class="chk-row ${c.done ? 'done' : ''}"><input type="checkbox" data-chk="${idx}" ${c.done ? 'checked' : ''} /><span>${esc(c.step)}</span></label>`).join('')}
          </div>
          <textarea id="memo-notes" class="textarea" rows="3" style="width:100%;margin-top:12px;" placeholder="Add due diligence notes, domain ideas, affiliate networks…">${esc(getNotes(o))}</textarea>
          <div style="margin-top:8px;"><button id="btn-save-notes" class="btn btn-secondary">Save Notes</button></div>
        </div>
        ${citationsHtml}
      `;

      document.querySelectorAll('[data-chk]').forEach((cb) => {
        cb.addEventListener('change', () => {
          const list = getChecks(o).map((item, idx) => idx === Number(cb.dataset.chk) ? { ...item, done: cb.checked } : item);
          setChecks(o.id, list);
          cb.closest('.chk-row').classList.toggle('done', cb.checked);
        });
      });
      document.getElementById('btn-save-notes').addEventListener('click', () => {
        setNotes(o.id, document.getElementById('memo-notes').value);
        toast('Notes saved on this device.');
      });

      showView('memo');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function renderSignals() {
      let sigs = [...(DATA.signals || [])];
      if (SF.source !== 'all') sigs = sigs.filter((s) => s.source === SF.source);
      if (SF.search.trim()) {
        const q = SF.search.trim().toLowerCase();
        sigs = sigs.filter((s) => `${s.title} ${s.snippet} ${s.matched_query} ${s.source}`.toLowerCase().includes(q));
      }
      const el = document.getElementById('signals-list');
      el.innerHTML = sigs.length ? sigs.map((s) => {
        const qd = isQueued(s.id);
        return `
          <div class="sig-row">
            <div class="pain-box"><div class="mono" style="font-size:15px;font-weight:600;">${Math.round(s.pain_score || 0)}</div><div style="font-size:9.5px;text-transform:uppercase;color:var(--ink-muted);">Pain</div></div>
            <div style="min-width:0;flex:1;">
              <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px;color:var(--ink-muted);">
                <span class="badge b-edge">${esc(s.source)}</span>
                <span>${esc(s.matched_query || s.source_category)}</span>
              </div>
              <a class="sig-link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a>
              <p class="sig-snip">${esc(s.snippet)}</p>
            </div>
            <button class="btn ${qd ? 'btn-queued' : 'btn-secondary'}" data-q-sig="${esc(s.id)}">${qd ? '✓ Queued' : '+ Deep Dive'}</button>
          </div>
        `;
      }).join('') : `<div style="padding:28px;text-align:center;color:var(--ink-muted);">No signals match this filter.</div>`;

      el.querySelectorAll('[data-q-sig]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const s = (DATA.signals || []).find((x) => x.id === btn.dataset.qSig);
          if (s) toggleQueue({ key: s.id, type: 'signal', title: s.title, extra: s.url });
        });
      });
    }

    function renderRuns() {
      const runs = DATA.runs || [];
      document.getElementById('runs-list').innerHTML = runs.length ? runs.map((r) => `
        <div class="run-row">
          <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px;" class="mono">
            <strong>${new Date(r.started_at).toLocaleString()}</strong>
            <span class="badge b-strong">${esc(r.trigger_type)} · ${esc(r.status)}</span>
          </div>
          <div style="color:var(--ink-secondary);">${esc(r.summary)}</div>
        </div>
      `).join('') : `<div style="padding:24px;text-align:center;color:var(--ink-muted);">No scout runs logged yet.</div>`;
    }

    document.querySelectorAll('.tab-btn').forEach((b) => b.addEventListener('click', () => showView(b.dataset.tab)));
    document.getElementById('btn-back').addEventListener('click', () => { activeOpp = null; showView('deals'); });
    document.getElementById('btn-memo-shortlist').addEventListener('click', () => {
      if (activeOpp) toggleShortlist(activeOpp.id);
    });
    document.getElementById('btn-memo-pass').addEventListener('click', () => {
      if (activeOpp) togglePass(activeOpp.id);
    });
    document.getElementById('btn-memo-archive').addEventListener('click', () => {
      if (activeOpp) toggleArchive(activeOpp.id);
    });
    document.getElementById('btn-memo-queue').addEventListener('click', () => {
      if (activeOpp) toggleQueue({ key: activeOpp.id, type: 'opportunity', title: activeOpp.title, extra: activeOpp.edge_profile });
    });

    document.getElementById('btn-copy-queue').addEventListener('click', async () => {
      const q = getQueue();
      if (!q.length) return;
      const lines = [
        'Run Stage-2 Deep VC Research (live web competitor pricing, exact affiliate/payment/processor rails, legal bounds, realistic unit economics, bear case, kill criteria, and 14-day launch playbook) and publish the upgraded memos to SoloVC for:',
        ...q.map((item, i) => `${i + 1}. [${item.type.toUpperCase()}] ${item.title}${item.extra ? ' (' + item.extra + ')' : ''}`),
      ];
      const text = lines.join('\\n');
      try {
        await navigator.clipboard.writeText(text);
        toast('Deep-Dive prompt copied! Paste it into Antigravity chat to run Stage-2 VC research.');
      } catch {
        window.prompt('Copy this Deep-Dive request into Antigravity chat:', text);
      }
    });

    document.getElementById('btn-clear-queue').addEventListener('click', () => {
      saved._queue = [];
      persist();
      updateQueueBar(); updateKPIs(); renderDeals(); renderSignals();
      if (activeOpp) syncMemoActionBtns();
    });

    document.getElementById('triage-strip').querySelectorAll('.triage-btn').forEach((b) => {
      b.addEventListener('click', () => {
        F.triage = b.dataset.triage;
        document.querySelectorAll('.triage-btn').forEach((x) => x.classList.toggle('active', x.dataset.triage === F.triage));
        renderDeals();
      });
    });

    document.getElementById('edge-chips').querySelectorAll('.edge-chip').forEach((c) => {
      c.addEventListener('click', () => {
        F.edge = c.dataset.edge;
        document.querySelectorAll('.edge-chip').forEach((x) => x.classList.toggle('active', x.dataset.edge === F.edge));
        renderDeals();
      });
    });

    document.getElementById('btn-copy-shortlist').addEventListener('click', async () => {
      const starred = (DATA.opportunities || []).filter((o) => ['shortlisted', 'diligence', 'building'].includes(getStage(o)));
      if (!starred.length) {
        toast('No shortlisted deals yet — tap ☆ Shortlist on deals you like first.');
        return;
      }
      const unbuilt = starred.filter((o) => !o.built_repo);
      const built = starred.filter((o) => Boolean(o.built_repo));
      const lines = [
        `My Shortlisted SoloVC Opportunities (${starred.length} total · ${unbuilt.length} unbuilt, ${built.length} already built):`,
        ...unbuilt.map((o, i) => `${i + 1}. ${o.title} [${o.market_scope || 'Global (USD)'} | Cap $${o.startup_capital_usd}]`),
        ...(built.length ? ['', 'Already Built Repos:', ...built.map((o) => `- ${o.title} (Built: ${o.built_repo})`)] : []),
      ];
      const text = lines.join('\\n');
      try {
        await navigator.clipboard.writeText(text);
        toast(`Copied ${starred.length} shortlisted deals! Paste straight into chat.`);
      } catch {
        window.prompt('Copy your shortlisted opportunities:', text);
      }
    });

    document.getElementById('deal-search').addEventListener('input', (e) => { F.search = e.target.value; renderDeals(); });
    document.getElementById('geo-filter').addEventListener('change', (e) => { F.geo = e.target.value; renderDeals(); });
    document.getElementById('built-filter').addEventListener('change', (e) => { F.built = e.target.value; renderDeals(); });
    document.getElementById('depth-filter').addEventListener('change', (e) => { F.depth = e.target.value; renderDeals(); });
    document.getElementById('cap-filter').addEventListener('change', (e) => { F.cap = e.target.value; renderDeals(); });
    document.getElementById('tier-filter').addEventListener('change', (e) => { F.tier = e.target.value; renderDeals(); });
    document.getElementById('sort-select').addEventListener('change', (e) => { F.sort = e.target.value; renderDeals(); });
    document.getElementById('sig-search').addEventListener('input', (e) => { SF.search = e.target.value; renderSignals(); });
    document.getElementById('sig-source').addEventListener('change', (e) => { SF.source = e.target.value; renderSignals(); });
    document.getElementById('memo-stage').addEventListener('change', (e) => {
      if (!activeOpp) return;
      setStage(activeOpp.id, e.target.value);
      updateKPIs();
      renderDeals();
      syncMemoActionBtns();
      toast(`Stage updated to "${e.target.value}".`);
    });
    document.getElementById('btn-export').addEventListener('click', () => {
      if (!activeOpp) return;
      const o = activeOpp, pg = o.plain_english || {}, m = o.memo || {}, rc = m.risk_critique || {}, comp = m.competition || {}, ue = m.unit_economics || {};
      const checks = getChecks(o);
      const citations = (o.source_signals || []).filter((s) => s && s.url);
      const md = [
        `# Plain-English Playbook & VC Memo: ${o.title}`,
        `**${o.tagline}**`,
        ``,
        `## Plain-English Playbook (How You Build It & Make Money)`,
        pg.what_it_is || '',
        ``,
        `- **Market:** ${o.market_scope || 'Global (USD)'}${o.built_repo ? ' | Already Built: ' + o.built_repo : ''}`,
        `- **Who Pays You:** ${pg.who_pays || ''}`,
        `- **Price & How They Pay:** ${pg.how_they_pay || ''}`,
        `- **Realistic Profit Math:** ${pg.your_profit_math || ''}`,
        `- **Your Weekly Job:** ${pg.your_weekly_job || ''}`,
        `- **What AI Does:** ${pg.ai_backend_job || ''}`,
        `- **Main Catch:** ${pg.main_catch || ''}`,
        ``,
        `### Step-by-Step Setup to First Dollar`,
        ...(pg.step_by_step_build || []).map((s) => `- ${s}`),
        ``,
        `---`,
        `- Profile: ${o.edge_profile} | Depth: ${o.diligence_depth} | Verdict: ${o.verdict}`,
        `- Velocity: ${o.velocity_rank_score}/100 | VC Score: ${o.vc_conviction_score}/100`,
        `- Scale: ${o.scale_tier} | Setup: ${o.setup_time_label} | 1st Dollar: ${o.time_to_first_dollar_label} | Capital: $${o.startup_capital_usd}`,
        ``,
        `## Executive Thesis`,
        m.executive_summary || '',
        ``,
        `## Pricing & Unit Economics`,
        ue.pricing_model || '',
        ``,
        `## Live Competitors & Solo+AI Wedge`,
        `- Incumbents: ${(comp.incumbents || []).join(' | ')}`,
        `- Wedge: ${comp.wedge || ''}`,
        ``,
        `## Bear Case`,
        rc.bear_case || '',
        ``,
        `## Payment, Platform & Regulatory Reality`,
        rc.payment_platform_risk || '',
        ``,
        `## Hard Kill Criteria`,
        ...(rc.kill_criteria || []).map((k) => `- ${k}`),
        ``,
        `## 14-Day Launch Checklist`,
        ...checks.map((c) => `- [${c.done ? 'x' : ' '}] ${c.step}`),
        ...(citations.length ? ['', '## Verified 2026 Sources & Citations', ...citations.map((c) => `- [${c.title || c.url}](${c.url})`)] : []),
      ].join('\\n');
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([md], { type: 'text/markdown' }));
      a.download = `${o.slug || o.id}-vc-memo.md`;
      a.click();
    });

    updateQueueBar();
    updateKPIs();
    renderDeals();
    renderSignals();
    renderRuns();
  </script>
</body>
</html>
"""


def build_pages(signals_limit: int = 220) -> dict:
    init_db()
    seed_initial_portfolio_if_empty()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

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

    opportunities = list_opportunities(sort_by="velocity")
    for opp in opportunities:
        opp["plain_english"] = build_plain_english_guide(opp)
        opp["market_scope"] = classify_market_scope(opp)
        opp["built_repo"] = get_built_repo_label(opp.get("title", ""))

    payload = {
        "stats": get_dashboard_stats(),
        "opportunities": opportunities,
        "signals": compact_signals,
        "runs": list_scrape_runs(limit=20),
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }

    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__SOLOVC_JSON__", safe_json)
    out = DOCS_DIR / "index.html"
    out.write_text(html, encoding="utf-8")
    return {
        "output": str(out),
        "opportunities": len(payload["opportunities"]),
        "signals": len(payload["signals"]),
        "bytes": len(html.encode("utf-8")),
    }


if __name__ == "__main__":
    print(json.dumps(build_pages(), indent=2))
