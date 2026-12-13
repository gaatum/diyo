/* Shared page behaviour: quick reveal-on-scroll, live demo counts, volunteer photo open on wide screens.
   Everything here is optional: without it, every page still shows all its content. */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Reveal sections once as they scroll into view. Only hide them when we can reveal them again.
  if (!reduce && 'IntersectionObserver' in window) {
    root.classList.add('js-reveal');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('[data-reveal]').forEach(function (n) { io.observe(n); });
  }

  // Live counts in the landing hero. Counts only, never names. Hidden if the call fails.
  var counts = document.getElementById('demo-counts');
  if (counts) {
    fetch('/api/stats').then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (s) {
      function put(id, n) { var e = document.getElementById(id); if (e) e.textContent = Number(n || 0).toLocaleString('en'); }
      put('count-postings', s.postings); put('count-records', s.records); put('count-sites', s.sites);
      counts.hidden = false;
    }).catch(function () { counts.hidden = true; });
  }

  // Landing page: a small flame of light follows the pointer over the dark hero and header.
  // The flame's base is pulled toward the pointer by a spring, so it lags, overshoots a little
  // and leans when moved. Soft particles leave the base, rise as hot air does, drift, cool
  // from yellow to red and fade, which gives the light a living, uneven shape.
  var cv = document.querySelector('canvas.cursor-light');
  if (cv && cv.getContext && !reduce && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var ctx = cv.getContext('2d');
    var dark = document.querySelectorAll('.page-landing .hero, .page-landing header.site');
    var dpr = 1, W = 0, H = 0;
    var size = function () {
      dpr = Math.min(window.devicePixelRatio || 1, 2); W = window.innerWidth; H = window.innerHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    };
    size(); window.addEventListener('resize', size);

    // Pre-drawn soft dots in three temperatures; drawing images is much cheaper than gradients.
    var sprite = function (stops) {
      var c = document.createElement('canvas'); c.width = c.height = 64;
      var g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
      stops.forEach(function (s) { gr.addColorStop(s[0], s[1]); });
      g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return c;
    };
    // Bell-shaped falloff (no bright centre point), so overlapping specks blend into one soft body.
    var hot = sprite([[0, 'rgba(255,200,120,.75)'], [.2, 'rgba(255,190,105,.6)'], [.45, 'rgba(250,165,80,.28)'], [.7, 'rgba(240,145,65,.08)'], [1, 'rgba(230,130,60,0)']]);
    var warm = sprite([[0, 'rgba(250,160,75,.7)'], [.22, 'rgba(245,148,65,.52)'], [.48, 'rgba(232,124,52,.22)'], [.72, 'rgba(215,105,45,.06)'], [1, 'rgba(200,95,40,0)']]);
    var ember = sprite([[0, 'rgba(215,100,45,.6)'], [.25, 'rgba(200,88,40,.42)'], [.5, 'rgba(180,72,34,.16)'], [.75, 'rgba(160,60,30,.04)'], [1, 'rgba(150,55,28,0)']]);
    var glow = sprite([[0, 'rgba(255,175,80,.55)'], [.25, 'rgba(245,140,60,.3)'], [.55, 'rgba(220,105,45,.1)'], [1, 'rgba(200,90,40,0)']]);

    var tx = 0, ty = 0, px = 0, py = 0, vx = 0, vy = 0, seeded = false;
    var want = 0, power = 0, parts = [], running = false, t = 0;
    var over = function (el) { for (var i = 0; i < dark.length; i++) if (dark[i].contains(el)) return true; return false; };
    // Smooth random flicker: a few slow sine waves with unrelated periods.
    var flick = function (k) { return 0.5 + 0.22 * Math.sin(k * 0.071) + 0.16 * Math.sin(k * 0.173 + 1.3) + 0.12 * Math.sin(k * 0.411 + 2.1); };

    var frame = function () {
      t++;
      // Spring toward the pointer (stiffness, damping): it trails and settles, with a slight overshoot.
      var ax = (tx - px) * 0.09, ay = (ty - py) * 0.09;
      var ox = px, oy = py;
      vx = (vx + ax) * 0.8; vy = (vy + ay) * 0.8;
      px += vx; py += vy;
      power += (want - power) * 0.07;

      // New particles along the path the base moved this frame, so a quick move leaves a
      // continuous streak rather than dots. They are thrown back against the motion: the flame leans.
      var dist = Math.sqrt(vx * vx + vy * vy);
      var n = power > 0.02 ? 3 + Math.min(14, Math.round(dist / 3)) : 0;
      for (var i = 0; i < n; i++) {
        var life = 34 + Math.random() * 30, u = Math.random();
        parts.push({
          x: ox + (px - ox) * u + (Math.random() - 0.5) * 7, y: oy + (py - oy) * u + (Math.random() - 0.5) * 4,
          vx: -vx * 0.28 + (Math.random() - 0.5) * 0.55, vy: -vy * 0.28 - 0.35 - Math.random() * 0.7,
          r: 16 + Math.random() * 14, life: n > 3 ? life * 0.7 : life, age: 0, seed: Math.random() * 100
        });
      }

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';

      // The wide spill of light on the wall, breathing with the flicker.
      var f = flick(t);
      var gr = 120 + 26 * f;
      ctx.globalAlpha = power * (0.38 + 0.22 * f);
      ctx.drawImage(glow, px - gr, py - gr * 1.12, gr * 2, gr * 2);

      for (var j = parts.length - 1; j >= 0; j--) {
        var p = parts[j];
        p.age++;
        if (p.age >= p.life) { parts.splice(j, 1); continue; }
        var k = p.age / p.life;
        p.vy -= 0.045;                                            // buoyancy: hot air rises
        p.vx += Math.sin((t + p.seed * 10) * 0.12) * 0.035;       // small sideways eddies
        p.vx *= 0.96; p.vy *= 0.97;
        p.x += p.vx; p.y += p.vy;
        var r = p.r * (1 - k * 0.55);
        var a = power * (k < 0.2 ? k / 0.2 : 1 - (k - 0.2) / 0.8) * 0.11;
        ctx.globalAlpha = a;
        ctx.drawImage(k < 0.3 ? hot : k < 0.65 ? warm : ember, p.x - r, p.y - r, r * 2, r * 2);
      }
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'source-over';

      if (power > 0.005 || parts.length) requestAnimationFrame(frame);
      else { running = false; ctx.clearRect(0, 0, W, H); }
    };
    var wake = function () { if (!running) { running = true; requestAnimationFrame(frame); } };

    document.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
      tx = e.clientX; ty = e.clientY;
      if (!seeded) { px = tx; py = ty; seeded = true; }
      // The search box and its controls are light: no flame over them.
      want = over(e.target) && !e.target.closest('.hero-search') ? 1 : 0;
      if (want) wake();
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', function () { want = 0; });
    window.addEventListener('scroll', function () {
      var el = document.elementFromPoint(tx, ty);
      want = el && over(el) && !el.closest('.hero-search') ? 1 : 0;
    }, { passive: true });
  }

  // Volunteer page: on wide screens the whole photo sits beside the rows, so open it.
  var photo = document.querySelector('.fullphoto');
  if (photo && window.matchMedia('(min-width: 960px)').matches) photo.open = true;
})();
