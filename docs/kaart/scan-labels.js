// Label placement scan: eval(await (await fetch("/docs/kaart/scan-labels.js")).text()) at a width from 1100px.
// For each stop, the clearance (px) between its label block and its own outline for --dy from -170 to -20px; X = crosses.
// Pick --dy in css/hub.css where the smallest width (1100px) still has room, and check the widest (1440px) too.
(() => {
  const st = document.createElement('style'); st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}'; document.head.append(st);
  const R = el => el.getBoundingClientRect();
  const svg = document.querySelector('.map-svg'), box = R(svg), vb = svg.viewBox.baseVal;
  const res = {};
  for (const [k, cls] of [['deventer', '.region--deventer'], ['vaassen', '.region--epe']]) {
    const path = svg.querySelector(cls), L = path.getTotalLength(), pts = [];
    for (let i = 0; i < 1500; i++) { const p = path.getPointAtLength(i / 1500 * L); pts.push({ x: box.left + p.x / vb.width * box.width, y: box.top + p.y / vb.height * box.height }); }
    const toSvg = (x, y) => { const p = svg.createSVGPoint(); p.x = (x - box.left) / box.width * vb.width; p.y = (y - box.top) / box.height * vb.height; return p; };
    const li = document.querySelector('.stop--' + k), row = [];
    for (let dy = -170; dy <= -20; dy += 6) {
      li.style.setProperty('--dy', dy + 'px');
      const parts = [...li.querySelectorAll('.stop-logo, .stop-plate, .stop-street, .stop-call')].map(R);
      const b = { left: Math.min(...parts.map(r => r.left)), right: Math.max(...parts.map(r => r.right)), top: Math.min(...parts.map(r => r.top)), bottom: Math.max(...parts.map(r => r.bottom)) };
      let inside = true;
      for (let t = 0; t <= 1; t += 0.05) for (const [x, y] of [[b.left + t * (b.right - b.left), b.top], [b.left + t * (b.right - b.left), b.bottom], [b.left, b.top + t * (b.bottom - b.top)], [b.right, b.top + t * (b.bottom - b.top)]]) if (!path.isPointInFill(toSvg(x, y))) inside = false;
      const d = Math.min(...pts.map(p => Math.hypot(Math.max(b.left - p.x, 0, p.x - b.right), Math.max(b.top - p.y, 0, p.y - b.bottom))));
      row.push(dy + ':' + (inside ? d.toFixed(0) : 'X'));
    }
    li.style.removeProperty('--dy');
    res[k] = row.join(' ');
  }
  st.remove();
  return JSON.stringify(res);
})();
