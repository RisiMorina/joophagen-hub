// The car on the hub map (index.html). The little car of the Deventer hero (the CAR drawing of js/hero-intro.js in the
// joophagen-website repo, copied with its colours) drives the real road from the Vaassen school to the Deventer school once,
// right after the map's own CSS entrance (about 1.8s): 3.5s with a smooth ease-in-out, the dotted route appearing behind it
// (the dots and their white edge, both behind a mask copy of the route that is uncovered up to the car). Then it parks next to the Deventer badge and stays there.
// Pointing at a stop (hover or keyboard focus) turns the parked car to face that stop; it never drives again.
// Why a script and not CSS offset-path: the map scales with the page while the car keeps its size in px, the car must
// stop a few px short of the badge at every width, and it must not stand on its nose or on its roof: like on the Deventer
// hero it tilts 25 degrees at most and turns round (a short flip) when the road heads back west.
// Reduced motion: the route is shown whole and the car is parked from the start. Without this script: no car, and the
// route shows after the entrance (css). The road comes from OpenStreetMap through OSRM, see docs/kaart/fetch.py.
(function () {
  var map = document.querySelector('.map');
  var box = map && map.querySelector('.map-box');
  var svg = box && box.querySelector('.map-svg');
  var route = svg && svg.querySelector('.map-route');
  var edge = svg && svg.querySelector('.map-route-edge');
  var reveal = svg && svg.querySelector('.map-route-mask');
  var car = box && box.querySelector('.map-car');
  var turn = car && car.querySelector('.map-car-turn');
  var stops = map && { deventer: map.querySelector('.stop--deventer'), vaassen: map.querySelector('.stop--vaassen') };
  if (!route || !edge || !reveal || !car || !turn || !stops.deventer || !stops.vaassen || !route.getTotalLength || !window.requestAnimationFrame) return;

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var VBW = svg.viewBox.baseVal.width;
  var total = route.getTotalLength();       // the road, in svg units (20 m each)
  var DRIVE = 3500;                         // ms from Vaassen to the parking spot
  var FADE = 300;                           // ms: the car fades in while it is still under the Vaassen badge
  var FLIP = 280;                           // ms to turn round
  var TILT = 25 * Math.PI / 180;            // the most the car tilts, up or down (as on the Deventer hero)
  var GAP = 4;                              // px between the parked car and the Deventer badge
  var CLEAR = 8;                            // px between the parked car and any label, logo, phone link, town name or shield
  var state = 'wait';                       // wait, drive, parked
  var lStop = total;                        // where the car parks, along the road (svg units)
  var face = 1;                             // 1: the car faces right (east), -1: left
  var turns = [];                           // where along the road the car turns round (svg units), see planTurns()
  var face0 = 1;                            // the way it faces at the start
  var flip = null;                          // a turn in progress: { from, to, t0 }

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function ease(p) { return 0.5 - 0.5 * Math.cos(Math.PI * p); }                     // sine in-out
  function smooth(p) { p = clamp(p, 0, 1); return p * p * (3 - 2 * p); }
  function k() { return box.clientWidth / VBW; }                                     // px per svg unit
  function at(l, kk) { var p = route.getPointAtLength(clamp(l, 0, total)); return [p.x * kk, p.y * kk]; }
  function norm(a) { while (a > Math.PI) a -= 2 * Math.PI; while (a <= -Math.PI) a += 2 * Math.PI; return a; }
  function tiltFor(f, a) { return clamp(f === 1 ? a : norm(a - Math.PI), -TILT, TILT); }   // a: the heading (screen, y down)

  function badgeOf(key) {                   // the badge centre (= the address) and radius, in px of the map box
    var cs = window.getComputedStyle(stops[key]);
    var b = stops[key].querySelector('.stop-badge');
    return { x: parseFloat(cs.getPropertyValue('--bx')) / 100 * box.clientWidth,
             y: parseFloat(cs.getPropertyValue('--by')) / 100 * box.clientHeight,
             r: (b ? b.offsetWidth : 0) / 2 };
  }

  function keepClear() {                    // what the parked car may not touch, in px of the map box
    var o = box.getBoundingClientRect();
    return Array.prototype.map.call(map.querySelectorAll('.stop-link, .stop-call, .map-town, .map-shield'), function (el) {
      var r = el.getBoundingClientRect();
      return [r.left - o.left - CLEAR, r.top - o.top - CLEAR, r.right - o.left + CLEAR, r.bottom - o.top + CLEAR];
    }).filter(function (r) { return r[2] - r[0] > 2 * CLEAR; });   // left out: anything not shown (display none)
  }

  // Where to park: the last point of the road where the level car (its pivot on the road) stays GAP px clear of the
  // Deventer badge and CLEAR px clear of every label: from the end of the road back towards Vaassen, the first spot that fits.
  function findStop() {
    var kk = k(), w = car.offsetWidth, h = car.offsetHeight, c = badgeOf('deventer'), step = 1 / kk, l, p, dx, dy, x0, y0, x1, y1;
    var no = keepClear();
    function free(r) { return x1 <= r[0] || x0 >= r[2] || y1 <= r[1] || y0 >= r[3]; }
    for (l = total; l > 0; l -= step) {
      p = at(l, kk);
      x0 = p[0] - w / 2; x1 = p[0] + w / 2; y0 = p[1] - h * 0.94; y1 = p[1] + h * 0.06;
      dx = Math.max(x0 - c.x, 0, c.x - x1);
      dy = Math.max(y0 - c.y, 0, c.y - y1);
      if (Math.sqrt(dx * dx + dy * dy) >= c.r + GAP && no.every(free)) break;
    }
    lStop = Math.max(0, l);
  }

  function heading(l, kk) {                 // the car's direction: along the chord between its wheels (as on the Deventer hero)
    var half = car.offsetWidth * 0.268 / kk;   // half the wheelbase (60 of the drawing's 112 units), in svg units
    var a = at(l - half, kk), b = at(l + half, kk);
    return Math.atan2(b[1] - a[1], b[0] - a[0]);
  }

  // The car turns round where the road heads clearly west (more than 30 degrees past north or south) and back where it heads
  // clearly east again. Planned once along the road, so every drive is the same; two turns close together are dropped.
  function planTurns() {
    var kk = k(), step = 0.5 / kk, f, l, a, out = [];
    face0 = f = Math.abs(heading(0, kk)) > 2 * Math.PI / 3 ? -1 : 1;
    for (l = 0; l <= lStop; l += step) {
      a = Math.abs(heading(l, kk));
      if ((f === 1 && a > 2 * Math.PI / 3) || (f === -1 && a < Math.PI / 3)) { f = -f; out.push(l); }
    }
    var min = car.offsetWidth * 2 / kk;     // two car lengths
    for (var i = 0; i < out.length - 1; i++) if (out[i + 1] - out[i] < min) { out.splice(i, 2); i--; }
    turns = out;
  }
  function faceAt(l) { var f = face0; for (var i = 0; i < turns.length && turns[i] <= l; i++) f = -f; return f; }

  function place(x, y, rot, sx) {           // the pivot of the car on (x, y)
    var ox = car.offsetWidth * 0.5, oy = car.offsetHeight * 0.94;
    car.style.transform = 'translate(' + (x - ox).toFixed(2) + 'px,' + (y - oy).toFixed(2) + 'px) rotate(' + rot.toFixed(4) + 'rad) scale(' + sx.toFixed(3) + ',1)';
  }

  function frame(l, now) {                  // the car on the road at distance l
    var kk = k(), m = at(l, kk), head = heading(l, kk), f = faceAt(l);
    if (f !== face) { flip = { from: face, to: f, t0: now }; face = f; }   // turning round takes FLIP ms
    var rot = tiltFor(face, head), sx = face;
    if (flip) {
      var s = smooth((now - flip.t0) / FLIP);
      rot = tiltFor(flip.from, head) * (1 - s) + rot * s;
      sx = flip.from + (flip.to - flip.from) * s;
      if (s >= 1) flip = null;
    }
    var lb = car.offsetWidth * 1.5 / kk;    // the last car length and a half before the spot: the car levels out
    rot *= 1 - smooth((l - (lStop - lb)) / lb);
    place(m[0], m[1], rot, sx);
    reveal.style.strokeDashoffset = (1 - l / total).toFixed(5);
  }

  function park() {
    state = 'parked';
    flip = null;
    var p = at(lStop, k());
    place(p[0], p[1], 0, 1);                // the outer car: level, facing right ...
    turn.style.transform = face === -1 ? 'scale(-1,1)' : '';   // ... the way it faces is the turn's resting state
    turn.dataset.rest = turn.style.transform;
    car.style.opacity = '';
    route.removeAttribute('mask');
    edge.removeAttribute('mask');
    void turn.offsetWidth;                  // no transition for this switch
    map.classList.add('map--parked');
  }

  function lookAt(key) {                    // turn the parked car to face a stop, or back to rest (key null)
    if (state !== 'parked') return;
    if (!key) { turn.style.transform = turn.dataset.rest || ''; return; }
    var kk = k(), p = at(lStop, kk), c = badgeOf(key);
    var vx = c.x - p[0], vy = c.y - (p[1] - car.offsetHeight * 0.44);   // from the middle of the car
    var f = Math.abs(vx) < Math.abs(vy) * 0.58 ? face : (vx < 0 ? -1 : 1);   // nearly straight up or down: it only looks up or down
    var rot = tiltFor(f, Math.atan2(vy, vx));
    turn.style.transform = 'rotate(' + rot.toFixed(4) + 'rad) scale(' + f + ',1)';
  }

  function drive() {
    if (state !== 'wait') return;
    state = 'drive';
    findStop();
    planTurns();
    face = face0;
    var t0 = null;
    function tick(now) {
      if (t0 === null) t0 = now;
      var t = now - t0, p = clamp(t / DRIVE, 0, 1);
      car.style.opacity = clamp(t / FADE, 0, 1).toFixed(3);
      frame(ease(p) * lStop, now);
      if (p < 1 || flip) window.requestAnimationFrame(tick);
      else park();
    }
    window.requestAnimationFrame(tick);
  }

  function afterIntro(cb) {                 // wait for the map's own CSS entrance (badges and labels), at most 2.6s
    var called = false, list = null;
    function go() { if (!called) { called = true; cb(); } }
    window.setTimeout(go, 2600);
    try { list = map.getAnimations({ subtree: true }); } catch (e) { list = null; }
    if (!list) { window.setTimeout(go, 1800); return; }
    list = list.filter(function (a) { return a.animationName && a.playState !== 'finished'; });
    var n = list.length;
    if (!n) { go(); return; }
    list.forEach(function (a) { a.finished.then(function () { if (--n === 0) go(); }, function () { if (--n === 0) go(); }); });
  }

  // Start: the car under the Vaassen badge, invisible; the route hidden behind its mask.
  car.hidden = false;
  if (reduce) { findStop(); planTurns(); face = faceAt(lStop); park(); }
  else {
    route.setAttribute('mask', 'url(#map-route-reveal)');
    edge.setAttribute('mask', 'url(#map-route-reveal)');
    reveal.style.strokeDashoffset = '1';
    map.classList.add('map--drive');
    car.style.opacity = '0';
    frame(0, 0);
    afterIntro(drive);
  }

  ['deventer', 'vaassen'].forEach(function (key) {
    var el = stops[key];
    el.addEventListener('pointerenter', function () { lookAt(key); });
    el.addEventListener('pointerleave', function () { if (!el.contains(document.activeElement)) lookAt(null); });
    el.addEventListener('focusin', function () { lookAt(key); });
    el.addEventListener('focusout', function (e) { if (!el.contains(e.relatedTarget)) lookAt(null); });
  });

  var queued = false;                       // a new size: the spot moves with the badge, so look again
  window.addEventListener('resize', function () {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(function () {
      queued = false;
      if (state === 'wait') { frame(0, 0); return; }
      findStop();
      planTurns();                          // while driving, frame() turns the car round if it now faces the other way
      if (state === 'parked') {
        face = faceAt(lStop);
        turn.dataset.rest = face === -1 ? 'scale(-1,1)' : '';
        var p = at(lStop, k());
        place(p[0], p[1], 0, 1);
        turn.style.transform = turn.dataset.rest;
      }
    });
  });
})();
