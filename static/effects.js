/* ==========================================================================
   HARVEST ZERO — Lightweight Editorial Helper (effects.js)
   - Numeric KPI tweening & Editorial Folio Card Reveal
   ========================================================================== */

(function () {
  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function animateViewFolio(viewId) {
    if (prefersReduced()) return;
    const view = document.getElementById(`view-${viewId}`);
    if (!view) return;
    view.querySelectorAll('.linen-card, .blackboard-card').forEach((card, idx) => {
      card.animate(
        [
          { opacity: 0, transform: 'translate3d(0, 10px, 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        {
          duration: 340,
          delay: Math.min(200, idx * 45),
          easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
          fill: 'backwards',
        }
      );
    });
  }

  function tweenNumber(el, targetValue, formatter, duration = 360) {
    if (!el) return;
    const prev = Number(el.dataset.numVal);
    if (prefersReduced() || !Number.isFinite(prev)) {
      el.dataset.numVal = String(targetValue);
      el.textContent = formatter(targetValue);
      return;
    }
    const delta = targetValue - prev;
    if (Math.abs(delta) < 1e-4) {
      el.textContent = formatter(targetValue);
      return;
    }
    if (el._tweenRaf) cancelAnimationFrame(el._tweenRaf);
    const start = performance.now();
    function step(now) {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = formatter(prev + delta * eased);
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

  window.HarvestFX = {
    tweenNumber,
    animateViewFolio,
  };
})();
