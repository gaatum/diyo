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

  // Landing page: a small light follows the pointer over the dark hero and header.
  var light = document.querySelector('.cursor-light');
  if (light && !reduce && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var dark = document.querySelectorAll('.page-landing .hero, .page-landing header.site');
    var x = 0, y = 0, queued = false;
    var place = function () { queued = false; light.style.transform = 'translate(' + x + 'px,' + y + 'px)'; };
    var over = function (t) { for (var i = 0; i < dark.length; i++) if (dark[i].contains(t)) return true; return false; };
    document.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
      x = e.clientX; y = e.clientY;
      if (!queued) { queued = true; requestAnimationFrame(place); }
      // The search box and its controls are light: no glow over them.
      var on = over(e.target) && !e.target.closest('.hero-search');
      light.classList.toggle('on', on);
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', function () { light.classList.remove('on'); });
  }

  // Volunteer page: on wide screens the whole photo sits beside the rows, so open it.
  var photo = document.querySelector('.fullphoto');
  if (photo && window.matchMedia('(min-width: 960px)').matches) photo.open = true;
})();
