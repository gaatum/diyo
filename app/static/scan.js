(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var FIELDS = [
    ['name', 'Name', 'wide'], ['age', 'Age'], ['sex', 'Sex'],
    ['place', 'Place', 'wide'], ['note', 'Note', 'wide'], ['row_no', 'Row number']
  ];
  var state = null; // {postingId, rows:[...], img:Image, photoUrl}
  var uid = 0;

  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    for (var k in (attrs || {})) {
      if (k === 'text') e.textContent = attrs[k];
      else if (k === 'class') e.className = attrs[k];
      else if (k === 'on') for (var ev in attrs.on) e.addEventListener(ev, attrs.on[ev]);
      else if (attrs[k] !== false && attrs[k] != null) e.setAttribute(k, attrs[k]);
    }
    (kids || []).forEach(function (c) { e.appendChild(c); });
    return e;
  }
  function show(node, on) { node.hidden = !on; }
  function showErr(id, msg) { var n = $(id); n.textContent = msg; show(n, !!msg); }
  function code() { return $('code').value.trim(); }

  // ---- contributor code, kept in localStorage
  try { $('code').value = localStorage.getItem('wf_code') || ''; } catch (e) {}
  $('code').addEventListener('change', function () {
    try { localStorage.setItem('wf_code', code()); } catch (e) {}
    $('code-saved').textContent = 'Saved on this phone.'; show($('code-saved'), true);
  });
  $('photo_date').value = new Date().toISOString().slice(0, 10);

  // ---- photo preview
  $('photo').addEventListener('change', function () {
    var f = $('photo').files[0], p = $('preview');
    if (p.src) URL.revokeObjectURL(p.src);
    if (f) { sampleFile = null; show($('sample-chosen'), false); p.src = URL.createObjectURL(f); show(p, true); } else if (!sampleFile) { show(p, false); }
  });

  // ---- sample lists (public demo without a reading service)
  var sampleFile = null;
  fetch('/api/samples').then(function (r) { return r.ok ? r.json() : { samples: [] }; }).then(function (j) {
    var list = (j && j.samples) || [];
    if (!list.length) return;
    list.forEach(function (s) {
      var b = el('button', { type: 'button', class: 'sample-pick', 'aria-label': 'Choose sample list ' + s.id, on: { click: function () { useSample(s); } } });
      b.appendChild(el('img', { src: s.file, alt: '', loading: 'lazy' }));
      b.appendChild(el('span', { text: 'Sample list ' + s.id }));
      $('samples').appendChild(b);
    });
    show($('sample-box'), true);
    // The demo cannot read new photos, so offer only the sample lists.
    show($('photo-box'), false);
    // The home page's demo guide links here with ?sample=L05: pick that list and fill in the public demo code.
    var want = new URLSearchParams(location.search).get('sample');
    var pick = want && list.filter(function (s) { return s.id === want; })[0];
    if (pick) {
      tour = true;
      if (!code()) { $('code').value = 'demo'; try { localStorage.setItem('wf_code', 'demo'); } catch (e) {} }
      // In the guided demo the visitor picks the list themselves.
      if (!new URLSearchParams(location.search).get('tour')) useSample(pick);
    }
  }).catch(function () {});
  var tour = false;

  function useSample(s) {
    showErr('scan-err', '');
    fetch(s.file).then(function (r) { if (!r.ok) throw new Error(); return r.blob(); }).then(function (b) {
      var name = s.file.split('/').pop();
      sampleFile = new File([b], name, { type: b.type || 'image/jpeg' });
      $('photo').value = '';
      var p = $('preview');
      if (p.src) URL.revokeObjectURL(p.src);
      p.src = URL.createObjectURL(sampleFile); show(p, true);
      $('site').value = s.site; $('list_type').value = s.list_type;
      if (s.photo_date) $('photo_date').value = s.photo_date;
      document.querySelectorAll('#samples .sample-pick').forEach(function (x) { x.classList.toggle('picked', x.getAttribute('aria-label') === 'Choose sample list ' + s.id); });
      $('sample-chosen').textContent = 'Sample list ' + s.id + ' chosen. Now tap "Read list".';
      show($('sample-chosen'), true);
    }).catch(function () { showErr('scan-err', 'Could not load the sample list. Try again.'); });
  }

  // ---- scan
  $('scan-form').addEventListener('submit', function (ev) {
    ev.preventDefault();
    showErr('scan-err', '');
    var f = $('photo').files[0] || sampleFile;
    if (!code()) return showErr('scan-err', 'Enter the contributor code first.');
    if (!f) return showErr('scan-err', 'Take or choose a photo of the list.');
    if (!$('site').value.trim()) return showErr('scan-err', 'Say where the list is posted.');
    try { localStorage.setItem('wf_code', code()); } catch (e) {}
    var fd = new FormData();
    fd.append('photo', f);
    fd.append('site', $('site').value.trim());
    fd.append('list_type', $('list_type').value);
    fd.append('photo_date', $('photo_date').value);
    if ($('hint_script').value) fd.append('hint_script', $('hint_script').value);
    $('read-btn').disabled = true; show($('scan-busy'), true);
    var hdrs = { 'X-Volunteer-Code': code() };
    if ($('code2') && $('code2').value.trim()) hdrs['X-Second-Reader-Code'] = $('code2').value.trim();
    fetch('/api/scan', { method: 'POST', headers: hdrs, body: fd })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); })
      .then(function (res) {
        if (!res.ok) {
          var m = res.status === 401 || res.status === 403 ? 'That contributor code was not accepted.' :
            (res.j && (res.j.detail || res.j.error)) || 'The list could not be read (error ' + res.status + '). Try a clearer photo.';
          throw new Error(typeof m === 'string' ? m : JSON.stringify(m));
        }
        return loadPhoto(res.j.photo_url).then(function (img) { startReview(res.j, img); });
      })
      .catch(function (e) { showErr('scan-err', e.message || 'Something went wrong. Check your connection and try again.'); })
      .then(function () { $('read-btn').disabled = false; show($('scan-busy'), false); });
  });

  // photo needs the contributor header, so fetch as a blob
  function loadPhoto(url) {
    return fetch(url, { headers: { 'X-Volunteer-Code': code() } })
      .then(function (r) { if (!r.ok) throw new Error('photo'); return r.blob(); })
      .then(function (b) {
        return new Promise(function (resolve) {
          var img = new Image(), u = URL.createObjectURL(b);
          img.onload = function () { img.blobUrl = u; resolve(img); };
          img.onerror = function () { resolve(null); };
          img.src = u;
        });
      }, function () { return null; });
  }

  // ---- review
  function startReview(resp, img) {
    var x = resp.extraction || {};
    state = { postingId: resp.posting_id, img: img, rows: [] };
    (x.rows || []).forEach(function (r) { state.rows.push(makeRow(r)); });
    $('list-info').textContent = [x.title, x.list_date].filter(Boolean).join(' · ') +
      (x.engine ? '  (read by: ' + ({ cache: 'saved demo reading', vision: 'vision model', tesseract: 'Tesseract' }[x.engine] || x.engine) + ')' : '');
    var w = $('warnings'); w.textContent = '';
    (x.warnings || []).forEach(function (t) { w.appendChild(el('div', { class: 'warnbox', role: 'status', text: t })); });
    if (!state.rows.length) w.appendChild(el('div', { class: 'warnbox', text: 'No rows were found. You can add rows by hand, or go back and try a clearer photo.' }));
    if (img) $('fullphoto').src = img.blobUrl;
    show($('s-review'), true); show($('progress'), true); show($('review-actions'), true);
    show($('s-photo'), false); show($('s-code'), false); show($('s-done'), false);
    render();
    $('s-review').scrollIntoView();
  }

  function makeRow(r) {
    return {
      id: ++uid, removed: false, checked: false,
      row_no: r.row_no || '', name: r.name || '', age: r.age || '', sex: r.sex || '',
      place: r.place || '', note: r.note || '', box: r.box || null, quad: r.quad || null,
      unclear: (r.unclear || []).slice(),
      second_reading: r.second_reading || '', second_agrees: r.second_agrees
    };
  }

  function cropCanvas(row) {
    var img = state.img, b = row.box;
    if (!img || !b || b.length !== 4) return null;
    var padX = Math.round((b[2] - b[0]) * 0.03) + 6, padY = 10;
    var x0 = Math.max(0, b[0] - padX), y0 = Math.max(0, b[1] - padY);
    var x1 = Math.min(img.naturalWidth, b[2] + padX), y1 = Math.min(img.naturalHeight, b[3] + padY);
    var w = x1 - x0, h = y1 - y0;
    if (w < 5 || h < 5) return null;
    var c = document.createElement('canvas');
    c.width = w; c.height = h; c.className = 'crop';
    c.setAttribute('role', 'img');
    c.setAttribute('aria-label', 'Photo crop of this row');
    c.getContext('2d').drawImage(img, x0, y0, w, h, 0, 0, w, h);
    return c;
  }

  function render() {
    var box = $('cards'); box.textContent = '';
    var n = 0;
    state.rows.forEach(function (row) { n++; box.appendChild(row.removed ? removedCard(row) : card(row, n)); });
    updateProgress();
  }

  function removedCard(row) {
    return el('div', { class: 'card removed' }, [
      el('div', { class: 'cardhead' }, [
        el('span', { text: 'Row removed: ' + (row.name || '(no name)') }),
        el('button', { type: 'button', class: 'secondary', text: 'Undo', on: { click: function () { row.removed = false; render(); } } })
      ])
    ]);
  }

  function card(row, n) {
    var c = el('div', { class: 'card' + (row.checked ? ' checked' : ''), id: 'row-' + row.id });
    c.appendChild(el('div', { class: 'cardhead' }, [
      el('strong', { text: 'Row ' + n }),
      el('button', { type: 'button', class: 'danger', 'aria-label': 'Delete row ' + n, text: 'Delete', on: { click: function () { row.removed = true; render(); } } })
    ]));
    var cv = cropCanvas(row);
    c.appendChild(cv || el('div', { class: 'nocrop', text: row.box ? 'Could not show this row from the photo. Use “Show the whole photo” above.' : 'No picture for this row. Use “Show the whole photo” above to check it.' }));
    var g = el('div', { class: 'grid' });
    FIELDS.forEach(function (f) {
      var key = f[0], id = 'f-' + row.id + '-' + key;
      var cls = (f[2] || '') + (row.unclear.indexOf(key) >= 0 ? ' unclear' : '');
      var input = el('input', { type: 'text', id: id, value: row[key], autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false' });
      input.value = row[key];
      input.addEventListener('input', function () {
        row[key] = input.value;
        var i = row.unclear.indexOf(key); if (i >= 0) { row.unclear.splice(i, 1); wrap.classList.remove('unclear'); }
        if (row.checked) { row.checked = false; cb.checked = false; c.classList.remove('checked'); updateProgress(); }
      });
      var wrap = el('div', { class: cls }, [el('label', { for: id, text: f[1] }), input]);
      g.appendChild(wrap);
    });
    c.appendChild(g);
    if (row.second_agrees === false) {
      c.appendChild(el('div', { class: 'warnbox', text: 'A second reader read this row differently' +
        (row.second_reading ? ': “' + row.second_reading + '”' : '') + '. Check the name against the photo.' }));
    }
    var cb = el('input', { type: 'checkbox', id: 'c-' + row.id });
    cb.checked = row.checked;
    cb.addEventListener('change', function () {
      row.checked = cb.checked; c.classList.toggle('checked', row.checked); updateProgress();
    });
    c.appendChild(el('label', { class: 'check', for: 'c-' + row.id }, [cb, el('span', { text: 'Checked against photo' })]));
    return c;
  }

  function live() { return state.rows.filter(function (r) { return !r.removed; }); }

  // Tick or untick every row at once, after the rows have been compared with the photo.
  function setAll(on) {
    document.querySelectorAll('#cards input[type=checkbox]').forEach(function (cb) {
      if (cb.checked !== on) { cb.checked = on; cb.dispatchEvent(new Event('change')); }
    });
  }
  $('check-all').addEventListener('click', function () { setAll(true); });
  $('uncheck-all').addEventListener('click', function () { setAll(false); });

  function updateProgress() {
    var l = live(), done = l.filter(function (r) { return r.checked; }).length;
    var allOk = l.length > 0 && done === l.length;
    $('prog-text').textContent = l.length ? done + ' of ' + l.length + ' rows checked' : 'No rows to publish';
    $('prog-bar').style.width = (l.length ? 100 * done / l.length : 0) + '%';
    var b = $('publish-btn');
    b.disabled = !allOk;
    b.textContent = allOk ? 'Publish ' + l.length + ' rows' : 'Publish';
  }

  $('add-row').addEventListener('click', function () {
    var r = makeRow({}); state.rows.push(r); render();
    var f = $('f-' + r.id + '-name'); if (f) { f.scrollIntoView({ block: 'center' }); f.focus(); }
  });

  // ---- publish
  $('publish-btn').addEventListener('click', function () {
    showErr('pub-err', '');
    var rows = live();
    if (!rows.length || rows.some(function (r) { return !r.checked; })) return showErr('pub-err', 'Tick every row first.');
    var empty = rows.filter(function (r) { return !r.name.trim() && !r.note.trim(); }).length;
    if (empty) return showErr('pub-err', empty + ' row(s) have no name and no description. Fill one in or delete the row.');
    var body = { rows: rows.map(function (r) {
      return { row_no: r.row_no, name: r.name.trim(), age: r.age.trim(), sex: r.sex.trim(),
               place: r.place.trim(), note: r.note.trim(), box: r.box, quad: r.quad, checked: true };
    }) };
    var btn = $('publish-btn'); btn.disabled = true; btn.textContent = 'Publishing…';
    fetch('/api/postings/' + state.postingId + '/publish', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Volunteer-Code': code() },
      body: JSON.stringify(body)
    }).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok) throw new Error((res.j && (res.j.detail || res.j.error)) || 'Publishing failed. Nothing was published; try again.');
        finish(res.j);
      })
      .catch(function (e) { showErr('pub-err', typeof e.message === 'string' ? e.message : 'Publishing failed.'); updateProgress(); });
  });

  function finish(j) {
    ['s-review', 'progress', 'cards', 'review-actions'].forEach(function (id) { show($(id), false); });
    var a = j.alerts_created || 0, n = j.records || 0;
    var searches = a + ' family search' + (a === 1 ? '' : 'es');
    $('done-text').textContent = j.already
      ? 'Another visitor already published this sample list, so it was not added twice. Its ' + n + ' records are live' +
        (a ? ', and ' + searches + ' ' + (a === 1 ? 'has' : 'have') + ' an alert from it.' : '.')
      : n + ' record' + (n === 1 ? '' : 's') + ' published. ' +
        (a ? searches + ' now ' + (a === 1 ? 'has' : 'have') + ' an alert.' : 'No saved searches matched.');
    show($('tour-next'), tour);
    show($('s-done'), true); $('s-done').focus();
  }

  $('again').addEventListener('click', function () {
    if (state && state.img && state.img.blobUrl) URL.revokeObjectURL(state.img.blobUrl);
    state = null; $('cards').textContent = ''; show($('cards'), true);
    $('photo').value = ''; sampleFile = null; show($('sample-chosen'), false); show($('preview'), false); $('fullphoto').removeAttribute('src');
    ['s-photo', 's-code'].forEach(function (id) { show($(id), true); });
    show($('s-done'), false); window.scrollTo(0, 0);
  });
})();
