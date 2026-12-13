/* SoloVC Frontend Application (Vanilla ES6) */

const state = {
  view: 'deals',
  deals: [],
  signals: [],
  runs: [],
  settings: null,
  activeOpp: null,
  filters: {
    sort_by: 'velocity',
    scale_tier: 'all',
    stage: 'all',
    search: '',
  },
  signalFilters: {
    source: 'all',
    status: 'new',
    search: '',
  },
};

const $ = (id) => document.getElementById(id);

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function fmtMoney(n) {
  const num = Number(n || 0);
  if (num >= 1000) {
    return '$' + (num % 1000 === 0 ? `${num / 1000}k` : `${(num / 1000).toFixed(1)}k`);
  }
  return '$' + num.toLocaleString();
}

function verdictBadgeClass(verdict) {
  const v = (verdict || '').toUpperCase();
  if (v === 'STRONG INVEST') return 'badge-strong';
  if (v === 'INVEST') return 'badge-invest';
  if (v === 'WATCH') return 'badge-watch';
  return 'badge-pass';
}

function showBanner(msg, type = 'info', autoHideMs = 6000) {
  const el = $('status-banner');
  el.className = `status-banner ${type}`;
  el.innerHTML = `<span>${esc(msg)}</span><button class="btn-ghost btn-sm" onclick="this.parentElement.classList.add('hidden')">Dismiss</button>`;
  el.classList.remove('hidden');
  if (autoHideMs > 0) {
    clearTimeout(el._timer);
    el._timer = setTimeout(() => el.classList.add('hidden'), autoHideMs);
  }
}

async function api(path, opts = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const err = await res.json();
      detail = err.detail || JSON.stringify(err);
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

/* ---- Navigation ---- */
function switchView(name) {
  state.view = name;
  document.querySelectorAll('.nav-tab').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.view === name);
  });
  document.querySelectorAll('.view').forEach((sec) => {
    sec.classList.toggle('active', sec.id === `view-${name}`);
  });
  if (name === 'signals') loadSignals();
  if (name === 'scout') loadScoutControl();
}

