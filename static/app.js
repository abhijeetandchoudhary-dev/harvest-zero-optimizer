/* ==========================================================================
   HARVEST ZERO — Frontend Controller (app.js)
   - Live Zero-Waste Target Solver (POST /api/optimize)
   - Interactive SVG Waste vs. Shortage Curve with hover crosshair & tooltip
   - Snap-to-Optimal target equilibrium control
   - Benchmark Lab (5-Fold CV leaderboard, Permutation Drivers, Weekly & Split charts)
   - 540-Shift Ledger with live filtering + Markdown / CSV exports
   ========================================================================== */

(function () {
  const state = {
    view: 'optimizer',
    day: 'Monday',
    meal_type: 'Lunch',
    weather: 'Sunny',
    attendance: 460,
    planned_qty: 95.0,
    optimal_prep_kg: null,
    benchmarkLoaded: false,
    ledgerLoaded: false,
    optimizeTimer: null,
    abortCtrl: null,
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function escHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function showTooltip(html, clientX, clientY) {
    const tip = $('#harvest-tooltip');
    if (!tip) return;
    tip.innerHTML = html;
    tip.classList.remove('hidden');
    const pad = 14;
    const rect = tip.getBoundingClientRect();
    let x = clientX + pad;
    let y = clientY - rect.height - 10;
    if (x + rect.width > window.innerWidth - 10) x = clientX - rect.width - pad;
    if (y < 10) y = clientY + 18;
    tip.style.left = `${x}px`;
    tip.style.top = `${y}px`;
  }

  function hideTooltip() {
    const tip = $('#harvest-tooltip');
    if (tip) tip.classList.add('hidden');
  }

  /* ------------------------------------------------------------------
     Navigation & Glide Pill
     ------------------------------------------------------------------ */
  function moveNavGlide() {
    const glide = $('#nav-glide');
    const activeBtn = $('.nav-btn.active');
    if (!glide || !activeBtn) return;
    glide.style.width = `${activeBtn.offsetWidth}px`;
    glide.style.transform = `translateX(${activeBtn.offsetLeft - 3}px)`;
  }

  function switchView(nextView) {
    if (!nextView || state.view === nextView) return;
    state.view = nextView;

    $$('.view').forEach((v) => v.classList.toggle('active', v.id === `view-${nextView}`));
    $$('.nav-btn').forEach((b) => b.classList.toggle('active', b.dataset.view === nextView));
    $$('.m-btn').forEach((b) => b.classList.toggle('active', b.dataset.view === nextView));
    moveNavGlide();
    window.HarvestFX?.animateViewFolio?.(nextView);

    if (nextView === 'benchmark' && !state.benchmarkLoaded) {
      loadBenchmark();
    } else if (nextView === 'ledger' && !state.ledgerLoaded) {
      loadLedger();
    }
  }

  /* ------------------------------------------------------------------
     Theme & FX Toggles
     ------------------------------------------------------------------ */
  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('harvest_theme', theme);
    const btn = $('#btn-theme');
    if (btn) btn.textContent = theme === 'dark' ? '☀' : '☾';
  }

  function initHeaderControls() {
    const saved = localStorage.getItem('harvest_theme');
    if (saved === 'dark' || saved === 'light') applyTheme(saved);

    $('#btn-theme')?.addEventListener('click', (e) => {
      const current = document.documentElement.getAttribute('data-theme') || 'light';
      const next = current === 'dark' ? 'light' : 'dark';
      if (window.HarvestFX?.solarHorizonSwap) {
        window.HarvestFX.solarHorizonSwap(next, e.currentTarget, applyTheme);
      } else {
        applyTheme(next);
      }
    });

    $('#btn-fx')?.addEventListener('click', (e) => {
      if (!window.HarvestFX) return;
      const on = window.HarvestFX.setFxEnabled(!window.HarvestFX.isFxEnabled());
      e.currentTarget.classList.toggle('active', on);
    });

    $$('.nav-btn, .m-btn, .brand-link').forEach((el) => {
      el.addEventListener('click', (e) => {
        if (el.tagName === 'A') e.preventDefault();
        switchView(el.dataset.view || 'optimizer');
      });
    });

    window.addEventListener('resize', moveNavGlide, { passive: true });
    requestAnimationFrame(moveNavGlide);
  }

  /* ------------------------------------------------------------------
     View 1: Zero-Waste Optimizer
     ------------------------------------------------------------------ */
  function updateBadgesAndReadouts() {
    $('#active-service-badge').innerHTML = `${escHtml(state.day)} &bull; ${escHtml(state.meal_type)} &bull; ${escHtml(state.weather)}`;
    $('#bb-shift-title').innerHTML = `${escHtml(state.day)} &bull; ${escHtml(state.meal_type)}`;
    $('#attendance-readout').textContent = `${state.attendance} diners`;
    $('#prep-readout').textContent = `${Number(state.planned_qty).toFixed(1)} kg`;
  }

  function scheduleOptimize(delay = 65) {
    updateBadgesAndReadouts();
    clearTimeout(state.optimizeTimer);
    state.optimizeTimer = setTimeout(runOptimize, delay);
  }

  async function runOptimize() {
    if (state.abortCtrl) state.abortCtrl.abort();
    state.abortCtrl = new AbortController();

    try {
      const res = await fetch('/api/optimize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: state.abortCtrl.signal,
        body: JSON.stringify({
          day: state.day,
          weather: state.weather,
          meal_type: state.meal_type,
          attendance: Number(state.attendance),
          planned_qty: Number(state.planned_qty),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      renderOptimizeResult(data);
    } catch (err) {
      if (err.name === 'AbortError') return;
      console.error('Optimize error:', err);
    }
  }

  function renderOptimizeResult(data) {
    const pred = data.prediction || {};
    const opt = data.optimization || {};
    const tween = window.HarvestFX?.tweenNumber || ((el, v, fmt) => (el.textContent = fmt(v)));

    // Blackboard Menu
    const items = data.menu_items || [];
    $('#bb-item-count').textContent = `${items.length} ITEM${items.length === 1 ? '' : 'S'}`;
    $('#bb-menu-list').innerHTML = items.map((item) => `<li>${escHtml(item)}</li>`).join('');

    // Risk badge
    const riskPill = $('#risk-badge');
    const risk = String(pred.risk || 'LOW').toUpperCase();
    riskPill.className = `risk-pill ${risk}`;
    riskPill.textContent = `${risk} SURPLUS RISK`;

    // KPIs
    tween($('#kpi-waste-kg'), Number(pred.waste_kg || 0), (v) => `${v.toFixed(2)} kg`);
    $('#kpi-waste-pct').textContent = `${Number(pred.waste_pct || 0).toFixed(1)}% of prep batch`;

    state.optimal_prep_kg = Number(opt.optimal_prep_kg || state.planned_qty);
    tween($('#kpi-optimal-kg'), state.optimal_prep_kg, (v) => `${v.toFixed(1)} kg`);
    $('#kpi-savings-note').textContent = `Demand baseline ~${Number(opt.demand_baseline_kg || 0).toFixed(1)} kg`;

    tween($('#kpi-co2-kg'), Number(pred.co2_kg || 0), (v) => `${v.toFixed(1)} kg`);
    $('#kpi-meals-lost').textContent = `~${Number(pred.meals_lost || 0)} meals equivalent`;

    tween($('#kpi-cost-inr'), Number(pred.cost_inr || 0), (v) => `₹${Math.round(v).toLocaleString('en-IN')}`);
    $('#kpi-cv-badge').textContent = `${pred.model_name || 'ML'} (CV R² ${Number(pred.cv_r2 || 0).toFixed(3)})`;

    // Gain bar
    const savedKg = Number(opt.waste_saved_kg || 0);
    const savedCo2 = Number(opt.co2_saved_kg || 0);
    const savedInr = Number(opt.cost_saved_inr || 0);
    const gainEl = $('#opt-gain-line');
    const snapBtn = $('#btn-apply-optimal');

    if (savedKg > 0.15) {
      gainEl.innerHTML = `Dialing prep to <strong>${state.optimal_prep_kg.toFixed(1)} kg</strong> saves <strong>${savedKg.toFixed(2)} kg</strong> food (${savedCo2.toFixed(1)} kg CO₂ &bull; ₹${Math.round(savedInr).toLocaleString('en-IN')}).`;
      snapBtn.disabled = false;
      snapBtn.textContent = `Snap Prep to ${state.optimal_prep_kg.toFixed(1)} kg →`;
    } else {
      gainEl.innerHTML = `Your planned batch (<strong>${Number(state.planned_qty).toFixed(1)} kg</strong>) is calibrated right at the zero-waste equilibrium.`;
      snapBtn.disabled = false;
      snapBtn.textContent = 'At Equilibrium ✓';
    }

    // Directives
    const dirs = data.directives || [];
    $('#directives-list').innerHTML = dirs.map((d) => `<li>${escHtml(d)}</li>`).join('');

    // Curve SVG
    renderOptimizationCurve(opt.curve || [], state.planned_qty, state.optimal_prep_kg);
  }

  function renderOptimizationCurve(curve, currentPrep, optimalPrep) {
    const host = $('#curve-svg-host');
    if (!host || curve.length === 0) return;

    const w = 680;
    const h = 225;
    const pad = { l: 44, r: 22, t: 18, b: 32 };
    const iw = w - pad.l - pad.r;
    const ih = h - pad.t - pad.b;

    const minX = curve[0].prep_kg;
    const maxX = curve[curve.length - 1].prep_kg;
    const maxY = Math.max(
      8,
      ...curve.map((pt) => Math.max(pt.waste_kg, pt.shortage_risk_kg))
    ) * 1.12;

    const xOf = (v) => pad.l + ((v - minX) / Math.max(1e-6, maxX - minX)) * iw;
    const yOf = (v) => pad.t + ih - (v / maxY) * ih;

    const wastePts = curve.map((p) => `${xOf(p.prep_kg).toFixed(1)},${yOf(p.waste_kg).toFixed(1)}`).join(' ');
    const shortPts = curve.map((p) => `${xOf(p.prep_kg).toFixed(1)},${yOf(p.shortage_risk_kg).toFixed(1)}`).join(' ');
    const wasteArea = `${xOf(minX).toFixed(1)},${(pad.t + ih).toFixed(1)} ${wastePts} ${xOf(maxX).toFixed(1)},${(pad.t + ih).toFixed(1)}`;

    const cx = xOf(currentPrep);
    const ox = xOf(optimalPrep);

    const gridYs = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const val = maxY * t;
      const y = yOf(val);
      return `<line x1="${pad.l}" y1="${y.toFixed(1)}" x2="${w - pad.r}" y2="${y.toFixed(1)}" stroke="var(--border-soft)" stroke-dasharray="3 3" />
              <text x="${pad.l - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="var(--ink-subtle)" font-family="var(--font-mono)" font-size="9">${val.toFixed(0)}</text>`;
    }).join('');

    const tickXs = [50, 75, 100, 125, 150].map((v) => {
      const x = xOf(v);
      return `<text x="${x.toFixed(1)}" y="${h - 10}" text-anchor="middle" fill="var(--ink-subtle)" font-family="var(--font-mono)" font-size="9">${v} kg</text>`;
    }).join('');

    host.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="100%" role="img" aria-label="Waste vs Shortage Optimization Curve">
        <defs>
          <linearGradient id="wasteFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="var(--terracotta)" stop-opacity="0.22" />
            <stop offset="100%" stop-color="var(--terracotta)" stop-opacity="0.01" />
          </linearGradient>
        </defs>
        ${gridYs}
        ${tickXs}
        <polygon points="${wasteArea}" fill="url(#wasteFill)" />
        <polyline points="${shortPts}" fill="none" stroke="var(--saffron)" stroke-width="2.2" stroke-dasharray="5 4" />
        <polyline points="${wastePts}" fill="none" stroke="var(--terracotta)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />

        <line x1="${ox.toFixed(1)}" y1="${pad.t}" x2="${ox.toFixed(1)}" y2="${pad.t + ih}" stroke="var(--sage)" stroke-width="2" />
        <rect x="${Math.min(w - 92, ox + 5).toFixed(1)}" y="${pad.t + 2}" width="84" height="18" rx="4" fill="var(--sage)" />
        <text x="${Math.min(w - 50, ox + 47).toFixed(1)}" y="${pad.t + 14}" text-anchor="middle" fill="#fff" font-family="var(--font-mono)" font-size="9" font-weight="600">OPT ${optimalPrep.toFixed(1)} kg</text>

        <line x1="${cx.toFixed(1)}" y1="${pad.t}" x2="${cx.toFixed(1)}" y2="${pad.t + ih}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="2 2" />
        <circle cx="${cx.toFixed(1)}" cy="${pad.t + ih}" r="4" fill="var(--ink)" />

        <line id="curve-hover-line" x1="0" y1="${pad.t}" x2="0" y2="${pad.t + ih}" stroke="var(--ink-subtle)" stroke-width="1" opacity="0" />
        <rect id="curve-hit" x="${pad.l}" y="${pad.t}" width="${iw}" height="${ih}" fill="transparent" style="cursor:crosshair" />
      </svg>
    `;

    const hit = $('#curve-hit');
    const hoverLine = $('#curve-hover-line');
    if (!hit || !hoverLine) return;

    hit.addEventListener('pointermove', (e) => {
      const svg = hit.ownerSVGElement;
      const rect = svg.getBoundingClientRect();
      const svgX = ((e.clientX - rect.left) / rect.width) * w;
      const prepGuess = minX + ((svgX - pad.l) / iw) * (maxX - minX);
      let nearest = curve[0];
      let bestDist = Infinity;
      for (const pt of curve) {
        const d = Math.abs(pt.prep_kg - prepGuess);
        if (d < bestDist) {
          bestDist = d;
          nearest = pt;
        }
      }
      const nx = xOf(nearest.prep_kg);
      hoverLine.setAttribute('x1', nx.toFixed(1));
      hoverLine.setAttribute('x2', nx.toFixed(1));
      hoverLine.setAttribute('opacity', '0.7');
      showTooltip(
        `Prep: <strong>${nearest.prep_kg.toFixed(1)} kg</strong><br/>Waste: ${nearest.waste_kg.toFixed(2)} kg<br/>Shortage Risk: ${nearest.shortage_risk_kg.toFixed(2)} kg`,
        e.clientX,
        e.clientY
      );
    });

    hit.addEventListener('pointerleave', () => {
      hoverLine.setAttribute('opacity', '0');
      hideTooltip();
    });

    hit.addEventListener('click', (e) => {
      const svg = hit.ownerSVGElement;
      const rect = svg.getBoundingClientRect();
      const svgX = ((e.clientX - rect.left) / rect.width) * w;
      const prepGuess = Math.min(150, Math.max(50, Math.round((minX + ((svgX - pad.l) / iw) * (maxX - minX)) * 2) / 2));
      state.planned_qty = prepGuess;
      $('#prep-slider').value = String(prepGuess);
      scheduleOptimize(10);
    });
  }

  function initOptimizerControls() {
    $('#day-chips')?.addEventListener('click', (e) => {
      const chip = e.target.closest('.s-chip[data-day]');
      if (!chip) return;
      $$('.s-chip[data-day]').forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      state.day = chip.dataset.day;
      scheduleOptimize(25);
    });

    $('#meal-chips')?.addEventListener('click', (e) => {
      const chip = e.target.closest('.s-chip[data-meal]');
      if (!chip) return;
      $$('.s-chip[data-meal]').forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      state.meal_type = chip.dataset.meal;
      scheduleOptimize(25);
    });

    $('#weather-chips')?.addEventListener('click', (e) => {
      const chip = e.target.closest('.s-chip[data-weather]');
      if (!chip) return;
      $$('.s-chip[data-weather]').forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      state.weather = chip.dataset.weather;
      scheduleOptimize(25);
    });

    $('#attendance-slider')?.addEventListener('input', (e) => {
      state.attendance = Number(e.target.value);
      scheduleOptimize(55);
    });

    $('#prep-slider')?.addEventListener('input', (e) => {
      state.planned_qty = Number(e.target.value);
      scheduleOptimize(55);
    });

    $('#btn-apply-optimal')?.addEventListener('click', () => {
      if (state.optimal_prep_kg == null) return;
      const snapped = Math.min(150, Math.max(50, Math.round(state.optimal_prep_kg * 2) / 2));
      state.planned_qty = snapped;
      const slider = $('#prep-slider');
      if (slider) slider.value = String(snapped);
      scheduleOptimize(10);
    });
  }

  /* ------------------------------------------------------------------
     View 2: Benchmark Lab
     ------------------------------------------------------------------ */
  async function loadBenchmark() {
    try {
      const res = await fetch('/api/benchmark');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      state.benchmarkLoaded = true;
      renderBenchmark(data);
    } catch (err) {
      console.error('Benchmark load error:', err);
    }
  }

  function renderBenchmark(data) {
    $('#bm-best-tag').textContent = `CHAMPION: ${String(data.best_model || 'ML').toUpperCase()}`;

    const rows = data.leaderboard || [];
    $('#bm-tbody').innerHTML = rows
      .map(
        (r) => `<tr class="${r.is_best ? 'champ' : ''}">
          <td><strong>${escHtml(r.model)}</strong> ${r.is_best ? '★' : ''}</td>
          <td class="num">${Number(r.mae).toFixed(3)}</td>
          <td class="num">${Number(r.rmse).toFixed(3)}</td>
          <td class="num">${Number(r.r2).toFixed(4)}</td>
        </tr>`
      )
      .join('');

    const drivers = data.drivers || [];
    const maxImp = Math.max(1e-6, ...drivers.map((d) => Number(d.importance)));
    $('#bm-drivers').innerHTML = drivers
      .map((d) => {
        const pct = Math.min(100, Math.max(4, (Number(d.importance) / maxImp) * 100));
        return `<div class="driver-row">
          <div class="driver-top"><span>${escHtml(d.feature)}</span><span>${(Number(d.importance) * 100).toFixed(1)}% weight</span></div>
          <div class="driver-bar-bg"><div class="driver-bar-fill" style="width:${pct.toFixed(1)}%"></div></div>
        </div>`;
      })
      .join('');

    renderDayBars(data.by_day || []);

    const weatherHtml = (data.by_weather || [])
      .map(
        (w) => `<div class="mini-stat-row"><span>Weather &bull; ${escHtml(w.label)}</span><strong>${Number(w.waste_kg).toFixed(2)} kg</strong></div>`
      )
      .join('');
    const mealHtml = (data.by_meal || [])
      .map(
        (m) => `<div class="mini-stat-row"><span>Service &bull; ${escHtml(m.label)}</span><strong>${Number(m.waste_kg).toFixed(2)} kg</strong></div>`
      )
      .join('');
    $('#weather-meal-host').innerHTML = `<div>${weatherHtml}</div><div>${mealHtml}</div>`;
  }

  function renderDayBars(byDay) {
    const host = $('#day-bar-host');
    if (!host || byDay.length === 0) return;

    const w = 520;
    const h = 210;
    const pad = { l: 34, r: 16, t: 18, b: 30 };
    const iw = w - pad.l - pad.r;
    const ih = h - pad.t - pad.b;
    const maxV = Math.max(5, ...byDay.map((d) => Number(d.waste_kg))) * 1.15;
    const slotW = iw / byDay.length;
    const barW = Math.min(36, slotW * 0.56);

    const bars = byDay
      .map((d, i) => {
        const val = Number(d.waste_kg);
        const bh = (val / maxV) * ih;
        const x = pad.l + i * slotW + (slotW - barW) / 2;
        const y = pad.t + ih - bh;
        const fill = val === Math.max(...byDay.map((x) => Number(x.waste_kg))) ? 'var(--terracotta)' : 'var(--sage)';
        return `<g class="bar-g" data-label="${escHtml(d.full)}" data-val="${val.toFixed(2)}">
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="4" fill="${fill}" />
          <text x="${(x + barW / 2).toFixed(1)}" y="${(y - 5).toFixed(1)}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="9">${val.toFixed(1)}</text>
          <text x="${(x + barW / 2).toFixed(1)}" y="${h - 10}" text-anchor="middle" fill="var(--ink-subtle)" font-family="var(--font-mono)" font-size="10">${escHtml(d.label)}</text>
        </g>`;
      })
      .join('');

    host.innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="100%" height="100%">
      <line x1="${pad.l}" y1="${pad.t + ih}" x2="${w - pad.r}" y2="${pad.t + ih}" stroke="var(--border)" />
      ${bars}
    </svg>`;

    host.querySelectorAll('.bar-g').forEach((g) => {
      g.addEventListener('pointermove', (e) => {
        showTooltip(`${g.dataset.label}: <strong>${g.dataset.val} kg avg waste</strong>`, e.clientX, e.clientY);
      });
      g.addEventListener('pointerleave', hideTooltip);
    });
  }

  function initBenchmarkExports() {
    $('#btn-dl-md')?.addEventListener('click', () => {
      window.location.href = '/api/export?fmt=md';
    });
    $('#btn-dl-csv')?.addEventListener('click', () => {
      window.location.href = '/api/export?fmt=csv';
    });
  }

  /* ------------------------------------------------------------------
     View 3: Shift Ledger
     ------------------------------------------------------------------ */
  async function loadLedger() {
    const day = $('#filter-day')?.value || 'All';
    const meal = $('#filter-meal')?.value || 'All';
    const weather = $('#filter-weather')?.value || 'All';
    const qs = new URLSearchParams({ day, meal_type: meal, weather, limit: '60' });

    try {
      const res = await fetch(`/api/ledger?${qs.toString()}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      state.ledgerLoaded = true;
      $('#ledger-count-label').textContent = `Showing ${data.rows.length} of ${data.total_matching} matching shifts`;
      $('#ledger-tbody').innerHTML = (data.rows || [])
        .map(
          (r) => `<tr>
            <td>${escHtml(r.date)}</td>
            <td>${escHtml(r.day)}</td>
            <td>${escHtml(r.meal_type)}</td>
            <td>${escHtml(r.menu)}</td>
            <td>${escHtml(r.weather)}</td>
            <td class="num">${Number(r.attendance)}</td>
            <td class="num">${Number(r.cooked_kg).toFixed(1)}</td>
            <td class="num">${Number(r.wasted_kg).toFixed(2)}</td>
            <td class="num">${Number(r.co2_kg).toFixed(1)}</td>
          </tr>`
        )
        .join('');
    } catch (err) {
      console.error('Ledger load error:', err);
    }
  }

  function initLedgerFilters() {
    ['#filter-day', '#filter-meal', '#filter-weather'].forEach((id) => {
      $(id)?.addEventListener('change', loadLedger);
    });
  }

  /* ------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------ */
  function boot() {
    initHeaderControls();
    initOptimizerControls();
    initBenchmarkExports();
    initLedgerFilters();
    scheduleOptimize(0);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
