/* Shared helpers (window.WF) plus the family search page. */
(function () {
  'use strict';
  var WF = window.WF = {};

  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') n.textContent = attrs[k];
      else if (k === 'class') n.className = attrs[k];
      else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  WF.el = el;

  WF.api = function (method, url, body) {
    var opts = { method: method, headers: {} };
    if (body !== undefined) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    }
    return fetch(url, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok) {
          var d = data && data.detail;
          var m = typeof d === 'string' ? d : (data && data.message) || 'Something went wrong (' + r.status + ').';
          var e = new Error(m); e.status = r.status; e.data = data; throw e;
        }
        return data;
      });
    }, function () { throw new Error('Cannot reach the server. Check your connection and try again.'); });
  };

  WF.msg = function (container, kind, text) {
    container.textContent = '';
    if (text) container.appendChild(el('div', { class: 'msg ' + kind, role: kind === 'error' ? 'alert' : 'status', text: text }));
  };

  var BAND = { strong: 'Strong possible match', medium: 'Possible match', likely: 'Likely possible match', possible: 'Possible match', weak: 'Weak possible match' };

  /* One match card: confidence, why, and the privacy check. */
  WF.renderMatch = function (m, index) {
    var pct = Math.round((m.confidence || 0) * 100);
    var card = el('article', { class: 'card match', 'aria-label': 'Possible match ' + (index + 1) });
    var ring = el('div', { class: 'ring', role: 'meter', 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': String(pct), 'aria-label': 'Confidence ' + pct + ' percent' },
      [el('span', { class: 'ring-num', 'aria-hidden': 'true', text: String(pct) }), el('span', { class: 'ring-unit', 'aria-hidden': 'true', text: '%' })]);
    ring.style.setProperty('--p', pct);
    var title = el('div', { class: 'match-title' }, [
      el('span', { class: 'band ' + (m.band || ''), text: BAND[m.band] || (m.band || 'Possible match') }),
      el('h3', { text: 'Confidence ' + pct + '%' }),
      m.list_kind ? el('p', { class: 'small kind', text: 'This person appears on ' + m.list_kind + '.' }) : null
    ]);
    card.appendChild(el('div', { class: 'match-head' }, [ring, title]));
    if (m.minor) card.appendChild(el('div', { class: 'msg info protect', text: m.protection || 'This may be a child. For their safety, details are shared only through the Red Cross or police desk.' }));

    card.appendChild(el('h4', { text: 'Why this matched' }));
    var ul = el('ul', { class: 'why' });
    (m.why || []).forEach(function (w) {
      var li = el('li', { text: w.text + (w.score != null && w.text.indexOf('%') < 0 ? ' (' + Math.round(w.score * 100) + '%)' : '') });
      (w.notes || []).forEach(function (n) { li.appendChild(el('span', { class: 'note', text: n })); });
      ul.appendChild(li);
    });
    card.appendChild(ul);
    card.appendChild(el('p', { class: 'small guess', text: 'This is a guess based on how similar the details are. It is not a confirmation.' }));

    var slot = el('div', { class: 'check' });
    card.appendChild(slot);
    if (m.minor) return card;
    if (m.locked) { slot.appendChild(el('p', { class: 'small', text: 'This result is locked after three wrong answers. Ask a Red Cross or police desk for help.' })); return card; }
    var btn = el('button', { type: 'button', text: m.check_question ? 'Answer one question to see where' : 'See where' });
    slot.appendChild(btn);
    btn.addEventListener('click', function () {
      if (m.check_question) { WF.openCheck(m, slot); return; }
      btn.disabled = true;
      WF.api('POST', '/api/match/' + encodeURIComponent(m.match_id) + '/check', { answer: '' }).then(function (res) {
        slot.textContent = '';
        if (res.ok) slot.appendChild(WF.renderReveal(res.reveal));
        else slot.appendChild(el('p', { class: 'small', text: 'This result cannot be opened here. Ask a Red Cross or police desk.' }));
      }).catch(function (e) { btn.disabled = false; });
    });
    return card;
  };

  WF.openCheck = function (m, slot) {
    slot.textContent = '';
    var id = 'q_' + m.match_id;
    var status = el('div');
    var input = el('input', { id: id, type: 'text', autocomplete: 'off', 'aria-describedby': id + '_h' });
    var form = el('form', {}, [
      el('label', { for: id, text: m.check_question || 'Enter a detail only the family would know.' }),
      el('p', { id: id + '_h', class: 'hint', text: 'This protects the person on the list. You have three tries.' }),
      input,
      el('div', { class: 'actions' }, [el('button', { type: 'submit', text: 'Check' })]),
      status
    ]);
    slot.appendChild(form);
    input.focus();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var answer = input.value.trim();
      if (!answer) { WF.msg(status, 'error', 'Please type an answer.'); return; }
      var b = form.querySelector('button'); b.disabled = true;
      WF.api('POST', '/api/match/' + encodeURIComponent(m.match_id) + '/check', { answer: answer }).then(function (res) {
        if (res.ok) { slot.textContent = ''; slot.appendChild(WF.renderReveal(res.reveal)); }
        else {
          b.disabled = false;
          var left = res.tries_left;
          if (left === 0) { b.disabled = true; input.disabled = true; WF.msg(status, 'error', 'That did not match, and this result is now locked. If this is your family member, ask a Red Cross or police desk for help.'); }
          else WF.msg(status, 'error', 'That did not match what we have. ' + left + (left === 1 ? ' try' : ' tries') + ' left.');
        }
      }).catch(function (e) {
        b.disabled = false;
        if (e.status === 423 || e.status === 429) { b.disabled = true; input.disabled = true; }
        WF.msg(status, 'error', e.message);
      });
    });
  };

  WF.renderReveal = function (r) {
    var box = el('div', { class: 'reveal', role: 'region', 'aria-label': 'Where this person is listed' });
    box.appendChild(el('p', { class: 'small', text: 'Answer accepted. This is a possible match, not a confirmation.' }));
    var dl = el('dl');
    function add(t, v, cls) { if (!v) return; dl.appendChild(el('dt', { text: t })); dl.appendChild(el('dd', { class: cls || '', text: v })); }
    add('Name as written on the list', r.listed_name, 'listed-name');
    add('Where the list was posted', r.site);
    add('Date of the photo', r.photo_date);
    add('Kind of list', r.list_kind || r.list_type);
    box.appendChild(dl);
    if (r.crop_url) box.appendChild(el('img', { src: r.crop_url, alt: 'Photo of the single line on the posted list' }));
    if (r.next_step) box.appendChild(el('p', { text: r.next_step }));
    return box;
  };

  WF.formBody = function (form) {
    var b = {}; ['name', 'age', 'sex', 'place'].forEach(function (k) { var v = (form.elements[k].value || '').trim(); if (v) b[k] = v; });
    return b;
  };

  /* ---- Search page ---- */
  var form = document.getElementById('search-form');
  if (!form) return;
  var results = document.getElementById('results');
  var status = document.getElementById('form-status');
  var lastBody = null;

  // The landing page sends name, age and sex here; fill them in and search straight away.
  var q = new URLSearchParams(location.search);
  if (q.get('name')) {
    ['name', 'age', 'sex', 'place'].forEach(function (k) { if (q.get(k) && form.elements[k]) form.elements[k].value = q.get(k); });
    // In the guided demo the visitor presses Search themselves.
    if (!q.get('tour')) setTimeout(function () { form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true })); }, 0);
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var body = WF.formBody(form);
    if (!body.name) { WF.msg(status, 'error', 'Please type the name.'); form.elements.name.focus(); return; }
    if (Object.keys(body).length < 2) { WF.msg(status, 'error', 'Add at least one more detail (age, sex or home area) so we do not show results for a name alone.'); return; }
    WF.msg(status, 'info', 'Searching...');
    results.textContent = '';
    var btn = form.querySelector('button[type=submit]'); btn.disabled = true;
    WF.api('POST', '/api/search', body).then(function (res) {
      lastBody = body; WF.msg(status, '', '');
      var ms = res.matches || [];
      var h = el('h2', { id: 'results-h', tabindex: '-1', text: ms.length ? ms.length + (ms.length === 1 ? ' possible match' : ' possible matches') : 'No match yet' });
      results.appendChild(h);
      if (!ms.length) results.appendChild(el('p', { text: 'Nothing on the lists we have so far looks like this person. Lists are added as contributors photograph them, so you can keep watching below.' }));
      ms.forEach(function (m, i) { results.appendChild(WF.renderMatch(m, i)); });
      results.appendChild(watchBox());
      h.focus();
    }).catch(function (e) { WF.msg(status, 'error', e.message); }).then(function () { btn.disabled = false; });
  });

  function watchBox() {
    var box = el('section', { class: 'card', 'aria-labelledby': 'watch-h' });
    box.appendChild(el('h2', { id: 'watch-h', text: 'Keep watching for new lists' }));
    box.appendChild(el('p', { text: 'New lists can appear at any time. We can keep this search and tell you on a private page if a new list holds a possible match.' }));
    var out = el('div');
    var contactId = 'contact';
    var contact = el('input', { id: contactId, type: 'text', autocomplete: 'off' });
    box.appendChild(el('label', {for: contactId}, []));
    box.lastChild.appendChild(document.createTextNode('Contact (optional) '));
    box.lastChild.appendChild(el('span', { class: 'hint', text: '- not shown to anyone' }));
    box.appendChild(contact);
    var btn = el('button', { type: 'button', text: 'Watch for new lists' });
    box.appendChild(el('div', { class: 'actions' }, [btn]));
    box.appendChild(out);
    btn.addEventListener('click', function () {
      var body = Object.assign({}, lastBody); var c = contact.value.trim(); if (c) body.contact = c;
      btn.disabled = true;
      WF.api('POST', '/api/watch', body).then(function (res) {
        try { var l = JSON.parse(localStorage.getItem('wf_watches') || '[]'); l.push({ token: res.token, name: lastBody.name, at: Date.now() }); localStorage.setItem('wf_watches', JSON.stringify(l)); } catch (e) {}
        var url = new URL(res.watch_url, location.href).href;
        out.textContent = '';
        out.appendChild(el('div', { class: 'msg ok', role: 'status', text: 'Saved. Keep this private link. Anyone with it can see your alerts.' }));
        out.appendChild(el('p', { class: 'private-link', text: url }));
        out.appendChild(el('a', { class: 'btn secondary', href: res.watch_url, text: 'Open my watch page' }));
      }).catch(function (e) { btn.disabled = false; WF.msg(out, 'error', e.message); });
    });
    return box;
  }
})();