/* ---- Overview & KPIs ---- */
async function loadOverview() {
  try {
    const data = await api('/api/overview');
    const s = data.stats;
    $('count-deals').textContent = s.total_opportunities;
    $('count-signals').textContent = s.new_signals;
    $('kpi-total').textContent = s.total_opportunities;
    $('kpi-investable').textContent = `${s.investable_count} strong/invest verdicts`;
    $('kpi-velocity').textContent = `${s.avg_velocity_score}/100`;
    $('kpi-shortlisted').textContent = s.shortlisted_count;
    $('kpi-signals').textContent = `${s.total_signals} signals`;

    const sched = data.scheduler || {};
    if (sched.enabled && sched.next_run_time) {
      const nextDate = new Date(sched.next_run_time);
      $('kpi-next-run').textContent = `Auto-run every ${sched.interval_hours}h · Next: ${nextDate.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
    } else if (sched.enabled) {
      $('kpi-next-run').textContent = `Auto-run every ${sched.interval_hours}h`;
    } else {
      $('kpi-next-run').textContent = 'Scheduler paused (manual mode)';
    }
  } catch (e) {
    console.error(e);
  }
}

/* ---- Deal Book ---- */
async function loadDeals() {
  const params = new URLSearchParams({ sort_by: state.filters.sort_by });
  if (state.filters.scale_tier !== 'all') params.set('scale_tier', state.filters.scale_tier);
  if (state.filters.stage !== 'all') params.set('stage', state.filters.stage);
  if (state.filters.search.trim()) params.set('search', state.filters.search.trim());

  try {
    state.deals = await api(`/api/opportunities?${params.toString()}`);
    renderDealsTable();
  } catch (e) {
    showBanner(`Failed to load deals: ${e.message}`, 'error');
  }
}

function renderDealsTable() {
  const tbody = $('deal-tbody');
  if (!state.deals.length) {
    tbody.innerHTML = `<tr><td colspan="9" class="empty-cell">No opportunities match your filters. Try clearing filters or click <strong>Run Online Scout</strong>.</td></tr>`;
    return;
  }

  tbody.innerHTML = state.deals
    .map((d, idx) => {
      const shortTier = d.scale_tier.split('(')[0].trim();
      const fillClass = d.velocity_rank_score >= 82 ? 'high' : '';
      return `
        <tr data-id="${esc(d.id)}">
          <td class="col-rank mono">${idx + 1}</td>
          <td>
            <div class="deal-title-cell">${esc(d.title)}</div>
            <div class="deal-sub-cell">
              <span class="tier-dot">${esc(shortTier)}</span>
              <span>${esc(d.category)}</span>
              <span>·</span>
              <span>${esc(d.business_model)}</span>
            </div>
          </td>
          <td><span class="badge ${verdictBadgeClass(d.verdict)}">${esc(d.verdict)}</span></td>
          <td class="meter-cell">
            <div class="meter-top">
              <span class="meter-score mono">${d.velocity_rank_score.toFixed(1)}</span>
              <span class="meter-sub mono">E:${d.ease_of_setup_score} · P:${d.quick_profit_score}</span>
            </div>
            <div class="meter-track">
              <div class="meter-fill ${fillClass}" style="width:${Math.min(100, d.velocity_rank_score)}%"></div>
            </div>
          </td>
          <td>
            <div class="cell-primary mono">${esc(d.setup_time_label)}</div>
            <div class="cell-secondary">1st $: ${esc(d.time_to_first_dollar_label)}</div>
          </td>
          <td>
            <div class="cell-primary mono">${fmtMoney(d.est_monthly_profit_low)}–${fmtMoney(d.est_monthly_profit_high)}/mo</div>
            <div class="cell-secondary">Cap: $${Number(d.startup_capital_usd).toLocaleString()} · ${d.gross_margin_pct}% GM</div>
          </td>
          <td>
            <div class="cell-primary mono">${d.automation_ratio_pct}% AI</div>
            <div class="cell-secondary">${d.human_hours_per_week} hrs/wk human</div>
          </td>
          <td class="mono" style="font-weight:600; font-size:14px;">${d.vc_conviction_score.toFixed(1)}</td>
          <td><span class="stage-pill ${esc(d.pipeline_stage)}">${esc(d.pipeline_stage)}</span></td>
        </tr>
      `;
    })
    .join('');

  tbody.querySelectorAll('tr[data-id]').forEach((row) => {
    row.addEventListener('click', () => openMemo(row.dataset.id));
  });
}

/* ---- VC Investment Memorandum Drawer ---- */
async function openMemo(oppId) {
  try {
    const opp = await api(`/api/opportunities/${oppId}`);
    state.activeOpp = opp;
    renderMemoDrawer(opp);
    $('memo-backdrop').classList.remove('hidden');
    $('memo-drawer').classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  } catch (e) {
    showBanner(`Could not open memo: ${e.message}`, 'error');
  }
}

function closeMemo() {
  $('memo-backdrop').classList.add('hidden');
  $('memo-drawer').classList.add('hidden');
  document.body.style.overflow = '';
  state.activeOpp = null;
}

function renderMemoDrawer(opp) {
  const m = opp.memo || {};
  const pe = m.problem_evidence || {};
  const ms = m.market_sizing || {};
  const ue = m.unit_economics || {};
  const bp = m.solo_ai_blueprint || {};
  const comp = m.competition || {};
  const gtm = m.gtm || {};
  const rc = m.risk_critique || {};

  $('memo-badges').innerHTML = `
    <span class="badge ${verdictBadgeClass(opp.verdict)}">${esc(opp.verdict)}</span>
    <span class="badge badge-neutral">Velocity ${opp.velocity_rank_score.toFixed(1)}/100</span>
    <span class="badge badge-neutral">VC ${opp.vc_conviction_score.toFixed(1)}/100</span>
    <span class="badge badge-neutral">${esc(opp.scale_tier)}</span>
    <span class="badge badge-neutral">Engine: ${esc(opp.vetting_engine)}</span>
  `;
  $('memo-title').textContent = opp.title;
  $('memo-tagline').textContent = opp.tagline;
  $('memo-stage-select').value = opp.pipeline_stage || 'inbox';
  $('btn-memo-export').href = `/api/opportunities/${opp.id}/export.md`;

  const scorecardHtml = (m.scorecard || [])
    .map(
      (s) => `
      <div class="score-row">
        <span class="score-label">${esc(s.label)}</span>
        <div class="meter-track"><div class="meter-fill ${s.score >= 8.5 ? 'high' : ''}" style="width:${s.score * 10}%"></div></div>
        <span class="mono" style="font-weight:600; text-align:right;">${Number(s.score).toFixed(1)}</span>
        <span class="score-note">${esc(s.note)}</span>
      </div>
    `
    )
    .join('');

  const agentsHtml = (bp.ai_agents || [])
    .map(
      (a) => `
      <tr>
        <td>${esc(a.role)}</td>
        <td class="mono" style="font-size:12px;">${esc(a.stack)}</td>
        <td>${esc(a.task)}</td>
      </tr>
    `
    )
    .join('');

  const assumptionsHtml = (rc.assumption_ledger || [])
    .map(
      (a) => `
      <tr>
        <td><span class="badge ${a.risk_level === 'HIGH' ? 'badge-pass' : 'badge-watch'}">${esc(a.risk_level || 'HIGH')}</span></td>
        <td style="font-weight:500; color:var(--ink-primary);">${esc(a.assumption)}</td>
        <td>${esc(a.how_to_test)}</td>
      </tr>
    `
    )
    .join('');

  const checklistHtml = (opp.checklist || [])
    .map(
      (c, i) => `
      <label class="checklist-item ${c.done ? 'done' : ''}">
        <input type="checkbox" data-check-idx="${i}" ${c.done ? 'checked' : ''} />
        <span>${esc(c.step)}</span>
      </label>
    `
    )
    .join('');

  const sourcesHtml = (opp.source_signals || [])
    .map(
      (s) => `
      <li>
        <span class="badge badge-neutral" style="margin-right:6px;">${esc(s.source || 'web')}</span>
        <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--accent-navy);">${esc(s.title || s.url)}</a>
      </li>
    `
    )
    .join('');

  $('memo-body').innerHTML = `
    <div class="memo-metrics-grid">
      <div class="memo-metric"><span class="memo-metric-lbl">Ease of Setup</span><span class="memo-metric-val mono">${opp.ease_of_setup_score}/10 (${esc(opp.setup_time_label)})</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Quick Profitability</span><span class="memo-metric-val mono">${opp.quick_profit_score}/10 (${esc(opp.time_to_first_dollar_label)})</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Startup Capital</span><span class="memo-metric-val mono">$${Number(opp.startup_capital_usd).toLocaleString()}</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Est. Monthly Profit</span><span class="memo-metric-val mono">${fmtMoney(opp.est_monthly_profit_low)}–${fmtMoney(opp.est_monthly_profit_high)}</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Gross Margin</span><span class="memo-metric-val mono">${opp.gross_margin_pct}%</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">LTV : CAC</span><span class="memo-metric-val mono">${opp.ltv_cac_ratio}x</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Payback Period</span><span class="memo-metric-val mono">${opp.payback_months} mo</span></div>
      <div class="memo-metric"><span class="memo-metric-lbl">Solo Operator Load</span><span class="memo-metric-val mono">${opp.human_hours_per_week} hrs/wk (${opp.automation_ratio_pct}% AI)</span></div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">1. Investment Thesis &amp; Problem Evidence</h3>
      <p class="memo-p">${esc(m.executive_summary)}</p>
      <div class="kv-grid">
        <div class="kv-k">Target Buyer (ICP)</div><div class="kv-v">${esc(pe.icp)}</div>
        <div class="kv-k">Acute Pain Point</div><div class="kv-v">${esc(pe.pain_point)}</div>
        <div class="kv-k">Willingness to Pay</div><div class="kv-v">${esc(pe.wtp_signal)}</div>
      </div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">2. Bottom-Up Market Sizing &amp; Timing</h3>
      <div class="kv-grid">
        <div class="kv-k">TAM (Global)</div><div class="kv-v">${esc(ms.tam)}</div>
        <div class="kv-k">SAM (Reachable)</div><div class="kv-v">${esc(ms.sam)}</div>
        <div class="kv-k">SOM (12-Mo Solo)</div><div class="kv-v">${esc(ms.som)}</div>
        <div class="kv-k">Why Now (Catalyst)</div><div class="kv-v">${esc(ms.why_now)}</div>
      </div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">3. Business Model &amp; Unit Economics</h3>
      <div class="kv-grid">
        <div class="kv-k">Pricing Architecture</div><div class="kv-v">${esc(ue.pricing_model)}</div>
        <div class="kv-k">Estimated CAC</div><div class="kv-v">${esc(ue.cac_estimate)}</div>
        <div class="kv-k">Estimated LTV</div><div class="kv-v">${esc(ue.ltv_estimate)}</div>
        <div class="kv-k">Monthly Fixed Burn</div><div class="kv-v">${esc(ue.monthly_burn)}</div>
        <div class="kv-k">Break-Even Point</div><div class="kv-v">${esc(ue.breakeven_customers)}</div>
      </div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">4. Solo + AI Operating Blueprint (1 Human + AI Helpers)</h3>
      <div class="callout"><strong>1 Human Operator (${opp.human_hours_per_week} hrs/wk):</strong> ${esc(bp.human_role)}</div>
      <table class="agent-table">
        <thead><tr><th>AI Helper Role</th><th>Stack / APIs</th><th>Automated Responsibility</th></tr></thead>
        <tbody>${agentsHtml}</tbody>
      </table>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">5. Competitive Landscape, Wedge &amp; Moat</h3>
      <div class="kv-grid">
        <div class="kv-k">Incumbents</div><div class="kv-v">${esc((comp.incumbents || []).join(' · '))}</div>
        <div class="kv-k">Solo+AI Wedge</div><div class="kv-v">${esc(comp.wedge)}</div>
        <div class="kv-k">Moat Trajectory</div><div class="kv-v">${esc(comp.moat)}</div>
      </div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">6. Go-To-Market &amp; 7-Day Validation Smoke Test</h3>
      <div class="kv-grid">
        <div class="kv-k">Channels</div><div class="kv-v">${esc((gtm.channels || []).join(' · '))}</div>
        <div class="kv-k">First 10 Customers</div><div class="kv-v">${esc(gtm.first_10_customers)}</div>
      </div>
      <div class="callout"><strong>7-Day Pre-Build Validation Test:</strong> ${esc(gtm.validation_test_7d)}</div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">7. 14-Dimension Institutional VC Scorecard</h3>
      <div class="scorecard-list">${scorecardHtml}</div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">8. Investment Committee Critique: Bear Case, Risks &amp; Kill Criteria</h3>
      <div class="callout danger"><strong>Bear Case:</strong> ${esc(rc.bear_case)}</div>
      <div class="callout warn"><strong>Payment, Platform &amp; Regulatory Reality (Objective Commercial Assessment):</strong> ${esc(rc.payment_platform_risk)}</div>
      <h4 style="margin:14px 0 6px; font-size:13px; text-transform:uppercase; letter-spacing:0.05em; color:var(--ink-muted);">Assumption Ledger</h4>
      <table class="agent-table">
        <thead><tr><th>Risk</th><th>Untested Assumption</th><th>Fastest Validation Test</th></tr></thead>
        <tbody>${assumptionsHtml}</tbody>
      </table>
      <h4 style="margin:16px 0 6px; font-size:13px; text-transform:uppercase; letter-spacing:0.05em; color:var(--pass-fg);">Hard Kill Criteria (Shut Down Immediately If Triggered)</h4>
      <ul class="clean-list">${(rc.kill_criteria || []).map((k) => `<li>${esc(k)}</li>`).join('')}</ul>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">9. 14-Day Launch Checklist</h3>
      <div>${checklistHtml || '<span class="cell-secondary">No checklist items.</span>'}</div>
    </div>

    <div class="memo-section">
      <h3 class="memo-h3">10. Operator Notes &amp; Citations</h3>
      <div class="field">
        <textarea id="memo-notes" class="textarea" rows="3" placeholder="Add due diligence notes, domain ideas, partner contacts…">${esc(opp.user_notes || '')}</textarea>
        <div style="margin-top:8px; display:flex; justify-content:space-between; align-items:center;">
          <button class="btn btn-secondary btn-sm" id="btn-save-notes">Save Notes</button>
          <button class="btn btn-ghost btn-sm" id="btn-delete-opp" style="color:var(--pass-fg);">Delete Opportunity</button>
        </div>
      </div>
      ${sourcesHtml ? `<h4 style="margin:14px 0 6px; font-size:12px; text-transform:uppercase; color:var(--ink-muted);">Source Signals</h4><ul class="clean-list">${sourcesHtml}</ul>` : ''}
    </div>
  `;

  // Wire interactive checklist toggles
  $('memo-body')
    .querySelectorAll('input[data-check-idx]')
    .forEach((cb) => {
      cb.addEventListener('change', async () => {
        const idx = Number(cb.dataset.checkIdx);
        const list = [...(state.activeOpp.checklist || [])];
        list[idx] = { ...list[idx], done: cb.checked };
        cb.closest('.checklist-item').classList.toggle('done', cb.checked);
        try {
          state.activeOpp = await api(`/api/opportunities/${opp.id}`, {
            method: 'PATCH',
            body: JSON.stringify({ checklist: list }),
          });
        } catch (e) {
          showBanner(`Could not save checklist: ${e.message}`, 'error');
        }
      });
    });

  $('btn-save-notes').addEventListener('click', async () => {
    try {
      state.activeOpp = await api(`/api/opportunities/${opp.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ user_notes: $('memo-notes').value }),
      });
      showBanner('Notes saved.', 'success', 2500);
    } catch (e) {
      showBanner(`Error saving notes: ${e.message}`, 'error');
    }
  });

  $('btn-delete-opp').addEventListener('click', async () => {
    if (!confirm(`Delete "${opp.title}" from your deal book?`)) return;
    try {
      await api(`/api/opportunities/${opp.id}`, { method: 'DELETE' });
      closeMemo();
      await Promise.all([loadDeals(), loadOverview()]);
      showBanner('Opportunity deleted.', 'info', 3000);
    } catch (e) {
      showBanner(`Delete failed: ${e.message}`, 'error');
    }
  });
}

