/* ==========================================================================
   HARVEST ZERO — Botanical Atelier Motion Engine (effects.js)
   - Slow figure-eight meadow spores & swaying leaf silhouettes
   - Solar Horizon / Canopy Veil View Transition (dawn up / dusk down)
   - Pointer-tracked warm ink wash (--hx, --hy) + wax-seal click ripples
   - Editorial folio card unfold on view transitions + numeric KPI tweening
   ========================================================================== */

(function () {
  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let fxEnabled = !prefersReduced();
  let rafId = null;
  let canvas = null;
  let ctx = null;
  let width = 0;
  let height = 0;
  let solarVeil = null;
  const particles = [];
  const pointer = { x: -9999, y: -9999, active: false };

  function seedParticles() {
    particles.length = 0;
    const count = Math.min(26, Math.max(12, Math.floor((window.innerWidth * window.innerHeight) / 62000)));
    for (let i = 0; i < count; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        r: 2.6 + Math.random() * 4.4,
        vy: -0.1 - Math.random() * 0.2,
        phase: Math.random() * Math.PI * 2,
        freq: 0.008 + Math.random() * 0.012,
        swayAmp: 0.28 + Math.random() * 0.45,
        angle: Math.random() * Math.PI * 2,
        alpha: 0.14 + Math.random() * 0.2,
        kind: i % 3 === 0 ? 'terracotta' : i % 5 === 0 ? 'saffron' : 'sage',
      });
    }
  }

  function resizeCanvas() {
    if (!canvas) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = width + 'px';
    canvas.style.height = height + 'px';
    if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (particles.length === 0) seedParticles();
  }

  function getPalette() {
    const dark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
      sage: dark ? '92, 209, 154' : '9, 100, 68',
      terracotta: dark ? '255, 135, 97' : '185, 79, 40',
      saffron: dark ? '255, 190, 92' : '182, 114, 0',
    };
  }

  function drawFrame() {
    if (!fxEnabled || !ctx) {
      rafId = null;
      return;
    }
    ctx.clearRect(0, 0, width, height);
    const pal = getPalette();

    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.phase += p.freq;
      p.x += Math.sin(p.phase) * p.swayAmp;
      p.y += p.vy;
      p.angle = Math.sin(p.phase * 0.7) * 0.55;

      if (pointer.active) {
        const dx = p.x - pointer.x;
        const dy = p.y - pointer.y;
        const dist = Math.hypot(dx, dy);
        if (dist > 0 && dist < 110) {
          const drift = ((110 - dist) / 110) * 0.34;
          p.x += (dx / dist) * drift;
          p.y += (dy / dist) * drift;
        }
      }

      if (p.y < -18) {
        p.y = height + 18;
        p.x = Math.random() * width;
      }
      if (p.x < -18) p.x = width + 18;
      if (p.x > width + 18) p.x = -18;

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.angle);
      ctx.fillStyle = `rgba(${pal[p.kind]}, ${p.alpha})`;
      ctx.beginPath();
      ctx.moveTo(-p.r * 1.4, 0);
      ctx.quadraticCurveTo(0, -p.r * 0.95, p.r * 1.4, 0);
      ctx.quadraticCurveTo(0, p.r * 0.95, -p.r * 1.4, 0);
      ctx.fill();
      ctx.restore();
    }

    rafId = requestAnimationFrame(drawFrame);
  }

  function startCanvas() {
    if (!canvas || prefersReduced()) return;
    if (!rafId && fxEnabled) rafId = requestAnimationFrame(drawFrame);
  }

  function stopCanvas() {
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
    if (ctx) ctx.clearRect(0, 0, width, height);
  }

  function ensureSolarVeil() {
    if (solarVeil) return solarVeil;
    solarVeil = document.createElement('div');
    solarVeil.className = 'harvest-solar-veil';
    solarVeil.setAttribute('aria-hidden', 'true');
    document.body.appendChild(solarVeil);
    return solarVeil;
  }

  /**
   * Solar Dawn / Canopy Dusk Horizon Veil Transition
   * Light mode blooms warmly up from the lower horizon; dark mode settles gently down from the canopy.
   */
  function solarHorizonSwap(nextTheme, originEl, applyFn) {
    if (originEl && !prefersReduced()) {
      originEl.animate(
        [
          { transform: 'scale(1) rotate(0deg)' },
          { transform: 'scale(1.24) rotate(-22deg)' },
          { transform: 'scale(0.95) rotate(8deg)' },
          { transform: 'scale(1) rotate(0deg)' },
        ],
        { duration: 520, easing: 'cubic-bezier(0.34, 1.45, 0.64, 1)' }
      );
    }

    if (!document.startViewTransition || !fxEnabled || prefersReduced()) {
      applyFn(nextTheme);
      return;
    }

    const toLight = nextTheme === 'light';
    const veil = ensureSolarVeil();
    veil.style.background = toLight
      ? 'radial-gradient(ellipse at 50% 95%, rgba(182, 114, 0, 0.24), rgba(9, 100, 68, 0.08) 55%, transparent 78%)'
      : 'radial-gradient(ellipse at 50% 5%, rgba(10, 21, 16, 0.42), rgba(92, 209, 154, 0.08) 60%, transparent 80%)';
    veil.animate([{ opacity: 0 }, { opacity: 1, offset: 0.32 }, { opacity: 0 }], {
      duration: 650,
      easing: 'ease-in-out',
    });

    const startClip = toLight
      ? 'ellipse(145% 0% at 50% 108%)'
      : 'ellipse(145% 0% at 50% -8%)';
    const endClip = toLight
      ? 'ellipse(145% 135% at 50% 50%)'
      : 'ellipse(145% 135% at 50% 50%)';

    const transition = document.startViewTransition(() => applyFn(nextTheme));
    transition.ready
      .then(() => {
        document.documentElement.animate(
          { clipPath: [startClip, endClip] },
          {
            duration: 620,
            easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
            pseudoElement: '::view-transition-new(root)',
          }
        );
      })
      .catch(() => {});
  }

  function animateViewFolio(viewId) {
    if (!fxEnabled || prefersReduced()) return;
    const view = document.getElementById(`view-${viewId}`);
    if (!view) return;
    const items = view.querySelectorAll('.linen-card, .blackboard-card');
    items.forEach((card, idx) => {
      card.animate(
        [
          { opacity: 0, transform: 'translate3d(0, 14px, 0)', clipPath: 'inset(0 0 18% 0 round 14px)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)', clipPath: 'inset(0 0 0% 0 round 14px)' },
        ],
        {
          duration: 460,
          delay: Math.min(240, idx * 55),
          easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
          fill: 'backwards',
        }
      );
    });
  }

  function initGlowTiltAndInkControls() {
    const glow = document.getElementById('botanical-glow');
    const interactiveSel = '.s-chip, .btn-sage, .btn-outline, .icon-btn, .nav-btn';

    window.addEventListener(
      'pointermove',
      (e) => {
        pointer.x = e.clientX;
        pointer.y = e.clientY;
        pointer.active = true;
        if (glow && fxEnabled && !prefersReduced()) {
          glow.style.opacity = '1';
          glow.style.transform = `translate3d(${e.clientX - 230}px, ${e.clientY - 230}px, 0)`;
        }

        const ctrl = e.target.closest(interactiveSel);
        if (ctrl && fxEnabled && !prefersReduced()) {
          const r = ctrl.getBoundingClientRect();
          const hx = (((e.clientX - r.left) / Math.max(1, r.width)) * 100).toFixed(1);
          const hy = (((e.clientY - r.top) / Math.max(1, r.height)) * 100).toFixed(1);
          ctrl.style.setProperty('--hx', `${hx}%`);
          ctrl.style.setProperty('--hy', `${hy}%`);
        }
      },
      { passive: true }
    );

    window.addEventListener(
      'pointerleave',
      () => {
        pointer.active = false;
        if (glow) glow.style.opacity = '0';
      },
      { passive: true }
    );

    document.querySelectorAll('.tilt-card').forEach((card) => {
      card.addEventListener('pointermove', (e) => {
        if (!fxEnabled || prefersReduced()) return;
        const rect = card.getBoundingClientRect();
        const nx = (e.clientX - rect.left) / rect.width - 0.5;
        const ny = (e.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = `perspective(900px) rotateX(${(-ny * 3.5).toFixed(2)}deg) rotateY(${(nx * 4.5).toFixed(2)}deg)`;
      });
      card.addEventListener('pointerleave', () => {
        card.style.transform = '';
      });
    });

    document.addEventListener('click', (e) => {
      const btn = e.target.closest(interactiveSel);
      if (!btn || !fxEnabled || prefersReduced()) return;

      const rect = btn.getBoundingClientRect();
      const ink = document.createElement('span');
      ink.className = 'harvest-ink-ripple';
      ink.style.left = `${e.clientX - rect.left}px`;
      ink.style.top = `${e.clientY - rect.top}px`;
      btn.appendChild(ink);
      ink.addEventListener('animationend', () => ink.remove(), { once: true });

      btn.animate(
        [
          { transform: 'translateY(-1px) scale(1)' },
          { transform: 'translateY(1px) scale(0.94)' },
          { transform: 'translateY(-2px) scale(1.03)' },
          { transform: 'translateY(0) scale(1)' },
        ],
        { duration: 300, easing: 'cubic-bezier(0.34, 1.45, 0.64, 1)' }
      );
    });
  }

  function tweenNumber(el, targetValue, formatter, duration = 420) {
    if (!el) return;
    const prev = Number(el.dataset.numVal);
    if (!fxEnabled || prefersReduced() || !Number.isFinite(prev)) {
      el.dataset.numVal = String(targetValue);
      el.textContent = formatter(targetValue);
      return;
    }
    const startVal = prev;
    const delta = targetValue - startVal;
    if (Math.abs(delta) < 1e-4) {
      el.textContent = formatter(targetValue);
      return;
    }
    if (el._tweenRaf) cancelAnimationFrame(el._tweenRaf);
    const start = performance.now();
    function step(now) {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      const val = startVal + delta * eased;
      el.textContent = formatter(val);
      if (t < 1) {
        el._tweenRaf = requestAnimationFrame(step);
      } else {
        el.dataset.numVal = String(targetValue);
        el.textContent = formatter(targetValue);
        el._tweenRaf = null;
      }
    }
    el._tweenRaf = requestAnimationFrame(step);
  }

  function setFxEnabled(next) {
    fxEnabled = Boolean(next) && !prefersReduced();
    if (fxEnabled) {
      startCanvas();
    } else {
      stopCanvas();
      const glow = document.getElementById('botanical-glow');
      if (glow) glow.style.opacity = '0';
    }
    return fxEnabled;
  }

  function init() {
    canvas = document.getElementById('botanical-canvas');
    if (canvas) {
      ctx = canvas.getContext('2d');
      resizeCanvas();
      window.addEventListener('resize', resizeCanvas, { passive: true });
      if (fxEnabled) startCanvas();
    }
    initGlowTiltAndInkControls();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.HarvestFX = {
    tweenNumber,
    solarHorizonSwap,
    animateViewFolio,
    setFxEnabled,
    isFxEnabled: () => fxEnabled,
  };
})();
