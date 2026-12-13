/* Research page charts. The numbers live in the HTML (ring captions and the table under the
   line chart); this script only draws them. Without it, the page still shows every figure. */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fmt = function (n) { return Math.round(n).toLocaleString('en'); };
  function svg(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  // Run fn once when el scrolls into view (straight away without IntersectionObserver).
  function whenSeen(el, fn) {
    if (!('IntersectionObserver' in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); fn(); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    io.observe(el);
  }
  function countUp(node, to, ms, suffix) {
    if (reduce) { node.textContent = fmt(to) + (suffix || ''); return; }
    var t0 = null;
    function step(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - k, 3);
      node.textContent = fmt(to * e) + (suffix || '');
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  var tipEl = document.getElementById('chart-tip');
  function fillTip(head, line, small) {
    tipEl.innerHTML = '';
    var h = document.createElement('strong'); h.textContent = head; tipEl.appendChild(h);
    if (line) { var w = document.createElement('span'); w.textContent = line; tipEl.appendChild(w); }
    if (small) { var sc = document.createElement('small'); sc.textContent = small; tipEl.appendChild(sc); }
    tipEl.hidden = false;
  }
  // Place the tooltip near a pointer position, or above an element when focused by keyboard.
  function placeTip(cx, cy) {
    var tw = tipEl.offsetWidth, th = tipEl.offsetHeight;
    var left = cx + 14, top = cy - th - 12;
    if (left + tw > window.innerWidth - 8) left = Math.max(8, cx - tw - 14);
    if (top < 8) top = cy + 16;
    tipEl.style.left = left + 'px'; tipEl.style.top = top + 'px';
  }
  function placeTipOver(el) { var r = el.getBoundingClientRect(); placeTip(r.left + r.width / 2, r.top); }

  /* ---- Rings: one share of a whole each. The arc fills to the share when it comes into view. */
  document.querySelectorAll('.stat').forEach(function (fig) {
    var part = +fig.dataset.part, whole = +fig.dataset.whole, pct = part / whole * 100;
    var dial = fig.querySelector('.stat-dial');
    var s = svg('svg', { viewBox: '0 0 100 100', 'aria-hidden': 'true', focusable: 'false' });
    svg('circle', { cx: 50, cy: 50, r: 43, class: 'stat-track' }, s);
    var arc = svg('circle', { cx: 50, cy: 50, r: 43, class: 'stat-arc', pathLength: 100,
      'stroke-dasharray': '100 100', 'stroke-dashoffset': reduce ? 100 - pct : 100 }, s);
    // The rest of the whole, shown on hover or focus: the people still waiting.
    svg('circle', { cx: 50, cy: 50, r: 43, class: 'stat-rest', pathLength: 100,
      'stroke-dasharray': (100 - pct) + ' 100', 'stroke-dashoffset': -pct }, s);
    dial.insertBefore(s, dial.firstChild);
    var alt = document.createElement('span'); alt.className = 'stat-alt'; alt.setAttribute('aria-hidden', 'true');
    alt.innerHTML = '<b>' + fmt(whole - part) + '</b><small></small>';
    alt.querySelector('small').textContent = fig.dataset.rest || '';
    dial.appendChild(alt);
    fig.setAttribute('aria-label', fig.querySelector('figcaption').textContent.trim() + ' ' + fmt(whole - part) + ' ' + (fig.dataset.rest || '') + '.');
    fig.classList.add('stat-drawn');
    whenSeen(fig, function () {
      if (!reduce) requestAnimationFrame(function () { requestAnimationFrame(function () { arc.setAttribute('stroke-dashoffset', 100 - pct); }); });
      countUp(fig.querySelector('.stat-pct'), Math.round(pct), 900, '%');
      countUp(fig.querySelector('.stat-num'), part, 900);
    });
  });

  /* ---- Line chart: the missing count over time, from the table beneath it. */
  var fig = document.getElementById('count-chart');
  var tip = document.getElementById('chart-tip');
  if (fig) {
    var plot = fig.querySelector('.chart-plot');
    var pts = [].map.call(fig.querySelectorAll('tbody tr'), function (tr) {
      var c = tr.children;
      return { series: tr.dataset.series, t: Date.parse(tr.dataset.date + 'T00:00:00Z'), v: +tr.dataset.value,
               date: c[0].textContent, shown: c[1].textContent, what: c[2].textContent, src: c[3].textContent };
    });
    var t0 = Date.parse('2026-08-22T00:00:00Z'), t1 = Date.parse('2026-12-08T00:00:00Z'), vmax = 7000;
    var drawn = false, geo = null;

    var draw = function (animate) {
      plot.textContent = '';
      var W = Math.max(300, plot.clientWidth), narrow = W < 520, H = narrow ? 240 : 300;
      var m = { l: narrow ? 40 : 48, r: 16, t: 18, b: 30 };
      var x = function (t) { return m.l + (t - t0) / (t1 - t0) * (W - m.l - m.r); };
      var y = function (v) { return m.t + (1 - v / vmax) * (H - m.t - m.b); };
      var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, class: 'line-svg', focusable: 'false' }, plot);

      // Recessive grid and axes
      [0, 2000, 4000, 6000].forEach(function (v) {
        svg('line', { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: v ? 'grid' : 'axis' }, s);
        svg('text', { x: m.l - 8, y: y(v) + 4, class: 'tick', 'text-anchor': 'end' }, s).textContent = v ? (v / 1000) + 'k' : '0';
      });
      [['2026-09-01', 'Sep'], ['2026-10-01', 'Oct'], ['2026-11-01', 'Nov'], ['2026-12-01', 'Dec']].forEach(function (d) {
        var tx = x(Date.parse(d[0] + 'T00:00:00Z'));
        svg('line', { x1: tx, x2: tx, y1: H - m.b, y2: H - m.b + 4, class: 'axis' }, s);
        svg('text', { x: tx, y: H - m.b + 18, class: 'tick', 'text-anchor': 'middle' }, s).textContent = d[1];
      });

      var miss = pts.filter(function (p) { return p.series === 'missing'; });
      var d = miss.map(function (p, i) { return (i ? 'L' : 'M') + x(p.t).toFixed(1) + ' ' + y(p.v).toFixed(1); }).join(' ');
      var path = svg('path', { d: d, class: 'line-missing', pathLength: 1 }, s);
      var cross = svg('line', { x1: 0, x2: 0, y1: m.t, y2: H - m.b, class: 'crosshair', visibility: 'hidden' }, s);

      var dots = svg('g', { class: 'dots' }, s);
      pts.forEach(function (p) {
        p.x = x(p.t); p.y = y(p.v);
        p.el = svg('circle', { cx: p.x, cy: p.y, r: p.series === 'missing' ? 4 : 5.5, class: 'dot dot-' + p.series }, dots);
      });
      // A few direct labels, not one per point
      var label = function (p, text, dx, dy, anchor) {
        svg('text', { x: p.x + dx, y: p.y + dy, class: 'dlabel', 'text-anchor': anchor || 'start' }, dots).textContent = text;
      };
      var peak = miss.filter(function (p) { return p.v === 6150; })[0];
      var ver = pts.filter(function (p) { return p.series === 'verified'; })[0];
      var dead = pts.filter(function (p) { return p.series === 'dead'; })[0];
      if (peak) label(peak, '6,150 on 16 Sep', 8, -8);
      if (ver) label(ver, '2,294 verified', 0, 22, 'middle');
      if (dead) label(dead, narrow ? '3,915 dead' : '3,915 declared dead', -10, -12, 'end');

      if (animate && !reduce) {
        path.style.strokeDasharray = '1 1'; path.style.strokeDashoffset = '1';
        dots.style.opacity = '0';
        requestAnimationFrame(function () { requestAnimationFrame(function () {
          path.classList.add('drawing'); path.style.strokeDashoffset = '0';
          dots.classList.add('fading'); dots.style.opacity = '1';
        }); });
      }
      geo = { s: s, W: W, H: H, cross: cross };
    };

    // Hover: the nearest point gets a crosshair and a tooltip. Hit area is the whole plot.
    var active = null;
    var hide = function () {
      if (active) active.el.classList.remove('on');
      active = null; tip.hidden = true;
      if (geo) geo.cross.setAttribute('visibility', 'hidden');
    };
    plot.addEventListener('pointermove', function (e) {
      if (!geo) return;
      var r = geo.s.getBoundingClientRect(), mx = (e.clientX - r.left) * geo.W / r.width, my = (e.clientY - r.top) * geo.H / r.height;
      var best = null, bd = Infinity;
      pts.forEach(function (p) { var dd = Math.pow(p.x - mx, 2) + Math.pow((p.y - my) * 0.35, 2); if (dd < bd) { bd = dd; best = p; } });
      if (!best || Math.abs(best.x - mx) > 60) { hide(); return; }
      if (active !== best) {
        if (active) active.el.classList.remove('on');
        active = best; best.el.classList.add('on');
        tip.innerHTML = '';
        var h = document.createElement('strong'); h.textContent = best.date + ' · ' + best.shown; tip.appendChild(h);
        var w = document.createElement('span'); w.textContent = best.what; tip.appendChild(w);
        var sc = document.createElement('small'); sc.textContent = 'Source: ' + best.src; tip.appendChild(sc);
        geo.cross.setAttribute('x1', best.x); geo.cross.setAttribute('x2', best.x); geo.cross.setAttribute('visibility', 'visible');
      }
      tip.hidden = false;
      var tw = tip.offsetWidth, th = tip.offsetHeight;
      var left = e.clientX + 14, top = e.clientY - th - 12;
      if (left + tw > window.innerWidth - 8) left = e.clientX - tw - 14;
      if (top < 8) top = e.clientY + 16;
      tip.style.left = left + 'px'; tip.style.top = top + 'px';
    });
    plot.addEventListener('pointerleave', hide);

    draw(false);
    plot.querySelector('.line-svg').style.visibility = 'hidden';
    whenSeen(fig, function () { drawn = true; draw(true); });
    var rt;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (drawn) { hide(); draw(false); } }, 150); });
  }
  /* ---- Segmented bar: hover or focus a part (or its legend row) to single it out. */
  var who = document.getElementById('who-chart');
  if (who && tipEl) {
    var seg = who.querySelector('.seg'), parts = [].slice.call(who.querySelectorAll('.seg-part'));
    var rows = [].slice.call(who.querySelectorAll('.seg-legend li'));
    var total = rows.reduce(function (a, r) { return a + +r.dataset.n; }, 0);
    whenSeen(who, function () { setTimeout(function () { seg.classList.add('ready'); }, reduce ? 0 : 950); });
    var pick = function (i, ev) {
      seg.classList.toggle('picking', i !== null); who.querySelector('.seg-legend').classList.toggle('picking', i !== null);
      parts.forEach(function (p, j) { p.classList.toggle('on', j === i); });
      rows.forEach(function (r, j) { r.classList.toggle('on', j === i); });
      if (i === null) { tipEl.hidden = true; return; }
      var row = rows[i], label = row.cloneNode(true);
      var strong = label.querySelector('strong'), head = strong.textContent;
      strong.remove();
      fillTip(head + ' · ' + Math.round(+row.dataset.n / total * 100) + '% of the missing', label.textContent.trim());
      if (ev && ev.clientX) placeTip(ev.clientX, ev.clientY); else placeTipOver(parts[i]);
    };
    parts.forEach(function (p, i) {
      p.addEventListener('pointermove', function (e) { pick(i, e); });
      p.addEventListener('pointerleave', function () { pick(null); });
    });
    rows.forEach(function (r, i) {
      r.addEventListener('pointerenter', function () { pick(i); });
      r.addEventListener('pointerleave', function () { pick(null); });
      r.addEventListener('focus', function () { pick(i); });
      r.addEventListener('blur', function () { pick(null); });
    });
  }

  /* ---- One man, five records: join them, draw a thread from each record to the result. */
  var jd = document.getElementById('join-demo');
  if (jd) {
    var btn = jd.querySelector('.join-btn'), cards = [].slice.call(jd.querySelectorAll('.jcard'));
    var res = document.getElementById('join-result'), threads = jd.querySelector('.join-threads');
    var a = document.getElementById('jc-a'), b = document.getElementById('jc-b');
    var aL = document.getElementById('jc-a-lbl'), bL = document.getElementById('jc-b-lbl');
    var joined = false;
    var countTo = function (node, from, to) {
      if (reduce) { node.textContent = to; return; }
      var t0 = null;
      (function step(t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / 700);
        node.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - k, 3)));
        if (k < 1) requestAnimationFrame(step);
      })(performance.now());
    };
    var drawThreads = function (animate) {
      threads.textContent = '';
      if (!joined) return;
      var fr = jd.getBoundingClientRect(), rr = res.getBoundingClientRect();
      threads.setAttribute('viewBox', '0 0 ' + fr.width + ' ' + fr.height);
      var tx = rr.left - fr.left + rr.width / 2, ty = rr.top - fr.top;
      cards.forEach(function (c, i) {
        var cr = c.getBoundingClientRect();
        var sx = cr.left - fr.left + cr.width / 2, sy = cr.bottom - fr.top;
        var my = sy + (ty - sy) * 0.55;
        var p = svg('path', { d: 'M' + sx + ' ' + sy + ' C' + sx + ' ' + my + ' ' + tx + ' ' + (ty - (ty - sy) * 0.35) + ' ' + tx + ' ' + ty,
          pathLength: 1, class: 'thread' + (c.dataset.st === 'safe' ? ' thread-safe' : '') }, threads);
        if (animate && !reduce) {
          p.style.strokeDasharray = '1 1'; p.style.strokeDashoffset = '1';
          p.style.transitionDelay = (i * 70) + 'ms';
          requestAnimationFrame(function () { requestAnimationFrame(function () { p.style.strokeDashoffset = '0'; }); });
        }
      });
    };
    btn.addEventListener('click', function () {
      joined = !joined;
      jd.classList.toggle('joined', joined);
      btn.setAttribute('aria-pressed', joined);
      btn.textContent = joined ? 'Separate them again' : 'Join the records';
      res.hidden = !joined;
      cards.forEach(function (c) {
        var tag = c.querySelector('.jc-tag');
        if (!tag.dataset.was) tag.dataset.was = tag.textContent;
        if (c.dataset.st === 'missing') tag.textContent = joined ? 'Same man' : tag.dataset.was;
      });
      if (joined) {
        countTo(a, 4, 0); countTo(b, 5, 1);
        aL.textContent = 'people still missing'; bL.textContent = 'person, found in one place';
      } else {
        countTo(a, 0, 4); countTo(b, 1, 5);
        aL.textContent = 'records say "missing"'; bL.textContent = 'records in five places';
        cards.forEach(function (c) { c.classList.remove('lit', 'dim'); });
      }
      drawThreads(true);
    });
    // Point at a reason: light up the records it links.
    jd.querySelectorAll('.jr-why li').forEach(function (li) {
      var ids = li.dataset.cards.split(' ').map(Number);
      var on = function () {
        li.classList.add('on');
        cards.forEach(function (c, i) { var hit = ids.indexOf(i) >= 0; c.classList.toggle('lit', hit); c.classList.toggle('dim', !hit); });
        threads.querySelectorAll('.thread').forEach(function (t, i) { t.classList.toggle('lit', ids.indexOf(i) >= 0); });
      };
      var off = function () {
        li.classList.remove('on');
        cards.forEach(function (c) { c.classList.remove('lit', 'dim'); });
        threads.querySelectorAll('.thread').forEach(function (t) { t.classList.remove('lit'); });
      };
      li.addEventListener('pointerenter', on); li.addEventListener('pointerleave', off);
      li.addEventListener('focus', on); li.addEventListener('blur', off);
    });
    var jt;
    window.addEventListener('resize', function () { clearTimeout(jt); jt = setTimeout(function () { drawThreads(false); }, 120); });
  }
  /* ---- Beyond Nepal: pick a part of Diyo to light up the cases it helps with. */
  var bm = document.getElementById('beyond-map');
  if (bm) {
    var uses = [].slice.call(bm.querySelectorAll('.use')), cases = [].slice.call(bm.querySelectorAll('.case'));
    var status = bm.querySelector('.uses-status'), current = null;
    var choose = function (key) {
      current = key;
      bm.classList.toggle('filtering', !!key);
      uses.forEach(function (u) { u.setAttribute('aria-pressed', u.dataset.use === key); });
      var n = 0;
      cases.forEach(function (c) {
        var hit = !!key && c.dataset.uses.split(' ').indexOf(key) >= 0;
        if (hit) n++;
        c.classList.toggle('hit', hit);
        c.querySelectorAll('.case-uses span').forEach(function (t) { t.classList.toggle('on', t.dataset.use === key); });
      });
      if (!key) { status.textContent = ''; return; }
      var label = bm.querySelector('.use[data-use="' + key + '"]').textContent;
      status.textContent = label + ': helps in ' + n + ' of ' + cases.length + ' settings. Press it again to show all.';
    };
    uses.forEach(function (u) {
      u.addEventListener('click', function () { choose(current === u.dataset.use ? null : u.dataset.use); });
    });
    // Each case lists the parts of Diyo that apply, so the link also works without the buttons.
    cases.forEach(function (c) {
      var tags = document.createElement('p'); tags.className = 'case-uses';
      c.dataset.uses.split(' ').forEach(function (k) {
        var u = bm.querySelector('.use[data-use="' + k + '"]');
        var t = document.createElement('span'); t.textContent = u.textContent; t.dataset.use = k; tags.appendChild(t);
      });
      c.appendChild(tags);
    });
  }
})();
