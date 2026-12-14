// Map checks, in the browser on the served page: eval(await (await fetch("/docs/kaart/check-map.js")).text())
// Reports, per stop: badge inside its own municipality, the label block inside it and its clearance to both outlines
// (from 1100px), call-link and stop-link heights; overlaps between blocks, badges, town names and shields; sideways scroll.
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
    for (let i = 0; i < 1500; i++) pts.push(toScreen(path.getPointAtLength(i / 1500 * L)));
    outline[k] = pts;
  }
  const distRect = (pts, r) => Math.min(...pts.map(p => {
    const dx = Math.max(r.left - p.x, 0, p.x - r.right), dy = Math.max(r.top - p.y, 0, p.y - r.bottom);
    return Math.hypot(dx, dy);
  }));
  const overlap = (a, b) => !(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top);
  const wide = getComputedStyle(document.querySelector('.stop')).position === 'absolute';
  const out = { vw: innerWidth, vh: innerHeight, scrollW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight,
    mapW: Math.round(box.width), mapBottom: Math.round(box.bottom), noteBottom: Math.round(R(document.querySelector('.map-note')).bottom),
    hubBottom: Math.round(R(document.querySelector('.hub')).bottom), mode: wide ? 'labels on map' : 'labels below' };
  const items = [];
  for (const k of ['deventer', 'vaassen']) {
    const li = document.querySelector('.stop--' + k), badge = li.querySelector('.stop-badge');
    const b = R(badge), c = { x: (b.left + b.right) / 2, y: (b.top + b.bottom) / 2 };
    const inside = region[k].isPointInFill(toSvg(c.x, c.y));
    out[k] = { badgeInOwnRegion: inside, badge: Math.round(b.width) };
    // the parts of the label block (not the badge)
    const parts = [...li.querySelectorAll('.stop-logo, .stop-plate, .stop-street, .stop-call')].map(R);
    const blk = { left: Math.min(...parts.map(r => r.left)), right: Math.max(...parts.map(r => r.right)), top: Math.min(...parts.map(r => r.top)), bottom: Math.max(...parts.map(r => r.bottom)) };
    out[k].block = [Math.round(blk.right - blk.left), Math.round(blk.bottom - blk.top)];
    out[k].callH = Math.round(R(li.querySelector('.stop-call')).height);
    out[k].linkH = Math.round(R(li.querySelector('.stop-link')).height);
    if (wide) {
      // every edge point of the block inside its own region, and the clearance to either outline
      let allIn = true;
      for (let t = 0; t <= 1; t += 0.05) for (const [x, y] of [[blk.left + t * (blk.right - blk.left), blk.top], [blk.left + t * (blk.right - blk.left), blk.bottom], [blk.left, blk.top + t * (blk.bottom - blk.top)], [blk.right, blk.top + t * (blk.bottom - blk.top)]])
        if (!region[k].isPointInFill(toSvg(x, y))) allIn = false;
      out[k].blockInsideOwnRegion = allIn;
      out[k].clearOwnOutline = +distRect(outline[k], blk).toFixed(1);
      out[k].clearOtherOutline = +distRect(outline[k === 'deventer' ? 'vaassen' : 'deventer'], blk).toFixed(1);
      out[k].blockSide = (blk.left + blk.right) / 2 > c.x ? 'right of badge' : 'left of badge';
      out[k].gapBadgeBlock = +Math.max(blk.left - b.right, b.left - blk.right, 0).toFixed(1);
    }
    items.push([k + ' block', blk], [k + ' badge', b]);
  }
  document.querySelectorAll('.map-town, .map-shield').forEach(el => { if (getComputedStyle(el).display !== 'none') items.push([el.textContent, R(el)]); });
  const clashes = [];
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++)
    if (overlap(items[i][1], items[j][1]) && !(items[i][0].split(' ')[0] === items[j][0].split(' ')[0] && !wide)) clashes.push(items[i][0] + ' x ' + items[j][0]);
  // labels must stay inside the map box
  const outside = items.filter(([n, r]) => !/block/.test(n) || wide).filter(([n, r]) => r.left < box.left - 0.5 || r.right > box.right + 0.5 || r.top < box.top - 0.5 || r.bottom > box.bottom + 0.5).map(([n]) => n);
  out.clashes = clashes; out.outsideMap = outside;
  // nearest gap between any two map labels (towns, shields, badges, blocks)
  let minGap = 1e9, pair = '';
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const a = items[i][1], b = items[j][1];
    if (!wide && /block/.test(items[i][0] + items[j][0])) continue;
    const g = Math.max(a.left - b.right, b.left - a.right, a.top - b.bottom, b.top - a.bottom);
    if (g < minGap) { minGap = g; pair = items[i][0] + ' / ' + items[j][0]; }
  }
  out.nearest = [+minGap.toFixed(1), pair];
  st.remove();
  return JSON.stringify(out);
})();
