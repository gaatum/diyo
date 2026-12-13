(function () {
  'use strict';
  var WF = window.WF, el = WF.el;
  var main = document.getElementById('watch-main');
  var token = location.hash.replace(/^#/, '');
  var timer = null, known = {}, firstLoad = true;

  function showList() {
    main.textContent = ''; main.classList.remove('split');
    main.appendChild(el('h1', { text: 'My saved searches' }));
    var l = []; try { l = JSON.parse(localStorage.getItem('wf_watches') || '[]'); } catch (e) {}
    if (!l.length) { main.appendChild(el('p', { text: 'No saved searches on this device. Search for someone first, then choose "Watch for new lists".' })); main.appendChild(el('a', { class: 'btn', href: 'search.html', text: 'Search' })); return; }
    var ul = el('ul');
    l.forEach(function (w) { var li = el('li'); li.appendChild(el('a', { href: '#' + w.token, text: 'Search for "' + w.name + '"' })); ul.appendChild(li); });
    main.appendChild(ul);
  }

  function load() {
    WF.api('GET', '/api/watch/' + encodeURIComponent(token)).then(render).catch(function (e) {
      if (firstLoad) { main.textContent = ''; main.classList.remove('split'); main.appendChild(el('h1', { text: 'Watch page' })); main.appendChild(el('div', { class: 'msg error', role: 'alert', text: e.status === 404 ? 'This link is not valid. Check that you copied the whole private link.' : e.message })); }
      else status('Could not refresh. Will retry.');
    });
  }
  function status(t) { var s = document.getElementById('upd'); if (s) s.textContent = t; }

  function render(d) {
    var alerts = d.alerts || [];
    var fresh = alerts.filter(function (a) { return !known[a.match_id]; });
    if (!firstLoad && fresh.length) notify(fresh.length);
    alerts.forEach(function (a) { known[a.match_id] = true; });
    firstLoad = false;
    var openIds = {};
    main.querySelectorAll('.check form').forEach(function (f) { openIds[f.closest('article').dataset.id] = true; });
    if (Object.keys(openIds).length || main.querySelector('.reveal')) { status('Updated ' + new Date().toLocaleTimeString()); if (!fresh.length) return; }
    main.textContent = '';
    // Two columns on wide screens: who is being watched on the left, alerts on the right.
    var side = el('div', { class: 'split-side' }), list = el('div', { class: 'split-main' });
    main.classList.add('split'); main.appendChild(side); main.appendChild(list);
    var s = d.search || {};
    var unseen = alerts.filter(function (a) { return !a.seen; }).length;
    var h = el('h1', { text: 'Watching for ' + (s.name || 'this person') });
    if (unseen) h.appendChild(el('span', { class: 'badge', text: unseen + ' new', 'aria-label': unseen + ' new alerts' }));
    side.appendChild(h);
    var det = [s.age && 'age ' + s.age, s.sex, s.place].filter(Boolean).join(', ');
    side.appendChild(el('p', { class: 'lead', text: (det ? det + '. ' : '') + 'Saved ' + (d.created_at || '') }));
    side.appendChild(el('p', { id: 'upd', class: 'small', role: 'status', 'aria-live': 'polite', text: 'Checking for new lists every 15 seconds. Keep this page open.' }));
    var nb = el('button', { type: 'button', class: 'secondary', text: 'Allow notifications on this device' });
    if ('Notification' in window && Notification.permission === 'default') { side.appendChild(nb); nb.addEventListener('click', function () { Notification.requestPermission().then(function () { nb.remove(); }); }); }
    side.appendChild(el('p', { class: 'small', text: 'Keep the link to this page private.' }));
    list.appendChild(el('h2', { text: alerts.length ? 'Alerts' : 'No alerts yet' }));
    if (!alerts.length) list.appendChild(el('p', { text: 'When a contributor posts a new list that holds a possible match, it will appear here.' }));
    alerts.forEach(function (a, i) {
      var c = WF.renderMatch(a, i); c.dataset.id = a.match_id;
      if (a.found_at) c.insertBefore(el('p', { class: 'small', text: 'Found ' + a.found_at + (a.seen ? '' : ' - new') }), c.firstChild.nextSibling);
      list.appendChild(c);
    });
  }

  function notify(n) {
    document.title = '(' + n + ') New possible match - Diyo';
    if ('Notification' in window && Notification.permission === 'granted') { try { new Notification('Diyo', { body: n + ' new possible match' + (n > 1 ? 'es' : '') }); } catch (e) {} }
  }

  function start() {
    clearInterval(timer); known = {}; firstLoad = true; token = location.hash.replace(/^#/, '');
    if (!token) { showList(); return; }
    load(); timer = setInterval(load, 15000);
  }
  window.addEventListener('hashchange', start);
  start();
})();
