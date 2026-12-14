// Car checks, run in the browser right after loading the page: eval(await (await fetch("/docs/kaart/check-car.js")).text())
// Samples every frame of the drive: the car's box against every label, logo, phone link, town name and shield
// (which must never be under or over the car), the biggest step between two frames, how far the wheels are from the road,
// and at the end the parked spot (gap to the badge, nearest label), sideways scroll and the time line.
(async () => {
  const map = document.querySelector('.map'), box = map.querySelector('.map-box'), car = map.querySelector('.map-car');
  const svgEl = car.querySelector('svg'), route = map.querySelector('.map-route');
  const t0 = performance.now(), rows = [];
  const R = el => el.getBoundingClientRect();
  const names = el => el.className.baseVal ?? el.className;
  const others = [...map.querySelectorAll('.stop-link, .stop-call, .map-town, .map-shield')].filter(e => R(e).width > 0);
  let lastSgn = 1; const flips = []; let prev = null, maxStep = 0, maxStepAt = 0, worst = { d: Infinity }, worstStop = { d: Infinity }, start = null, end = null, maxRoad = 0;
  const vb = route.ownerSVGElement.viewBox.baseVal.width;
  await new Promise(res => {
    function tick() {
      const t = Math.round(performance.now() - t0), op = parseFloat(car.style.opacity || '1');
      const m = car.style.transform.match(/translate\(([-\d.]+)px, ([-\d.]+)px\)/);
      const sc = car.style.transform.match(/scale\(([-\d.]+)/); const sgn = sc ? Math.sign(+sc[1]) : 1;
      if (sc && sgn !== lastSgn && op > 0.05) { flips.push(t); lastSgn = sgn; }
      if (m && op > 0.05) {
        if (start === null) start = t;
        const px = +m[1] + car.offsetWidth * 0.5, py = +m[2] + car.offsetHeight * 0.94;     // the pivot, in box px
        if (prev) { const s = Math.hypot(px - prev[0], py - prev[1]); if (s > maxStep) { maxStep = s; maxStepAt = t; } }
        prev = [px, py];
        // distance of the pivot to the road
        const k = box.clientWidth / vb; let best = rows.push(0) % 4 ? 0 : Infinity;
        if (best) for (let l = 0; l <= route.getTotalLength(); l += 3) { const q = route.getPointAtLength(l); best = Math.min(best, Math.hypot(q.x * k - px, q.y * k - py)); }
        maxRoad = Math.max(maxRoad, best);
        const c = R(svgEl);
        for (const o of others) {
          const r = R(o);
          const dx = Math.max(r.left - c.right, 0, c.left - r.right), dy = Math.max(r.top - c.bottom, 0, c.top - r.bottom);
          const d = (dx > 0 || dy > 0) ? Math.hypot(dx, dy) : -1;
          if (d < worst.d) worst = { d: Math.round(d * 10) / 10, t, what: names(o) + ' ' + o.textContent.trim().slice(0, 14) };
          if (/stop-/.test(names(o)) && d < worstStop.d) worstStop = { d: Math.round(d * 10) / 10, t, what: names(o) + ' ' + o.textContent.trim().slice(0, 14) };
        }
      }
      if (map.classList.contains('map--parked') && end === null) end = t;
      if ((end !== null && t > end + 600) || t > 9000) res(); else requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
  const c = R(svgEl), b = R(map.querySelector('.stop--deventer .stop-badge'));
  const bc = [(b.left + b.right) / 2, (b.top + b.bottom) / 2], r = b.width / 2;
  const dx = Math.max(c.left - bc[0], 0, bc[0] - c.right), dy = Math.max(c.top - bc[1], 0, bc[1] - c.bottom);
  let near = { d: Infinity };
  for (const o of others) { const q = R(o); const ex = Math.max(q.left - c.right, 0, c.left - q.right), ey = Math.max(q.top - c.bottom, 0, c.top - q.bottom); const d = Math.hypot(ex, ey); if (d < near.d) near = { d: Math.round(d * 10) / 10, what: names(o) + ' ' + o.textContent.trim().slice(0, 14) }; }
  const mb = R(box);
  return JSON.stringify({ vw: innerWidth, scrollW: document.documentElement.scrollWidth, carW: car.offsetWidth,
    driveFrom: start, parkedAt: end, turnsAt: flips, restFacing: map.querySelector('.map-car-turn').style.transform || 'right', maxStepPx: Math.round(maxStep * 10) / 10, maxStepAt, wheelsOffRoadPx: Math.round(maxRoad * 10) / 10,
    closestWhileDriving: worst, closestStopLabelWhileDriving: worstStop, parked: { box: [c.left, c.top, c.right, c.bottom].map(Math.round), gapToBadge: Math.round((Math.hypot(dx, dy) - r) * 10) / 10,
    nearest: near, insideMap: c.left >= mb.left && c.right <= mb.right && c.top >= mb.top && c.bottom <= mb.bottom } });
})()