/* ---- Live Signals View ---- */
async function loadSignals() {
  const p = new URLSearchParams({
    source: state.signalFilters.source,
    status: state.signalFilters.status,
    limit: '120',
  });
  if (state.signalFilters.search.trim()) p.set('search', state.signalFilters.search.trim());
  try {
    state.signals = await api(`/api/signals?${p.toString()}`);
    renderSignalsList();
  } catch (e) {
    showBanner(`Failed to load signals: ${e.message}`, 'error');
  }
}

function renderSignalsList() {
  const el = $('signals-list');
  if (!state.signals.length) {
    el.innerHTML = `<div class="empty-cell">No signals match this filter. Click <strong>Scrape Live Now</strong> to pull fresh threads from HN, Reddit, Product Hunt, News &amp; GitHub.</div>`;
    return;
  }
  el.innerHTML = state.signals
    .map(
      (s) => `
      <div class="signal-row" data-sig="${esc(s.id)}">
        <div class="pain-box">
          <span class="pain-val mono">${Math.round(s.pain_score)}</span>
          <span class="pain-lbl">Pain</span>
        </div>
        <div>
          <div class="signal-meta">
            <span class="badge badge-neutral">${esc(s.source)}</span>
            <span>Query: <code>${esc(s.matched_query || s.source_category)}</code></span>
            ${s.engagement_score > 0 ? `<span class="mono">Eng: ${Math.round(s.engagement_score)}</span>` : ''}
            <span class="stage-pill">${esc(s.status)}</span>
          </div>
          <a class="signal-title" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a>
          <p class="signal-snippet">${esc(s.snippet)}</p>
        </div>
        <div class="signal-actions">
          ${
            s.status === 'vetted' && s.opportunity_id
              ? `<button class="btn btn-secondary btn-sm" data-open-opp="${esc(s.opportunity_id)}">Open Memo</button>`
              : `<button class="btn btn-primary btn-sm" data-vet-sig="${esc(s.id)}">VC Vet Signal</button>`
          }
          ${s.status === 'new' ? `<button class="btn btn-ghost btn-sm" data-dismiss-sig="${esc(s.id)}">Dismiss</button>` : ''}
        </div>
      </div>
    `
    )
    .join('');

  el.querySelectorAll('[data-vet-sig]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      btn.disabled = true;
      btn.textContent = 'Vetting…';
      try {
        const opp = await api(`/api/signals/${btn.dataset.vetSig}/vet`, { method: 'POST' });
        await Promise.all([loadSignals(), loadDeals(), loadOverview()]);
        showBanner(`VC Memo generated for "${opp.title}" (Velocity ${opp.velocity_rank_score}/100).`, 'success');
        openMemo(opp.id);
      } catch (e) {
        showBanner(`Vetting failed: ${e.message}`, 'error');
        btn.disabled = false;
        btn.textContent = 'VC Vet Signal';
      }
    });
  });

  el.querySelectorAll('[data-dismiss-sig]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      await api(`/api/signals/${btn.dataset.dismissSig}/dismiss`, { method: 'POST' });
      await Promise.all([loadSignals(), loadOverview()]);
    });
  });

  el.querySelectorAll('[data-open-opp]').forEach((btn) => {
    btn.addEventListener('click', () => openMemo(btn.dataset.openOpp));
  });
}

