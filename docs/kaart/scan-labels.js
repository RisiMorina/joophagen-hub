// Label placement scan: eval(await (await fetch("/docs/kaart/scan-labels.js")).text()) at a width from 1100px.
// From 1100px each stop's label block stands beside the map (Vaassen left, Deventer right), level with its badge.
// For each stop and --dy from -170 to -20px: the room (px) above and below the block within the map's height
// (top/bottom), and "|" when the badge centre is level with the block. X = the block hangs past the map's top or
// bottom. Pick --dy in css/hub.css where both stops are level with their badge and keep room at 1100 and 1440px.
(() => {
  const st = document.createElement('style'); st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}'; document.head.append(st);
  const R = el => el.getBoundingClientRect();
  const box = R(document.querySelector('.map-svg'));
  const res = { map: [Math.round(box.width), Math.round(box.height)] };
  for (const k of ['deventer', 'vaassen']) {
    const li = document.querySelector('.stop--' + k), row = [];
    if (getComputedStyle(li).position !== 'absolute') { res[k] = 'labels are below the map at this width'; continue; }
    for (let dy = -170; dy <= -20; dy += 10) {
      li.style.setProperty('--dy', dy + 'px');
      const parts = [...li.querySelectorAll('.stop-logo, .stop-plate, .stop-street, .stop-call')].map(R);
      const top = Math.min(...parts.map(r => r.top)), bottom = Math.max(...parts.map(r => r.bottom));
      const b = R(li.querySelector('.stop-badge')), cy = (b.top + b.bottom) / 2;
      const up = top - box.top, down = box.bottom - bottom;
      row.push(dy + ':' + (up < 0 || down < 0 ? 'X' : Math.round(up) + '/' + Math.round(down)) + (top <= cy && cy <= bottom ? '|' : ''));
    }
    li.style.removeProperty('--dy');
    res[k] = row.join(' ');
  }
  st.remove();
  return JSON.stringify(res);
})();
