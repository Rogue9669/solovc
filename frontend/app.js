/**
 * SoloVC Live Web App — Real-Time Backend Synced Frontend (Phone + Desktop)
 * Zero localStorage silos: all shortlists, archives, notes, checklists, settings & deep-dive queues
 * persist directly in the shared SoloVC server database.
 */
(() => {
  'use strict';

  const STATE = {
    overview: null,
    opportunities: [],
    signals: [],
    runs: [],
    settings: null,
    queue: [],
    authRequired: false,
    authenticated: true,
    activeOppId: null,
    currentView: 'deals',
    scoutPollTimer: null,
  };

  const F = {
    triage: 'active',
    search: '',
    edge: 'all',
    geo: 'all',
    built: 'all',
    depth: 'all',
    cap: 'all',
    tier: 'all',
    sort: 'velocity',
  };

  const SF = { search: '', source: 'all', status: 'all' };

  const SOURCE_LABELS = {
    au_regulatory_radar: 'AU Statutory Radar (AUSTRAC/OAIC/TGA/AusTender)',
    ecosystem_gaps: 'Ecosystem Gaps (Shopify/Xero/Arctic Shift)',
    hackernews: 'Hacker News',
    reddit_web: 'Reddit Communities',
    producthunt: 'Product Hunt',
    review_gaps: 'Review & App Store Gaps',
    news_trends: 'Macro News & Deadlines',
    github_signals: 'GitHub Trending & Issues',
    high_edge: 'High-Edge & Arbitrage',
    fear_lowtech: 'Fear & Low-Tech Signals',
    last30days: 'last30days Deep Social Sweep',
  };

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
  const fmtM = (n) => {
    const v = Number(n || 0);
    return v >= 1000 ? '$' + (v % 1000 === 0 ? `${v / 1000}k` : `${(v / 1000).toFixed(1)}k`) : '$' + v.toLocaleString();
  };
  const bCls = (v) => {
    const u = String(v || '').toUpperCase();
    if (u === 'STRONG INVEST') return 'b-strong';
    if (u === 'INVEST') return 'b-invest';
    if (u === 'WATCH') return 'b-watch';
    return 'b-pass';
  };
  const getStage = (o) => (o && o.pipeline_stage) || 'inbox';

  function setSyncPill(mode, text) {
    const pill = $('sync-pill');
    if (!pill) return;
    pill.className = 'sync-pill' + (mode === 'syncing' ? ' syncing' : mode === 'offline' ? ' offline' : '');
    pill.textContent = text;
  }

  function toast(msg, opts = {}) {
    const t = $('toast');
    t.className = 'toast' + (opts.error ? ' error' : '');
    t.innerHTML = `<span>${esc(msg)}</span><div class="action-row">${opts.undo ? '<button id="btn-toast-undo" class="btn btn-primary" style="padding:3px 9px;font-size:11px;">Undo</button>' : ''}<button id="btn-toast-ok" class="btn btn-secondary" style="padding:3px 8px;font-size:11px;">OK</button></div>`;
    t.classList.remove('hidden');
    $('btn-toast-ok').addEventListener('click', () => t.classList.add('hidden'));
    if (opts.undo) {
      $('btn-toast-undo').addEventListener('click', () => {
        t.classList.add('hidden');
        opts.undo();
      });
    }
    clearTimeout(t._tm);
    t._tm = setTimeout(() => t.classList.add('hidden'), 5500);
  }

  async function api(path, options = {}) {
    const method = options.method || 'GET';
    if (method !== 'GET') setSyncPill('syncing', '● Saving…');
    const headers = { ...(options.headers || {}) };
    if (options.body !== undefined && !(options.body instanceof FormData)) {
      headers['Content-Type'] = 'application/json';
    }
    try {
      const res = await fetch(path, {
        method,
        headers,
        credentials: 'same-origin',
        body: options.body !== undefined && typeof options.body !== 'string' ? JSON.stringify(options.body) : options.body,
      });
      if (res.status === 401) {
        STATE.authenticated = false;
        showAuthOverlay(true);
        throw new Error('Authentication required');
      }
      if (!res.ok) {
        let detail = `Request failed (${res.status})`;
        try {
          const errJson = await res.json();
          if (errJson && errJson.detail) detail = typeof errJson.detail === 'string' ? errJson.detail : JSON.stringify(errJson.detail);
        } catch {}
        throw new Error(detail);
      }
      if (method !== 'GET') setSyncPill('ok', '● Live Synced');
      const ct = res.headers.get('content-type') || '';
      return ct.includes('application/json') ? await res.json() : await res.text();
    } catch (err) {
      setSyncPill('offline', '● Sync Error');
      throw err;
    }
  }

  function showAuthOverlay(show) {
    $('auth-overlay').classList.toggle('hidden', !show);
    $('btn-logout').classList.toggle('hidden', !STATE.authRequired || !STATE.authenticated);
    if (show) {
      setTimeout(() => $('auth-passcode').focus(), 60);
    }
  }

  async function checkAuthAndBoot() {
    try {
      const status = await api('/api/auth/status');
      STATE.authRequired = Boolean(status.auth_required);
      STATE.authenticated = Boolean(status.authenticated);
      if (STATE.authRequired && !STATE.authenticated) {
        showAuthOverlay(true);
        return;
      }
      showAuthOverlay(false);
      await loadAllData();
    } catch (err) {
      toast(`Connection error: ${err.message}`, { error: true });
    }
  }

  async function loadAllData(silent = false) {
    if (!silent) setSyncPill('syncing', '● Syncing…');
    try {
      const [overview, opps, sigs, runs, settings] = await Promise.all([
        api('/api/overview'),
        api('/api/opportunities?sort_by=velocity'),
        api('/api/signals?limit=220'),
        api('/api/scout/runs?limit=25'),
        api('/api/settings'),
      ]);
      STATE.overview = overview;
      STATE.opportunities = opps || [];
      STATE.signals = sigs || [];
      STATE.runs = runs || [];
      STATE.settings = settings;
      STATE.queue = (overview && overview.queue) || [];

      updateQueueBar();
      updateKPIs();
      renderDeals();
      renderSignals();
      renderRuns();
      populateSettingsForm();
      if (STATE.activeOppId) {
        const refreshed = STATE.opportunities.find((x) => x.id === STATE.activeOppId);
        if (refreshed) renderMemoView(refreshed);
      }
      syncScoutButtonState();
      setSyncPill('ok', '● Live Synced');
    } catch (err) {
      if (err.message !== 'Authentication required') {
        toast(`Failed to sync data: ${err.message}`, { error: true });
      }
    }
  }

  function showView(v) {
    STATE.currentView = v;
    ['deals', 'memo', 'signals', 'scout'].forEach((id) => {
      $(`view-${id}`).classList.toggle('hidden', id !== v);
    });
    const tab = v === 'memo' ? 'deals' : v;
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b.dataset.tab === tab));
  }

  const isQueued = (key) => STATE.queue.some((x) => x.key === key);

  function updateQueueBar() {
    $('queue-count').textContent = STATE.queue.length;
    $('queue-bar').classList.toggle('hidden', STATE.queue.length === 0);
  }

  async function toggleQueueItem(item) {
    try {
      const res = await api('/api/queue/toggle', { method: 'POST', body: item });
      STATE.queue = res.items || [];
      updateQueueBar();
      updateKPIs();
      renderDeals();
      renderSignals();
      if (STATE.activeOppId === item.key) syncMemoActionBtns();
    } catch (err) {
      toast(`Queue update failed: ${err.message}`, { error: true });
    }
  }

  async function patchOpportunity(id, patch, successMsg, undoPatch = null) {
    try {
      const updated = await api(`/api/opportunities/${encodeURIComponent(id)}`, {
        method: 'PATCH',
        body: patch,
      });
      const idx = STATE.opportunities.findIndex((o) => o.id === id);
      if (idx >= 0) STATE.opportunities[idx] = updated;
      updateKPIs();
      renderDeals();
      if (STATE.activeOppId === id) {
        syncMemoActionBtns();
      }
      if (successMsg) {
        toast(successMsg, undoPatch ? { undo: () => patchOpportunity(id, undoPatch, 'Reverted change.') } : {});
      }
      return updated;
    } catch (err) {
      toast(`Save failed: ${err.message}`, { error: true });
      return null;
    }
  }

  async function toggleShortlist(id) {
    const opp = STATE.opportunities.find((x) => x.id === id);
    if (!opp) return;
    const prev = getStage(opp);
    const next = ['shortlisted', 'diligence', 'building'].includes(prev) ? 'inbox' : 'shortlisted';
    await patchOpportunity(
      id,
      { pipeline_stage: next },
      next === 'shortlisted' ? `★ Shortlisted "${opp.title}" (synced to server).` : `Removed "${opp.title}" from Shortlist.`,
    );
  }

  async function togglePass(id) {
    const opp = STATE.opportunities.find((x) => x.id === id);
    if (!opp) return;
    const prev = getStage(opp);
    const next = prev === 'passed' ? 'inbox' : 'passed';
    await patchOpportunity(
      id,
      { pipeline_stage: next },
      next === 'passed' ? `Marked "${opp.title}" as Not Interested.` : `Restored "${opp.title}" to Active feed.`,
      next === 'passed' ? { pipeline_stage: prev } : null,
    );
  }

  async function toggleArchive(id) {
    const opp = STATE.opportunities.find((x) => x.id === id);
    if (!opp) return;
    const prev = getStage(opp);
    const next = prev === 'archived' ? 'inbox' : 'archived';
    await patchOpportunity(
      id,
      { pipeline_stage: next },
      next === 'archived' ? `Archived "${opp.title}" (saved under 📦 Archived).` : `Restored "${opp.title}" from Archive.`,
      next === 'archived' ? { pipeline_stage: prev } : null,
    );
  }

  function updateKPIs() {
    const opps = STATE.opportunities || [];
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
    const avgV = velPool.length
      ? (velPool.reduce((a, b) => a + Number(b.velocity_rank_score || 0), 0) / velPool.length).toFixed(1)
      : '0';
    const totSigs = (STATE.overview && STATE.overview.stats && STATE.overview.stats.total_signals) || STATE.signals.length;

    $('cnt-deals').textContent = activeN;
    $('cnt-signals').textContent = totSigs;
    $('kpi-total').textContent = activeN;
    $('kpi-depth').textContent = `${activeDeepN} deep VC · ${archN} archived`;
    $('kpi-vel').textContent = `${avgV}/100`;
    $('kpi-triage').textContent = `${shortN} / ${passN}`;
    $('kpi-queued-meta').textContent = `${STATE.queue.length} queued for Deep Dive`;
    $('kpi-sigs').textContent = `${totSigs} signals`;
    $('tc-active').textContent = activeN;
    $('tc-short').textContent = shortN;
    $('tc-unrev').textContent = unrevN;
    $('tc-pass').textContent = passN;
    $('tc-arch').textContent = archN;

    const sched = STATE.overview && STATE.overview.scheduler;
    const llm = STATE.overview && STATE.overview.llm_provider ? STATE.overview.llm_provider.toUpperCase() : 'LOCAL';
    $('kpi-sync').textContent = sched && sched.enabled
      ? `AI: ${llm} · Auto-scan ${sched.interval_hours || 12}h`
      : `AI: ${llm} · Manual scout mode`;
  }

  function getFilteredDeals() {
    let list = [...STATE.opportunities];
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
      newest: (a, b) => String(b.created_at || '').localeCompare(String(a.created_at || '')),
    };
    list.sort(S[F.sort] || S.velocity);
    return list;
  }

  const depthBadge = (d) => (d.diligence_depth || 'deep_vc') === 'deep_vc'
    ? '<span class="badge b-depth-deep">Stage 2: Full VC</span>'
    : '<span class="badge b-depth-s1">Stage 1: Screened</span>';

  const geoBadge = (d) => {
    const m = d.market_scope || 'Global (USD)';
    return `<span class="badge ${m === 'Global (USD)' ? 'b-invest' : 'b-neutral'}">${esc(m)}</span>`;
  };

  const builtBadge = (d) => (d.built_repo ? `<span class="badge b-strong">Built: ${esc(d.built_repo)}</span>` : '');

  const antiDiyBadge = (d) => {
    const score = d.memo && d.memo.anti_diy_score;
    if (score === undefined || score === null) return '';
    const n = Number(score);
    const cls = n >= 9.0 ? 'b-strong' : n >= 8.2 ? 'b-invest' : 'b-watch';
    return `<span class="badge ${cls}" title="Why prospects PAY us instead of fixing it themselves">Anti-DIY ${n.toFixed(1)}/10</span>`;
  };

  function renderDeals() {
    const deals = getFilteredDeals();
    const tbody = $('deal-tbody');
    const mCards = $('mobile-cards');

    if (!deals.length) {
      const emptyMsg = F.triage === 'shortlisted'
        ? 'No shortlisted deals yet. Tap ☆ Shortlist on any opportunity to sync it here across devices.'
        : F.triage === 'passed'
        ? 'No deals marked as Not Interested.'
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
                ? `<button class="btn btn-primary" data-arch-opp="${esc(d.id)}">↺ Unarchive</button>
                   <button class="btn btn-secondary" data-short-opp="${esc(d.id)}">☆ Shortlist</button>`
                : `<button class="btn ${isShort ? 'btn-shortlist-active' : 'btn-secondary'}" data-short-opp="${esc(d.id)}">${isShort ? '★ Saved' : '☆ Shortlist'}</button>
                   <button class="btn ${isPass ? 'btn-pass-active' : 'btn-pass-idle'}" data-pass-opp="${esc(d.id)}">${isPass ? '↺ Restore' : '✕ Pass'}</button>
                   <button class="btn btn-secondary" data-arch-opp="${esc(d.id)}" title="Archive">📦</button>
                   <button class="btn ${qd ? 'btn-queued' : 'btn-secondary'}" data-q-opp="${esc(d.id)}">${qd ? '✓ Queued' : '+ Deep'}</button>`}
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
            <div class="action-row" style="width:100%;justify-content:space-between;">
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
        const opp = STATE.opportunities.find((x) => x.id === btn.dataset.qOpp);
        if (opp) toggleQueueItem({ key: opp.id, type: 'opportunity', title: opp.title, extra: opp.edge_profile || '' });
      });
    });
    document.querySelectorAll('[data-opp]').forEach((el) => {
      el.addEventListener('click', () => openMemo(el.dataset.opp));
    });
  }

  function syncMemoActionBtns() {
    const opp = STATE.opportunities.find((x) => x.id === STATE.activeOppId);
    if (!opp) return;
    const stg = getStage(opp);
    const isShort = ['shortlisted', 'diligence', 'building'].includes(stg);
    const isPass = stg === 'passed';
    const isArch = stg === 'archived';
    const qd = isQueued(opp.id);

    $('memo-stage').value = stg;
    const sb = $('btn-memo-shortlist');
    sb.className = isShort ? 'btn btn-shortlist-active' : 'btn btn-secondary';
    sb.textContent = isShort ? '★ Shortlisted' : '☆ Shortlist';

    const pb = $('btn-memo-pass');
    pb.className = isPass ? 'btn btn-pass-active' : 'btn btn-pass-idle';
    pb.textContent = isPass ? '↺ Restore to Active' : '✕ Not Interested';

    const ab = $('btn-memo-archive');
    ab.className = isArch ? 'btn btn-primary' : 'btn btn-secondary';
    ab.textContent = isArch ? '↺ Unarchive' : '📦 Archive';

    const qb = $('btn-memo-queue');
    qb.className = qd ? 'btn btn-queued' : 'btn btn-secondary';
    qb.textContent = qd ? '✓ Queued for Deep VC' : '+ Deep Dive';
  }

  function openMemo(id) {
    const opp = STATE.opportunities.find((x) => x.id === id);
    if (!opp) return;
    STATE.activeOppId = opp.id;
    renderMemoView(opp);
    showView('memo');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function renderMemoView(o) {
    const m = o.memo || {};
    const pe = m.problem_evidence || {};
    const ms = m.market_sizing || {};
    const ue = m.unit_economics || {};
    const bp = m.solo_ai_blueprint || {};
    const comp = m.competition || {};
    const gtm = m.gtm || {};
    const rc = m.risk_critique || {};
    const checks = o.checklist || [];

    $('memo-badges').innerHTML = `
      ${geoBadge(o)}
      ${builtBadge(o)}
      ${antiDiyBadge(o)}
      ${depthBadge(o)}
      <span class="badge b-edge">${esc(o.edge_profile || 'General')}</span>
      <span class="badge ${bCls(o.verdict)}">${esc(o.verdict)}</span>
      <span class="badge b-neutral">Velocity ${Number(o.velocity_rank_score).toFixed(1)}/100</span>
      <span class="badge b-neutral">VC ${Number(o.vc_conviction_score).toFixed(1)}/100</span>
    `;
    $('memo-title').textContent = o.title;
    $('memo-tagline').textContent = o.tagline;
    syncMemoActionBtns();

    const sfs = m.scan_find_sell || null;
    const scanFindSellHtml = sfs ? `
      <div class="pe-wrap sfs" id="scan-find-sell-box">
        <span class="pe-kicker">Scan → Find → Sell Compliance Wedge · Anti-DIY ${Number(m.anti_diy_score || 0).toFixed(1)}/10</span>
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

    const rawSummary = String(m.executive_summary || '');
    const s2Marker = 'STAGE-2 LIVE VC VERIFICATION (DEC 2026):';
    let summaryHtml = '';
    if (rawSummary.includes(s2Marker)) {
      const [basePart, verifiedPart] = rawSummary.split(s2Marker);
      summaryHtml = `
        <p class="memo-p" style="white-space:pre-line;">${esc(basePart.trim())}</p>
        <div class="callout" style="border-left:3px solid var(--navy);background:#EEF3F9;white-space:pre-line;">
          <strong>Stage-2 Live VC Verification (Dec 2026):</strong> ${esc(verifiedPart.trim())}
        </div>
      `;
    } else {
      summaryHtml = `<p class="memo-p" style="white-space:pre-line;">${esc(rawSummary)}</p>`;
    }

    const citations = (o.source_signals || []).filter((s) => s && s.url);
    const citationsHtml = citations.length ? `
      <div class="memo-sec">
        <h3 class="memo-h3">8. Verified Sources &amp; Live Citations</h3>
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

    $('memo-body').innerHTML = `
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
        <h3 class="memo-h3">3. Solo + AI Operating Blueprint</h3>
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
        <h3 class="memo-h3">6. IC Critique: Bear Case, Platform Risk &amp; Kill Criteria</h3>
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
        <h3 class="memo-h3">7. Synced 14-Day Launch Checklist &amp; Notes</h3>
        <div>
          ${checks.map((c, idx) => `<label class="chk-row ${c.done ? 'done' : ''}"><input type="checkbox" data-chk="${idx}" ${c.done ? 'checked' : ''} /><span>${esc(c.step)}</span></label>`).join('')}
        </div>
        <textarea id="memo-notes" class="textarea" rows="3" style="width:100%;margin-top:12px;" placeholder="Add due diligence notes, domain ideas, pricing thoughts — synced to server…">${esc(o.user_notes || '')}</textarea>
        <div style="margin-top:8px;"><button id="btn-save-notes" class="btn btn-primary">Save Notes to Server</button></div>
      </div>
      ${citationsHtml}
    `;

    document.querySelectorAll('[data-chk]').forEach((cb) => {
      cb.addEventListener('change', async () => {
        const updatedList = (o.checklist || []).map((item, idx) => (idx === Number(cb.dataset.chk) ? { ...item, done: cb.checked } : item));
        cb.closest('.chk-row').classList.toggle('done', cb.checked);
        const res = await patchOpportunity(o.id, { checklist: updatedList });
        if (res) o.checklist = res.checklist;
      });
    });

    $('btn-save-notes').addEventListener('click', async () => {
      await patchOpportunity(o.id, { user_notes: $('memo-notes').value }, 'Notes synced to server.');
    });
  }

  function renderSignals() {
    let sigs = [...STATE.signals];
    if (SF.source !== 'all') sigs = sigs.filter((s) => s.source === SF.source);
    if (SF.status !== 'all') sigs = sigs.filter((s) => s.status === SF.status);
    if (SF.search.trim()) {
      const q = SF.search.trim().toLowerCase();
      sigs = sigs.filter((s) => `${s.title} ${s.snippet} ${s.matched_query} ${s.source}`.toLowerCase().includes(q));
    }
    const el = $('signals-list');
    el.innerHTML = sigs.length ? sigs.map((s) => {
      const qd = isQueued(s.id);
      return `
        <div class="sig-row">
          <div class="pain-box"><div class="mono" style="font-size:15px;font-weight:600;">${Math.round(s.pain_score || 0)}</div><div style="font-size:9.5px;text-transform:uppercase;color:var(--ink-muted);">Pain</div></div>
          <div style="min-width:0;flex:1;">
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px;color:var(--ink-muted);">
              <span class="badge b-edge">${esc(s.source)}</span>
              <span class="badge b-neutral">${esc(s.status || 'new')}</span>
              <span>${esc(s.matched_query || s.source_category)}</span>
            </div>
            <a class="sig-link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a>
            <p class="sig-snip">${esc(s.snippet)}</p>
          </div>
          <div class="action-row">
            <button class="btn btn-primary" data-vet-sig="${esc(s.id)}">Vet Now</button>
            <button class="btn ${qd ? 'btn-queued' : 'btn-secondary'}" data-q-sig="${esc(s.id)}">${qd ? '✓ Queued' : '+ Deep'}</button>
            ${s.status !== 'dismissed' ? `<button class="btn btn-pass-idle" data-dismiss-sig="${esc(s.id)}" title="Dismiss">✕</button>` : ''}
          </div>
        </div>
      `;
    }).join('') : '<div style="padding:28px;text-align:center;color:var(--ink-muted);">No signals match this filter.</div>';

    el.querySelectorAll('[data-q-sig]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const s = STATE.signals.find((x) => x.id === btn.dataset.qSig);
        if (s) toggleQueueItem({ key: s.id, type: 'signal', title: s.title, extra: s.url || '' });
      });
    });

    el.querySelectorAll('[data-vet-sig]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        btn.disabled = true;
        btn.textContent = 'Vetting…';
        try {
          const created = await api(`/api/signals/${encodeURIComponent(btn.dataset.vetSig)}/vet`, { method: 'POST' });
          await loadAllData(true);
          toast(`Vetted signal -> "${created.title}" (${created.verdict}).`);
          openMemo(created.id);
        } catch (err) {
          toast(`Vetting failed: ${err.message}`, { error: true });
          btn.disabled = false;
          btn.textContent = 'Vet Now';
        }
      });
    });

    el.querySelectorAll('[data-dismiss-sig]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        try {
          await api(`/api/signals/${encodeURIComponent(btn.dataset.dismissSig)}/dismiss`, { method: 'POST' });
          const s = STATE.signals.find((x) => x.id === btn.dataset.dismissSig);
          if (s) s.status = 'dismissed';
          renderSignals();
          toast('Signal dismissed.');
        } catch (err) {
          toast(`Dismiss failed: ${err.message}`, { error: true });
        }
      });
    });
  }

  function renderRuns() {
    const runs = STATE.runs || [];
    const sched = STATE.overview && STATE.overview.scheduler;
    $('sched-status-text').textContent = sched
      ? `Scheduler: ${sched.enabled ? `Active every ${sched.interval_hours}h` : 'Paused'}${sched.next_run_time ? ` · Next run: ${new Date(sched.next_run_time).toLocaleString()}` : ''}`
      : 'Scheduler ready.';

    $('runs-list').innerHTML = runs.length ? runs.map((r) => `
      <div class="run-row">
        <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px;flex-wrap:wrap;" class="mono">
          <strong>${new Date(r.started_at).toLocaleString()}</strong>
          <span class="badge ${r.status === 'completed' ? 'b-strong' : 'b-watch'}">${esc(r.trigger_type)} · ${esc(r.status)}</span>
        </div>
        <div style="color:var(--ink-secondary);">${esc(r.summary || 'Run recorded.')}</div>
      </div>
    `).join('') : '<div style="padding:24px;text-align:center;color:var(--ink-muted);">No scout runs logged yet.</div>';
  }

  function populateSettingsForm() {
    const s = STATE.settings;
    if (!s) return;
    $('set-provider').value = s.llm_provider || 'local';
    $('set-model').value = s.llm_model || '';
    $('set-apikey').value = '';
    $('set-apikey').placeholder = s.llm_api_key_set ? `Saved (${s.llm_api_key}) — leave blank to keep` : 'Paste Gemini / OpenAI / Anthropic key…';
    $('set-interval').value = s.scheduler_interval_hours || 12;
    $('set-autovet').value = s.auto_vet_top_n ?? 3;
    $('set-sched-enabled').checked = Boolean(s.scheduler_enabled);

    const sources = s.sources || {};
    $('sources-grid').innerHTML = Object.keys(SOURCE_LABELS).map((k) => `
      <label class="chk-inline">
        <input type="checkbox" data-source-key="${esc(k)}" ${sources[k] ? 'checked' : ''} />
        <span>${esc(SOURCE_LABELS[k])}</span>
      </label>
    `).join('');
  }

  function syncScoutButtonState() {
    const running = Boolean(STATE.overview && STATE.overview.runtime && STATE.overview.runtime.running);
    const btn = $('btn-run-scout');
    btn.disabled = running;
    btn.textContent = running ? 'Scouting…' : 'Run Live Scout';
    if (running && !STATE.scoutPollTimer) {
      STATE.scoutPollTimer = setInterval(async () => {
        try {
          const ov = await api('/api/overview');
          STATE.overview = ov;
          if (!ov.runtime || !ov.runtime.running) {
            clearInterval(STATE.scoutPollTimer);
            STATE.scoutPollTimer = null;
            await loadAllData(true);
            toast('Online scout sweep completed and synced!');
          }
        } catch {}
      }, 3000);
    }
  }

  async function triggerLiveScout() {
    const btn = $('btn-run-scout');
    btn.disabled = true;
    btn.textContent = 'Starting…';
    try {
      await api('/api/scout/run', { method: 'POST', body: { async_mode: true } });
      toast('Live online scout started in background — dashboard will refresh automatically when finished.');
      await loadAllData(true);
    } catch (err) {
      toast(`Scout launch failed: ${err.message}`, { error: true });
      btn.disabled = false;
      btn.textContent = 'Run Live Scout';
    }
  }

  function openSubmitModal(open) {
    $('submit-modal').classList.toggle('hidden', !open);
    $('submit-error').classList.add('hidden');
    if (open) setTimeout(() => $('idea-title').focus(), 40);
  }

  // ---- Wire Events ----
  document.querySelectorAll('.tab-btn').forEach((b) => b.addEventListener('click', () => showView(b.dataset.tab)));
  $('btn-back').addEventListener('click', () => { STATE.activeOppId = null; showView('deals'); });
  $('btn-refresh').addEventListener('click', () => loadAllData());
  $('btn-run-scout').addEventListener('click', triggerLiveScout);
  $('btn-scout-now-panel').addEventListener('click', triggerLiveScout);
  $('btn-open-submit').addEventListener('click', () => openSubmitModal(true));
  $('btn-close-submit').addEventListener('click', () => openSubmitModal(false));
  $('btn-cancel-submit').addEventListener('click', () => openSubmitModal(false));
  $('submit-modal').addEventListener('click', (e) => { if (e.target === $('submit-modal')) openSubmitModal(false); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !$('submit-modal').classList.contains('hidden')) openSubmitModal(false);
  });

  $('auth-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errEl = $('auth-error');
    errEl.classList.add('hidden');
    $('btn-auth-submit').disabled = true;
    try {
      await api('/api/auth/login', { method: 'POST', body: { passcode: $('auth-passcode').value } });
      $('auth-passcode').value = '';
      STATE.authenticated = true;
      showAuthOverlay(false);
      await loadAllData();
    } catch (err) {
      errEl.textContent = err.message;
      errEl.classList.remove('hidden');
    } finally {
      $('btn-auth-submit').disabled = false;
    }
  });

  $('btn-logout').addEventListener('click', async () => {
    await api('/api/auth/logout', { method: 'POST' });
    STATE.authenticated = false;
    showAuthOverlay(true);
  });

  $('submit-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errEl = $('submit-error');
    errEl.classList.add('hidden');
    const btn = $('btn-confirm-submit');
    btn.disabled = true;
    btn.textContent = 'Running VC Committee…';
    try {
      const payload = {
        title: $('idea-title').value.trim(),
        description: $('idea-desc').value.trim(),
        edge_profile: $('idea-profile').value,
      };
      const rawUrl = $('idea-url').value.trim();
      if (rawUrl) payload.url = rawUrl;
      const created = await api('/api/opportunities/submit', { method: 'POST', body: payload });
      $('submit-form').reset();
      openSubmitModal(false);
      await loadAllData(true);
      toast(`VC vetted & saved "${created.title}" (${created.verdict}).`);
      openMemo(created.id);
    } catch (err) {
      errEl.textContent = err.message;
      errEl.classList.remove('hidden');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Run VC Vetting & Save';
    }
  });

  $('settings-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const sources = {};
    document.querySelectorAll('[data-source-key]').forEach((cb) => {
      sources[cb.dataset.sourceKey] = cb.checked;
    });
    const body = {
      llm_provider: $('set-provider').value,
      llm_model: $('set-model').value.trim() || 'gemini-2.5-flash',
      scheduler_interval_hours: Number($('set-interval').value || 12),
      auto_vet_top_n: Number($('set-autovet').value || 0),
      scheduler_enabled: $('set-sched-enabled').checked,
      sources,
    };
    const keyVal = $('set-apikey').value.trim();
    if (keyVal) body.llm_api_key = keyVal;
    try {
      STATE.settings = await api('/api/settings', { method: 'PUT', body });
      await loadAllData(true);
      toast('Settings & schedule saved to server.');
    } catch (err) {
      toast(`Settings save failed: ${err.message}`, { error: true });
    }
  });

  $('btn-archive-inbox').addEventListener('click', async () => {
    try {
      const res = await api('/api/opportunities/archive-active', { method: 'POST', body: { include_shortlisted: false } });
      await loadAllData(true);
      toast(`Moved ${res.archived_count} unreviewed inbox deals into 📦 Archived (Shortlisted kept active).`);
    } catch (err) {
      toast(`Archive failed: ${err.message}`, { error: true });
    }
  });

  $('btn-memo-shortlist').addEventListener('click', () => { if (STATE.activeOppId) toggleShortlist(STATE.activeOppId); });
  $('btn-memo-pass').addEventListener('click', () => { if (STATE.activeOppId) togglePass(STATE.activeOppId); });
  $('btn-memo-archive').addEventListener('click', () => { if (STATE.activeOppId) toggleArchive(STATE.activeOppId); });
  $('btn-memo-queue').addEventListener('click', () => {
    const opp = STATE.opportunities.find((x) => x.id === STATE.activeOppId);
    if (opp) toggleQueueItem({ key: opp.id, type: 'opportunity', title: opp.title, extra: opp.edge_profile || '' });
  });
  $('btn-memo-revet').addEventListener('click', async () => {
    if (!STATE.activeOppId) return;
    const btn = $('btn-memo-revet');
    btn.disabled = true;
    btn.textContent = 'Re-Vetting…';
    try {
      const updated = await api(`/api/opportunities/${encodeURIComponent(STATE.activeOppId)}/revet`, { method: 'POST' });
      const idx = STATE.opportunities.findIndex((x) => x.id === updated.id);
      if (idx >= 0) STATE.opportunities[idx] = updated;
      renderMemoView(updated);
      updateKPIs();
      renderDeals();
      toast(`Re-vetted "${updated.title}" with active AI engine.`);
    } catch (err) {
      toast(`Re-vet failed: ${err.message}`, { error: true });
    } finally {
      btn.disabled = false;
      btn.textContent = '↻ Re-Vet';
    }
  });

  $('memo-stage').addEventListener('change', (e) => {
    if (STATE.activeOppId) patchOpportunity(STATE.activeOppId, { pipeline_stage: e.target.value }, `Stage updated to "${e.target.value}".`);
  });

  $('btn-export').addEventListener('click', () => {
    if (!STATE.activeOppId) return;
    window.location.href = `/api/opportunities/${encodeURIComponent(STATE.activeOppId)}/export.md`;
  });

  $('btn-run-queue-ai').addEventListener('click', async () => {
    const btn = $('btn-run-queue-ai');
    btn.disabled = true;
    btn.textContent = 'Running Deep Dive…';
    try {
      const res = await api('/api/queue/run-ai-deep-dive', { method: 'POST' });
      await loadAllData(true);
      toast(`Completed server-side AI Deep-Dive on ${res.processed} queued item(s).`);
    } catch (err) {
      toast(`AI Deep-Dive failed: ${err.message}`, { error: true });
    } finally {
      btn.disabled = false;
      btn.textContent = 'Run AI Deep-Dive Now';
    }
  });

  $('btn-copy-queue').addEventListener('click', async () => {
    if (!STATE.queue.length) return;
    const lines = [
      'Run Stage-2 Deep VC Research (live web competitor pricing, exact affiliate/payment/processor rails, legal bounds, realistic unit economics, bear case, kill criteria, and 14-day launch playbook) and publish the upgraded memos to SoloVC for:',
      ...STATE.queue.map((item, i) => `${i + 1}. [${String(item.type || 'opportunity').toUpperCase()}] ${item.title}${item.extra ? ' (' + item.extra + ')' : ''}`),
    ];
    const text = lines.join('\n');
    try {
      await navigator.clipboard.writeText(text);
      toast('Deep-Dive prompt copied! Paste into Antigravity chat.');
    } catch {
      window.prompt('Copy this Deep-Dive prompt:', text);
    }
  });

  $('btn-clear-queue').addEventListener('click', async () => {
    try {
      await api('/api/queue', { method: 'DELETE' });
      STATE.queue = [];
      updateQueueBar();
      updateKPIs();
      renderDeals();
      renderSignals();
      if (STATE.activeOppId) syncMemoActionBtns();
      toast('Deep-Dive queue cleared.');
    } catch (err) {
      toast(`Clear failed: ${err.message}`, { error: true });
    }
  });

  $('btn-copy-shortlist').addEventListener('click', async () => {
    const starred = STATE.opportunities.filter((o) => ['shortlisted', 'diligence', 'building'].includes(getStage(o)));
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
    const text = lines.join('\n');
    try {
      await navigator.clipboard.writeText(text);
      toast(`Copied ${starred.length} shortlisted deals!`);
    } catch {
      window.prompt('Copy your shortlist:', text);
    }
  });

  $('triage-strip').querySelectorAll('.triage-btn').forEach((b) => {
    b.addEventListener('click', () => {
      F.triage = b.dataset.triage;
      document.querySelectorAll('.triage-btn').forEach((x) => x.classList.toggle('active', x.dataset.triage === F.triage));
      renderDeals();
    });
  });

  $('edge-chips').querySelectorAll('.edge-chip').forEach((c) => {
    c.addEventListener('click', () => {
      F.edge = c.dataset.edge;
      document.querySelectorAll('.edge-chip').forEach((x) => x.classList.toggle('active', x.dataset.edge === F.edge));
      renderDeals();
    });
  });

  $('deal-search').addEventListener('input', (e) => { F.search = e.target.value; renderDeals(); });
  $('geo-filter').addEventListener('change', (e) => { F.geo = e.target.value; renderDeals(); });
  $('built-filter').addEventListener('change', (e) => { F.built = e.target.value; renderDeals(); });
  $('depth-filter').addEventListener('change', (e) => { F.depth = e.target.value; renderDeals(); });
  $('cap-filter').addEventListener('change', (e) => { F.cap = e.target.value; renderDeals(); });
  $('tier-filter').addEventListener('change', (e) => { F.tier = e.target.value; renderDeals(); });
  $('sort-select').addEventListener('change', (e) => { F.sort = e.target.value; renderDeals(); });
  $('sig-search').addEventListener('input', (e) => { SF.search = e.target.value; renderSignals(); });
  $('sig-source').addEventListener('change', (e) => { SF.source = e.target.value; renderSignals(); });
  $('sig-status').addEventListener('change', (e) => { SF.status = e.target.value; renderSignals(); });

  checkAuthAndBoot();
})();
