/* Shared page behaviour: quick reveal-on-scroll, live demo counts, contributor photo open on wide screens.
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

  // Demo guide: pages opened from the home page's demo steps (?tour=1, 2 or 3) say what to do here and link to the next step.
  var tourStep = new URLSearchParams(location.search).get('tour');
  var tourMain = document.querySelector('main');
  var tourText = {
    '1': ['Demo step 1 of 3: family search',
      'You are Pema, looking for her father Tsering Tamang, 58. Click Search, then read the result and its reasons. Her saved search for him is already set up, so the next list that names him will alert her.',
      'scan.html?sample=L05&tour=2', 'Next: upload a list as a contributor'],
    '2': ['Demo step 2 of 3: contributor upload',
      'The code demo is filled in. Choose the photo of sample list L05, tap "Read list", check the rows against the photo, then publish. The reading of this sample was stored ahead of time.',
      'watch.html?tour=3#w_demo_tsering', 'Next: see the alert'],
    '3': ['Demo step 3 of 3: the alert',
      'The new list named someone like her father. Answer the question with Rasuwa to see the one matching line. Diyo shows where he was listed, never whether he is alive or dead.',
      'index.html', 'Back to the home page']
  };
  if (tourMain && tourText[tourStep]) {
    var t = tourText[tourStep];
    var box = document.createElement('aside');
    box.className = 'tour-guide';
    box.setAttribute('aria-label', 'Demo guide');
    var h = document.createElement('strong'); h.textContent = t[0];
    var p = document.createElement('p'); p.textContent = t[1];
    var links = document.createElement('p'); links.className = 'tour-links';
    var next = document.createElement('a'); next.href = t[2]; next.textContent = t[3];
    links.appendChild(next);
    if (tourStep === '3') { var back = document.createElement('a'); back.href = 'scan.html?sample=L05&tour=2'; back.textContent = 'No alert yet? Do step 2 first'; links.appendChild(back); }
    box.appendChild(h); box.appendChild(p); box.appendChild(links);
    tourMain.parentNode.insertBefore(box, tourMain);
  }

  // Demo guide: point at the next thing to click, one at a time.
  function shown(e) { return e && e.offsetParent !== null; }
  function byText(sel, re) { var all = document.querySelectorAll(sel); for (var i = 0; i < all.length; i++) if (re.test(all[i].textContent) && shown(all[i])) return all[i]; return null; }
  function has(sel) { return !!document.querySelector(sel); }
  var coachPlan = {
    '1': [
      { find: function () { return document.querySelector('#search-form button[type=submit]'); }, text: 'The details are filled in. Click Search to see the result.', done: function () { return has('#results-h'); } },
      { find: function () { return document.querySelector('#results article.match'); }, text: 'Here is the match, with the reasons it matched. Nothing says where he is listed yet.', hold: 3500 },
      { find: function () { return document.querySelector('.tour-guide .tour-links a'); }, text: 'Seen the match and its reasons? Click here for step 2.', done: function () { return false; } }
    ],
    '2': [
      { find: function () { return byText('#samples button', /L05/); }, text: 'The code is filled in. Choose the photo of sample list L05, a handwritten camp list.', done: function () { return shown(document.getElementById('sample-chosen')) || shown(document.getElementById('publish-btn')) || shown(document.getElementById('tour-next')); } },
      { find: function () { return document.getElementById('read-btn'); }, text: 'Now click Read list.', done: function () { return shown(document.getElementById('publish-btn')) || shown(document.getElementById('tour-next')); } },
      { find: function () { return document.getElementById('progress'); }, text: 'Check each row against the photo and tick it (or use Check all rows), then click Publish.', done: function () { return shown(document.getElementById('tour-next')); } },
      { find: function () { return document.querySelector('#tour-next a'); }, text: 'Published. Click here to see the alert.', done: function () { return false; } }
    ],
    '3': [
      { find: function () { return document.querySelector('#watch-main article'); }, text: 'Her alert: the new list names someone like her father.', hold: 3000 },
      { find: function () { return byText('#watch-main button', /Answer one question/); }, text: 'A new list names someone like her father. Click to answer a question only family would know.', done: function () { return has('#watch-main .check input') || has('#watch-main .reveal'); } },
      { find: function () { return document.querySelector('#watch-main .check input'); }, text: 'Type Rasuwa and press Enter.', done: function () { return has('#watch-main .reveal'); } },
      { find: function () { return document.querySelector('#watch-main .reveal'); }, text: 'Only this one line is shown, never the whole list. That is the demo.', done: function () { return false; } }
    ]
  };
  if (coachPlan[tourStep]) {
    var tip = document.createElement('div');
    tip.className = 'coach-tip'; tip.hidden = true;
    var tipText = document.createElement('p'); tipText.setAttribute('role', 'status');
    var skip = document.createElement('button'); skip.type = 'button'; skip.className = 'coach-skip'; skip.textContent = 'Skip tour';
    tip.appendChild(tipText); tip.appendChild(skip);
    var spot = document.createElement('div'); spot.className = 'coach-spot'; spot.hidden = true; spot.setAttribute('aria-hidden', 'true');
    document.body.appendChild(spot); document.body.appendChild(tip);
    var current = null, stopped = false;
    skip.addEventListener('click', function () {
      stopped = true; tip.hidden = true; spot.hidden = true;
      if (current) current.classList.remove('coach-target');
      var g = document.querySelector('.tour-guide'); if (g) g.remove();
    });
    var coachTick = function () {
      if (stopped) return;
      var target = null, step = null;
      var plan = coachPlan[tourStep];
      for (var i = 0; i < plan.length; i++) {
        var pi = plan[i];
        var finished = pi.hold ? (pi.at && Date.now() - pi.at > pi.hold) : pi.done();
        if (!finished) { step = pi; target = pi.find(); if (pi.hold && shown(target) && !pi.at) pi.at = Date.now(); break; }
      }
      if (!shown(target)) target = null;
      if (target !== current) {
        if (current) current.classList.remove('coach-target');
        current = target;
        if (target) {
          target.classList.add('coach-target');
          tipText.textContent = step.text;
          tip.classList.remove('nudge'); void tip.offsetWidth; tip.classList.add('nudge');
          // Dim the rest of the page for a moment when a new click is asked for, then let it go.
          spot.classList.remove('flash');
          if (!step.hold) { void spot.offsetWidth; spot.classList.add('flash'); }
          var r0 = target.getBoundingClientRect();
          if (r0.top < 0 || r0.bottom > window.innerHeight) target.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
        }
      }
      tip.hidden = !target; spot.hidden = !target;
      if (target) {
        var r = target.getBoundingClientRect();
        spot.style.left = (r.left + window.scrollX - 8) + 'px'; spot.style.top = (r.top + window.scrollY - 8) + 'px';
        spot.style.width = (r.width + 16) + 'px'; spot.style.height = (r.height + 16) + 'px';
        var left = Math.max(8, Math.min(r.left + window.scrollX, window.scrollX + document.documentElement.clientWidth - tip.offsetWidth - 8));
        tip.style.left = left + 'px';
        tip.style.top = (r.bottom + window.scrollY + 12) + 'px';
      }
    };
    setInterval(coachTick, 300); window.addEventListener('scroll', coachTick, { passive: true }); window.addEventListener('resize', coachTick);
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
    // Kept warm and low so the stacked core glows amber rather than burning toward white.
    var hot = sprite([[0, 'rgba(255,190,115,.5)'], [.25, 'rgba(250,178,100,.38)'], [.5, 'rgba(245,158,78,.16)'], [.75, 'rgba(235,140,62,.04)'], [1, 'rgba(225,128,58,0)']]);
    var warm = sprite([[0, 'rgba(245,155,75,.46)'], [.25, 'rgba(238,142,64,.32)'], [.52, 'rgba(225,120,52,.12)'], [.78, 'rgba(210,102,45,.03)'], [1, 'rgba(200,95,40,0)']]);
    var ember = sprite([[0, 'rgba(205,98,45,.38)'], [.28, 'rgba(192,86,40,.24)'], [.55, 'rgba(175,72,34,.08)'], [.8, 'rgba(160,60,30,.02)'], [1, 'rgba(150,55,28,0)']]);
    var glow = sprite([[0, 'rgba(250,170,85,.36)'], [.3, 'rgba(240,140,62,.18)'], [.62, 'rgba(220,108,48,.05)'], [1, 'rgba(200,90,40,0)']]);

    var tx = 0, ty = 0, px = 0, py = 0, vx = 0, vy = 0, seeded = false;
    var want = 0, power = 0, parts = [], running = false, t = 0;
    var over = function (el) { for (var i = 0; i < dark.length; i++) if (dark[i].contains(el)) return true; return false; };
    // Smooth random flicker: a few slow sine waves with unrelated periods.
    var flick = function (k) { return 0.5 + 0.2 * Math.sin(k * 0.047) + 0.12 * Math.sin(k * 0.113 + 1.3) + 0.06 * Math.sin(k * 0.27 + 2.1); };

    var frame = function () {
      t++;
      // Spring toward the pointer (stiffness, damping): it trails and settles, with a slight overshoot.
      var ax = (tx - px) * 0.09, ay = (ty - py) * 0.09;
      var ox = px, oy = py;
      vx = (vx + ax) * 0.8; vy = (vy + ay) * 0.8;
      px += vx; py += vy;
      power += (want - power) * 0.05;

      // New particles along the path the base moved this frame, so a quick move leaves a
      // continuous streak rather than dots. They are thrown back against the motion: the flame leans.
      var dist = Math.sqrt(vx * vx + vy * vy);
      var n = power > 0.02 ? 2 + Math.min(8, Math.round(dist / 4)) : 0;
      for (var i = 0; i < n; i++) {
        var life = 34 + Math.random() * 30, u = Math.random();
        parts.push({
          x: ox + (px - ox) * u + (Math.random() - 0.5) * 7, y: oy + (py - oy) * u + (Math.random() - 0.5) * 4,
          vx: -vx * 0.28 + (Math.random() - 0.5) * 0.55, vy: -vy * 0.28 - 0.35 - Math.random() * 0.7,
          r: 22 + Math.random() * 16, life: n > 2 ? life * 0.75 : life, age: 0, seed: Math.random() * 100
        });
      }

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';

      // The wide spill of light on the wall, breathing with the flicker.
      var f = flick(t);
      var gr = 140 + 14 * f;
      ctx.globalAlpha = power * (0.3 + 0.08 * f);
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
        var a = power * (k < 0.25 ? k / 0.25 : 1 - (k - 0.25) / 0.75) * 0.085;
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

  // Contributor page: on wide screens the whole photo sits beside the rows, so open it.
  var photo = document.querySelector('.fullphoto');
  if (photo && window.matchMedia('(min-width: 960px)').matches) photo.open = true;
})();