/* ---- Scout & Settings View ---- */
async function loadScoutControl() {
  try {
    const [cfg, runs] = await Promise.all([api('/api/settings'), api('/api/scout/runs')]);
    state.settings = cfg;
    state.runs = runs;

    $('cfg-sched-enabled').checked = !!cfg.scheduler_enabled;
    $('cfg-interval').value = String(cfg.scheduler_interval_hours || 12);
    $('cfg-autovet').value = String(cfg.auto_vet_top_n ?? 3);

    const sources = cfg.sources || {};
    ['hackernews', 'reddit_web', 'producthunt', 'review_gaps', 'news_trends', 'github_signals', 'last30days'].forEach((k) => {
      const el = $(`src-${k}`);
      if (el) el.checked = !!sources[k];
    });
    const badge = $('last30days-badge');
    badge.textContent = cfg.last30days_installed ? 'Installed & Ready' : 'Not Installed';

    $('cfg-queries').value = (cfg.custom_queries || []).join('\n');
    $('cfg-subreddits').value = (cfg.subreddits || []).join(', ');
    $('cfg-provider').value = cfg.llm_provider || 'local';
    $('cfg-model').value = cfg.llm_model || '';
    $('cfg-apikey').value = cfg.llm_api_key || '';
    $('cfg-ollama-url').value = cfg.ollama_base_url || 'http://localhost:11434';

    renderRunsList(runs);
  } catch (e) {
    showBanner(`Failed to load settings: ${e.message}`, 'error');
  }
}

