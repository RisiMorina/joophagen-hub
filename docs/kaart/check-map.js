// Map checks, in the browser on the served page: eval(await (await fetch("/docs/kaart/check-map.js")).text())
// Reports: each badge inside its own area (Deventer's lesson area, gemeente Epe); the label blocks (from 1100px beside
// the map, level with their badge; below that under the map); call-link and stop-link heights; overlaps between
// badges, place dots and names, town names and shields; names that cross an outline; labels outside the map;
// the nearest gap between two of them; sideways scroll and where the footer starts.
// Animations are switched off first so every box is at rest.
(() => {
  let st = document.getElementById('measure-noanim');
  if (!st) { st = document.createElement('style'); st.id = 'measure-noanim'; st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}'; document.head.append(st); }
  const R = el => el.getBoundingClientRect();
  const svg = document.querySelector('.map-svg');
  const box = R(svg);
  const vb = svg.viewBox.baseVal;
  const toScreen = p => ({ x: box.left + p.x / vb.width * box.width, y: box.top + p.y / vb.height * box.height });
  const toSvg = (x, y) => { const p = svg.createSVGPoint(); p.x = (x - box.left) / box.width * vb.width; p.y = (y - box.top) / box.height * vb.height; return p; };
  const region = { deventer: svg.querySelector('.region--deventer'), vaassen: svg.querySelector('.region--epe') };
  const outline = {};
  for (const k in region) {
    const path = region[k], L = path.getTotalLength(), pts = [];
    for (let i = 0; i < 3000; i++) pts.push(toScreen(path.getPointAtLength(i / 3000 * L)));
    outline[k] = pts;
  }
  const overlap = (a, b) => !(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top);
  const wide = getComputedStyle(document.querySelector('.stop')).position === 'absolute';
  const footer = document.querySelector('.site-footer, footer');
  const out = { vw: innerWidth, vh: innerHeight, scrollW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight,
    mapW: Math.round(box.width), mapH: Math.round(box.height), mapTop: Math.round(box.top), mapBottom: Math.round(box.bottom),
    noteBottom: Math.round(R(document.querySelector('.map-note')).bottom), footerTop: footer ? Math.round(R(footer).top) : null,
    mode: wide ? 'labels beside the map' : 'labels below the map' };
  const items = [];
  for (const k of ['deventer', 'vaassen']) {
    const li = document.querySelector('.stop--' + k), badge = li.querySelector('.stop-badge');
    const b = R(badge), c = { x: (b.left + b.right) / 2, y: (b.top + b.bottom) / 2 };
    out[k] = { badgeInOwnArea: region[k].isPointInFill(toSvg(c.x, c.y)), badge: Math.round(b.width) };
    const parts = [...li.querySelectorAll('.stop-logo, .stop-plate, .stop-street, .stop-call')].map(R);
    const blk = { left: Math.min(...parts.map(r => r.left)), right: Math.max(...parts.map(r => r.right)), top: Math.min(...parts.map(r => r.top)), bottom: Math.max(...parts.map(r => r.bottom)) };
    out[k].block = [Math.round(blk.right - blk.left), Math.round(blk.bottom - blk.top)];
    out[k].callH = Math.round(R(li.querySelector('.stop-call')).height);
    out[k].linkH = Math.round(R(li.querySelector('.stop-link')).height);
    if (wide) {
      // beside the map on its own side, level with its badge, inside the window
      out[k].side = blk.left >= box.right ? 'right of the map' : blk.right <= box.left ? 'left of the map' : 'ON THE MAP';
      out[k].gapToMap = Math.round(Math.max(blk.left - box.right, box.left - blk.right));
      out[k].levelWithBadge = blk.top <= c.y && c.y <= blk.bottom;
      out[k].insideWindow = blk.left >= 0 && blk.right <= document.documentElement.clientWidth;
    }
    items.push([k + ' badge', b]);
    if (!wide) items.push([k + ' block', blk]);
  }
  document.querySelectorAll('.map-town, .map-shield').forEach(el => {
    if (getComputedStyle(el).display === 'none') return;
    const name = el.querySelector('.map-town-name');
    const shown = name && getComputedStyle(name).display !== 'none';
    items.push([(el.textContent.trim() || 'dot') + (el.classList.contains('map-town--les') && !shown ? ' (dot)' : ''), R(el)]);
  });
  const clashes = [];
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++)
    if (overlap(items[i][1], items[j][1]) && !(items[i][0].split(' ')[0] === items[j][0].split(' ')[0])) clashes.push(items[i][0] + ' x ' + items[j][0]);
  out.clashes = clashes;
  // names that an outline runs through (the dot alone may sit near one)
  out.namesOnOutline = [];
  document.querySelectorAll('.map-town').forEach(el => {
    const n = el.querySelector('.map-town-name') || (el.classList.contains('map-town--les') ? null : el);
    if (!n || getComputedStyle(n).display === 'none' || getComputedStyle(el).display === 'none') return;
    const r = R(n);
    for (const k in outline) if (outline[k].some(p => p.x > r.left - 1 && p.x < r.right + 1 && p.y > r.top - 1 && p.y < r.bottom + 1)) out.namesOnOutline.push(n.textContent.trim() + ' / ' + k);
  });
  out.outsideMap = items.filter(([n]) => !/block/.test(n)).filter(([n, r]) => r.left < box.left - 0.5 || r.right > box.right + 0.5 || r.top < box.top - 0.5 || r.bottom > box.bottom + 0.5).map(([n]) => n);
  let minGap = 1e9, pair = '';
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    if (/block/.test(items[i][0] + items[j][0])) continue;
    const a = items[i][1], b = items[j][1];
    const g = Math.max(a.left - b.right, b.left - a.right, a.top - b.bottom, b.top - a.bottom);
    if (g < minGap) { minGap = g; pair = items[i][0] + ' / ' + items[j][0]; }
  }
  out.nearest = [+minGap.toFixed(1), pair];
  out.names = items.filter(([n]) => !/badge|block|dot/.test(n)).length;
  st.remove();
  return JSON.stringify(out);
})();