function renderRunsList(runs) {
  const el = $('runs-list');
  if (!runs.length) {
    el.innerHTML = `<div class="empty-cell">No runs recorded yet. Click <strong>Run Online Scout</strong> to launch your first sweep.</div>`;
    return;
  }
  el.innerHTML = runs
    .map(
      (r) => `
      <div class="run-item">
        <div class="run-item-top">
          <span class="mono" style="font-weight:600;">${new Date(r.started_at).toLocaleString()}</span>
          <span class="badge ${r.status === 'completed' ? 'badge-strong' : 'badge-watch'}">${esc(r.trigger_type)} · ${esc(r.status)}</span>
        </div>
        <div style="color:var(--ink-secondary);">${esc(r.summary || 'Running…')}</div>
      </div>
    `
    )
    .join('');
}

async function saveSettings() {
  const btn = $('btn-save-settings');
  btn.disabled = true;
  btn.textContent = 'Saving…';
  try {
    const sources = {};
    ['hackernews', 'reddit_web', 'producthunt', 'review_gaps', 'news_trends', 'github_signals', 'last30days'].forEach((k) => {
      sources[k] = $(`src-${k}`).checked;
    });
    const payload = {
      scheduler_enabled: $('cfg-sched-enabled').checked,
      scheduler_interval_hours: Number($('cfg-interval').value),
      auto_vet_top_n: Number($('cfg-autovet').value),
      sources,
      custom_queries: $('cfg-queries')
        .value.split('\n')
        .map((s) => s.trim())
        .filter(Boolean),
      subreddits: $('cfg-subreddits')
        .value.split(',')
        .map((s) => s.trim().replace(/^r\//i, ''))
        .filter(Boolean),
      llm_provider: $('cfg-provider').value,
      llm_model: $('cfg-model').value.trim(),
      llm_api_key: $('cfg-apikey').value.trim(),
      ollama_base_url: $('cfg-ollama-url').value.trim(),
    };
    await api('/api/settings', { method: 'PUT', body: JSON.stringify(payload) });
    await loadOverview();
    showBanner('Scout schedule, sources, and vetting engine updated.', 'success');
  } catch (e) {
    showBanner(`Save failed: ${e.message}`, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Save Configuration';
  }
}

/* ---- Trigger Live Online Scout ---- */
async function triggerScoutRun() {
  const btns = [$('btn-run-scout'), $('btn-signals-refresh')].filter(Boolean);
  btns.forEach((b) => {
    b.disabled = true;
    b.dataset.orig = b.textContent;
    b.textContent = 'Scouting Live Web…';
  });
  showBanner('Scraping HN, Reddit, Product Hunt, Review Gaps, News & GitHub and running VC vetting on top signals…', 'info', 0);
  try {
    const res = await api('/api/scout/run', {
      method: 'POST',
      body: JSON.stringify({ async_mode: false }),
    });
    await Promise.all([loadOverview(), loadDeals(), state.view === 'signals' ? loadSignals() : null, state.view === 'scout' ? loadScoutControl() : null]);
    showBanner(res.summary || 'Online scout finished.', 'success', 9000);
  } catch (e) {
    showBanner(`Scout failed: ${e.message}`, 'error');
  } finally {
    btns.forEach((b) => {
      b.disabled = false;
      b.textContent = b.dataset.orig || 'Run Online Scout';
    });
  }
}

/* ---- Submit Custom Idea Modal ---- */
function openSubmitModal() {
  $('submit-modal-backdrop').classList.remove('hidden');
  $('idea-title').focus();
}

function closeSubmitModal() {
  $('submit-modal-backdrop').classList.add('hidden');
  $('submit-idea-form').reset();
}

async function handleSubmitIdea(ev) {
  ev.preventDefault();
  const btn = $('btn-submit-idea');
  btn.disabled = true;
  btn.textContent = 'Running VC Committee…';
  try {
    const opp = await api('/api/opportunities/submit', {
      method: 'POST',
      body: JSON.stringify({
        title: $('idea-title').value.trim(),
        url: $('idea-url').value.trim() || null,
        description: $('idea-desc').value.trim(),
      }),
    });
    closeSubmitModal();
    await Promise.all([loadDeals(), loadOverview()]);
    showBanner(`VC Investment Memo ready for "${opp.title}" (Velocity ${opp.velocity_rank_score}/100).`, 'success');
    openMemo(opp.id);
  } catch (e) {
    showBanner(`Submission failed: ${e.message}`, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Run VC Vetting Process';
  }
}

/* ---- Event Listeners & Init ---- */
function wireEvents() {
  document.querySelectorAll('.nav-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
  });

  $('btn-run-scout').addEventListener('click', triggerScoutRun);
  $('btn-signals-refresh').addEventListener('click', triggerScoutRun);
  $('btn-save-settings').addEventListener('click', saveSettings);

  // Deal filters
  let searchTimer;
  $('deal-search').addEventListener('input', (e) => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.filters.search = e.target.value;
      loadDeals();
    }, 200);
  });

  $('tier-filter').querySelectorAll('.seg-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      $('tier-filter').querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.filters.scale_tier = btn.dataset.tier;
      loadDeals();
    });
  });

  $('stage-filter').addEventListener('change', (e) => {
    state.filters.stage = e.target.value;
    loadDeals();
  });

  $('sort-select').addEventListener('change', (e) => {
    state.filters.sort_by = e.target.value;
    loadDeals();
  });

  // Signal filters
  let sigTimer;
  $('signal-search').addEventListener('input', (e) => {
    clearTimeout(sigTimer);
    sigTimer = setTimeout(() => {
      state.signalFilters.search = e.target.value;
      loadSignals();
    }, 200);
  });
  $('signal-source-filter').addEventListener('change', (e) => {
    state.signalFilters.source = e.target.value;
    loadSignals();
  });
  $('signal-status-filter').addEventListener('change', (e) => {
    state.signalFilters.status = e.target.value;
    loadSignals();
  });

  // Memo drawer controls
  $('btn-memo-close').addEventListener('click', closeMemo);
  $('memo-backdrop').addEventListener('click', closeMemo);
  $('memo-stage-select').addEventListener('change', async (e) => {
    if (!state.activeOpp) return;
    try {
      state.activeOpp = await api(`/api/opportunities/${state.activeOpp.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ pipeline_stage: e.target.value }),
      });
      await Promise.all([loadDeals(), loadOverview()]);
      showBanner(`Stage updated to "${e.target.value}".`, 'success', 2500);
    } catch (err) {
      showBanner(`Stage update failed: ${err.message}`, 'error');
    }
  });

  $('btn-memo-revet').addEventListener('click', async () => {
    if (!state.activeOpp) return;
    const btn = $('btn-memo-revet');
    btn.disabled = true;
    btn.textContent = 'Re-Vetting…';
    try {
      const updated = await api(`/api/opportunities/${state.activeOpp.id}/revet`, { method: 'POST' });
      state.activeOpp = updated;
      renderMemoDrawer(updated);
      await loadDeals();
      showBanner('Opportunity re-vetted using current committee configuration.', 'success', 3500);
    } catch (e) {
      showBanner(`Re-vet failed: ${e.message}`, 'error');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Re-Vet';
    }
  });

  // Submit custom idea modal
  $('btn-open-submit').addEventListener('click', openSubmitModal);
  $('btn-close-submit').addEventListener('click', closeSubmitModal);
  $('btn-cancel-submit').addEventListener('click', closeSubmitModal);
  $('submit-modal-backdrop').addEventListener('click', (e) => {
    if (e.target === $('submit-modal-backdrop')) closeSubmitModal();
  });
  $('submit-idea-form').addEventListener('submit', handleSubmitIdea);

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeMemo();
      closeSubmitModal();
    }
  });
}

async function init() {
  wireEvents();
  await Promise.all([loadOverview(), loadDeals()]);
}

init();
