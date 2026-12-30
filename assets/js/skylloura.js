// farazisgiannis.com/skylloura — «Δωρεάν οικογενειακός έλεγχος κάλυψης» (Σκυλλούρα, 3 Jan 2027).
// The same way as «Πάρτε με τηλέφωνο» (callback.js): a call-back request to avrastro.com's contact endpoint, which
// stores it, e-mails the advisor and puts it in the CRM inbox as a call task. The campaign and every answer travel in
// the request's message, so they reach the e-mail and the CRM note as they are. Nothing is stored in this browser, no
// cookies are sent, and nothing is fetched until the visitor starts filling in the form.
(function () {
  var form = document.getElementById('skylloura');
  if (!form || !window.fetch) return;
  var API = form.getAttribute('data-api');
  var CAMPAIGN = 'Σκυλλούρα 2027 · Χριστουγεννιάτικη Γιορτή Σκυλλούρας 3/1/2027';
  var CONSENT = 'Συμφωνώ να επικοινωνήσει μαζί μου ο Γιάννης Φαραζής για τον έλεγχο κάλυψης. Τα στοιχεία μου δεν θα δοθούν σε τρίτους.';
  var TIMES = { 'Πρωί': 'morning', 'Απόγευμα': 'afternoon' };   // the endpoint knows morning / midday / afternoon
  var txt = {
    missing: 'Γράψτε το ονοματεπώνυμό σας και ένα τηλέφωνο, και τσεκάρετε τη συγκατάθεση.',
    phone: 'Το τηλέφωνο δεν φαίνεται σωστό. Γράψτε τα 8 ψηφία (π.χ. 99 123456) ή με +357.',
    email: 'Το email δεν φαίνεται σωστό. Διορθώστε το ή αφήστε το κενό.',
    rate: 'Έχουν σταλεί πολλά αιτήματα. Δοκιμάστε ξανά σε μία ώρα ή καλέστε στο 99 310341.',
    failed: 'Το αίτημα δεν στάλθηκε. Καλέστε στο 99 310341 ή στείλτε μήνυμα στο WhatsApp.',
    sending: 'Αποστολή…',
  };
  var status = form.querySelector('.status'), submit = form.querySelector('button[type=submit]');
  var done = document.querySelector('[data-sky-done]');
  var state = { token: '', at: 0, loading: null };
  function show(kind, text) { status.className = 'status ' + kind; status.textContent = text; }
  function call(path, body) {
    var headers = { 'X-Vero-Lang': 'el' };
    if (body) headers['Content-Type'] = 'application/json';
    return fetch(API + path, { method: body ? 'POST' : 'GET', headers: headers, body: body ? JSON.stringify(body) : undefined, credentials: 'omit', cache: 'no-store', mode: 'cors' })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (b) { return { ok: r.ok, status: r.status, b: b }; }); });
  }
  function token() {
    state.loading = call('/form-token').then(function (r) { if (!r.ok || !r.b.token) throw new Error('token'); state.token = r.b.token; state.at = Date.now(); });
    return state.loading;
  }
  form.addEventListener('focusin', function () { if (!state.loading) token().catch(function () { state.loading = null; }); });

  function picked(name) { return Array.prototype.map.call(form.querySelectorAll('input[name=' + name + ']:checked'), function (i) { return i.value; }); }
  function stamp(d) { function p(n) { return (n < 10 ? '0' : '') + n; } return p(d.getDate()) + '/' + p(d.getMonth() + 1) + '/' + d.getFullYear() + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()); }

  function send(data, retried) {
    var wait = Math.max(0, 2500 - (Date.now() - state.at));
    return new Promise(function (ok) { setTimeout(ok, wait); }).then(function () {
      data.form_token = state.token;
      return call('/contact', data);
    }).then(function (r) {
      if (r.ok && r.b.ok) {
        form.hidden = true;
        if (done) { done.hidden = false; done.focus(); }
        return;
      }
      var code = r.b && r.b.code;
      if (!retried && (code === 'vero_form_expired' || code === 'vero_too_fast')) return token().then(function () { return send(data, true); });
      if (r.status === 429) return show('err', txt.rate);
      var f = r.b && r.b.data && r.b.data.fields;
      if (f && f.phone) return show('err', txt.phone);
      if (f && f.email) return show('err', txt.email);
      show('err', txt.failed);
    });
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var f = form.elements;
    var name = f.name.value.trim(), phone = f.phone.value.trim(), email = f.email.value.trim();
    if (name.length < 2 || !phone || !f.privacy.checked) return show('err', txt.missing);
    var digits = phone.replace(/[\s().-]/g, '').replace(/^00/, '+');
    if (!/^(\+357)?\d{8}$/.test(digits)) return show('err', txt.phone);
    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return show('err', txt.email);
    var kids = picked('children')[0] || '', ages = f.ages.value.trim(), want = picked('interest'), when = picked('when')[0] || '';
    var comment = f.comment.value.trim();
    var lines = [CAMPAIGN];
    if (kids) lines.push('Παιδιά: ' + kids);
    if (ages) lines.push('Ηλικίες παιδιών: ' + ages);
    if (want.length) lines.push('Ενδιαφέρει: ' + want.join(', '));
    if (when) lines.push('Πότε να καλέσω: ' + when);
    if (comment) lines.push('Σχόλιο: ' + comment);
    lines.push('Συγκατάθεση (' + stamp(new Date()) + '): «' + CONSENT + '»');
    var data = {
      kind: 'callback', name: name, phone: phone, email: email, topic: 'children', best_time: TIMES[when] || '',
      message: lines.join('\n'), privacy: true, vc_hp_x: f.vc_hp_x.value,
      source: location.origin + location.pathname + (form.getAttribute('data-source-tag') || ''),
    };
    var label = submit.innerHTML; submit.disabled = true; submit.textContent = txt.sending; status.className = 'status';
    (state.token ? Promise.resolve() : (state.loading || token())).then(function () { return send(data, false); })
      .catch(function () { show('err', txt.failed); })
      .then(function () { submit.disabled = false; submit.innerHTML = label; });
  });
})();

// Numbers that run up (or down) to their new value; with «reduce motion» they simply change.
var skyCount = (function () {
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  return function (el, to, fmt) {
    var from = typeof el._v === 'number' ? el._v : 0; el._v = to;
    if (el._raf) cancelAnimationFrame(el._raf);
    if (calm || !window.requestAnimationFrame || from === to) { el.textContent = fmt(to); return; }
    var t0 = null;
    function step(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / 650), e = 1 - Math.pow(1 - k, 3);
      el.textContent = fmt(Math.round(from + (to - from) * e));
      if (k < 1) el._raf = requestAnimationFrame(step);
    }
    el._raf = requestAnimationFrame(step);
  };
})();

// «Ο κουμπαράς των ονείρων»: the child picks a dream and a weekly coin, and sees what the money box will hold.
// Plain sums of what the child puts in (the first euro is already inside); nothing is stored or sent anywhere.
(function () {
  var box = document.querySelector('[data-sky-play]');
  if (!box) return;
  var result = box.querySelector('[data-sky-result]'), line = box.querySelector('[data-sky-line]');
  var can = document.querySelector('[data-sky-can]');
  var dream = '', week = 1;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function sum(years) { return 1 + week * 52 * years; }
  function euro(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' €'; }
  function drop() {
    if (!can || calm) return;
    var c = document.createElement('span'); c.className = 'sky-coin'; c.setAttribute('aria-hidden', 'true');
    can.appendChild(c); setTimeout(function () { if (c.parentNode) c.parentNode.removeChild(c); }, 1000);
  }
  function show() {
    var top = sum(5);
    [1, 3, 5].forEach(function (y) {
      skyCount(box.querySelector('[data-sky-sum="' + y + '"]'), sum(y), euro);
      box.querySelector('[data-sky-bar="' + y + '"]').style.width = Math.max(4, Math.round(sum(y) / top * 100)) + '%';
    });
    line.textContent = '';
    line.appendChild(document.createTextNode('Με ' + week + ' € την εβδομάδα' + (dream ? ' ' + dream : '') + ', σε έναν χρόνο ο κουμπαράς σου θα έχει '));
    var b = document.createElement('b'); b.textContent = euro(sum(1)); line.appendChild(b); line.appendChild(document.createTextNode('.'));
    result.hidden = false;
  }
  box.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.sky-chip') : null;
    if (!t) return;
    var group = t.parentNode.querySelectorAll('.sky-chip');
    for (var i = 0; i < group.length; i++) group[i].setAttribute('aria-pressed', group[i] === t ? 'true' : 'false');
    if (t.hasAttribute('data-dream')) dream = t.getAttribute('data-dream');
    if (t.hasAttribute('data-week')) { week = parseInt(t.getAttribute('data-week'), 10) || 1; if (own) { own.value = ''; own.parentNode.classList.remove('is-on'); } }
    drop(); show();
  });
  var own = box.querySelector('[data-sky-own]');
  if (own) own.addEventListener('input', function () {
    var v = Math.floor(Number(own.value));
    if (!(v >= 1)) return;
    week = Math.min(v, 500);
    var coins = box.querySelectorAll('[data-week]');
    for (var i = 0; i < coins.length; i++) coins[i].setAttribute('aria-pressed', 'false');
    own.parentNode.classList.add('is-on'); show();
  });
  show();

  // «Η κάρτα του στόχου μου»: how many weeks until the dream, and a card with one star per week to colour in.
  // Drawn in this browser on a canvas; the name is never stored or sent.
  var goal = document.querySelector('[data-sky-goal]');
  if (!goal) return;
  var gName = goal.querySelector('[data-goal-name]'), gCost = goal.querySelector('[data-goal-cost]'), gLine = goal.querySelector('[data-goal-line]');
  var gCard = goal.querySelector('[data-goal-card]'), gImg = goal.querySelector('[data-goal-img]'), gSave = goal.querySelector('[data-goal-save]');
  var cardDream = '';
  function weeks() { var c = Math.floor(Number(gCost.value)); return c >= 2 ? Math.ceil((Math.min(c, 5000) - 1) / week) : 0; }
  function span(w) {
    if (w <= 8) return '';
    if (w < 52) return ', δηλαδή περίπου ' + Math.round(w / 4.345) + ' μήνες';
    var y = Math.round(w / 52 * 2) / 2;
    return ', δηλαδή περίπου ' + String(y).replace('.', ',') + (y === 1 ? ' χρόνο' : ' χρόνια');
  }
  function goalLine() {
    var w = weeks();
    if (!w) { gLine.textContent = 'Διάλεξε πιο πάνω πόσα θα ρίχνεις κάθε εβδομάδα και γράψε εδώ πόσο κοστίζει το όνειρό σου.'; return; }
    gLine.textContent = '';
    gLine.appendChild(document.createTextNode('Με ' + week + ' € την εβδομάδα θα το φτάσεις σε '));
    var b = document.createElement('b'); b.textContent = w + (w === 1 ? ' εβδομάδα' : ' εβδομάδες'); gLine.appendChild(b);
    gLine.appendChild(document.createTextNode(span(w) + '.'));
  }
  function star(x, cx, cy, r, fill) {
    x.beginPath();
    for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * 0.45 : r; x[i ? 'lineTo' : 'moveTo'](cx + q * Math.cos(a), cy + q * Math.sin(a)); }
    x.closePath(); if (fill) { x.fillStyle = fill; x.fill(); } else x.stroke();
  }
  function draw() {
    var W = 1080, H = 1350, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var x = cv.getContext('2d'), g = x.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0a1630'); g.addColorStop(0.6, '#142a4c'); g.addColorStop(1, '#24447f'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    var seed = 7; function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    for (var i = 0; i < 150; i++) { x.globalAlpha = 0.35 + rnd() * 0.6; x.fillStyle = rnd() > 0.8 ? '#f7dc8b' : '#fff'; x.beginPath(); x.arc(rnd() * W, rnd() * H * 0.7, 1 + rnd() * 2.2, 0, 7); x.fill(); }
    x.globalAlpha = 1;
    var serif = (getComputedStyle(gLine).fontFamily || 'Georgia') + ', Georgia, serif', sans = (getComputedStyle(document.body).fontFamily || 'Arial') + ', Arial, sans-serif';
    x.textAlign = 'center'; x.fillStyle = '#f7dc8b'; x.font = '600 30px ' + sans; x.fillText('Σ Κ Υ Λ Λ Ο Υ Ρ Α   2 0 2 7', W / 2, 96);
    x.fillStyle = '#fff'; x.font = '64px ' + serif; x.fillText('Ο κουμπαράς των ονείρων', W / 2, 190);
    var name = (gName.value || '').replace(/\s+/g, ' ').trim().slice(0, 18);
    x.fillStyle = '#f7dc8b'; x.font = '112px ' + serif; x.fillText(name || 'Το όνειρό μου', W / 2, 340);
    x.fillStyle = '#e9eef7'; x.font = '44px ' + serif; x.fillText('Μαζεύω για ' + (cardDream || 'το όνειρό μου'), W / 2, 420);
    var w = weeks(), cost = Math.min(Math.floor(Number(gCost.value)) || 0, 5000);
    x.font = '600 36px ' + sans; x.fillStyle = '#fff';
    x.fillText((cost ? 'Στόχος ' + euro(cost) + '  ·  ' : '') + week + ' € κάθε εβδομάδα' + (w ? '  ·  ' + w + (w === 1 ? ' εβδομάδα' : ' εβδομάδες') : ''), W / 2, 500);
    var n = w ? Math.min(w, 60) : 52, cols = n <= 24 ? 6 : n <= 40 ? 8 : 10, rows = Math.ceil(n / cols), cell = Math.min(92, (W - 200) / cols), r = cell * 0.34;
    var top = 580 + (620 - rows * cell) / 2, left = (W - cols * cell) / 2;
    x.strokeStyle = '#f7dc8b'; x.lineWidth = 4; x.lineJoin = 'round';
    for (var k = 0; k < n; k++) { var cx = left + (k % cols + 0.5) * cell, cy = top + (Math.floor(k / cols) + 0.5) * cell; if (k === 0) star(x, cx, cy, r, '#f7dc8b'); else star(x, cx, cy, r); }
    x.fillStyle = '#cfd9ea'; x.font = '32px ' + sans;
    x.fillText('Χρωμάτισε ένα αστέρι κάθε φορά που ρίχνεις το νόμισμα της εβδομάδας.', W / 2, 1238);
    x.fillStyle = '#f7dc8b'; x.font = 'italic 40px ' + serif; x.fillText('Κάθε μεγάλο όνειρο ξεκινά με το πρώτο ευρώ.', W / 2, 1300);
    return cv.toDataURL('image/png');
  }
  box.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('[data-card]') : null;
    if (t) cardDream = t.getAttribute('data-card');
    goalLine();
  });
  if (own) own.addEventListener('input', goalLine);
  gCost.addEventListener('input', goalLine);
  goal.querySelector('[data-goal-make]').addEventListener('click', function () {
    var go = function () { var url = draw(); gImg.src = url; gSave.href = url; gCard.hidden = false; };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(go, go); else go();
  });
})();

// The three tabs (children, parents, the gifts). Without scripts every part simply shows one under the other.
(function () {
  var nav = document.querySelector('[data-sky-tabs]');
  if (!nav) return;
  var tabs = nav.querySelectorAll('[data-sky-tab]'), panels = document.querySelectorAll('[data-sky-panel]');
  function show(name) {
    for (var i = 0; i < panels.length; i++) panels[i].hidden = panels[i].getAttribute('data-sky-panel') !== name;
    for (var k = 0; k < tabs.length; k++) { var on = tabs[k].getAttribute('data-sky-tab') === name; tabs[k].setAttribute('aria-selected', on ? 'true' : 'false'); if (on) tabs[k].setAttribute('aria-current', 'true'); else tabs[k].removeAttribute('aria-current'); }
  }
  function panelOf(id) {
    var el = id ? document.getElementById(id) : null;
    if (!el) return null;
    var p = el.closest ? el.closest('[data-sky-panel]') : null;
    return p ? { name: p.getAttribute('data-sky-panel'), el: el, isPanel: p === el } : null;
  }
  function go(id, smooth) {
    var t = panelOf(id);
    if (!t) return false;
    show(t.name);
    // bring the start of what was asked for just under the sticky header and the tabs
    var stick = (parseInt(getComputedStyle(nav).top, 10) || 0) + nav.offsetHeight;
    var y = t.el.getBoundingClientRect().top + window.pageYOffset - stick - (t.isPanel ? 0 : 12);
    window.scrollTo({ top: Math.max(0, y), behavior: smooth ? 'smooth' : 'auto' });
    if (window.history && history.replaceState) history.replaceState(null, '', '#' + id);
    return true;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    if (id && go(id, true)) e.preventDefault();
  });
  window.addEventListener('hashchange', function () { go((location.hash || '').slice(1), false); });
  var first = (location.hash || '').slice(1);
  if (!(first && panelOf(first))) show('paidia'); else { show(panelOf(first).name); if (!panelOf(first).isPanel) setTimeout(function () { go(first, false); }, 60); }
})();

// «Τι κάνει ο χρόνος» (for the parents): a monthly amount until the child turns 18, shown as what was paid in and what
// it would be at a hypothetical yearly return the parent picks. An illustration, not a forecast or a product; the page
// says so under the result. Paid at the end of each month, compounded monthly. Nothing is stored or sent anywhere.
(function () {
  var box = document.querySelector('[data-sky-calc]');
  if (!box) return;
  var out = box.querySelector('[data-calc-out]'), own = box.querySelector('[data-calc-own]');
  var age = 3, month = 50, rate = 4;
  function euro(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' €'; }
  function q(sel) { return box.querySelector(sel); }
  function show() {
    var years = 18 - age, n = years * 12, paid = month * n, i = rate / 100 / 12;
    var grown = i ? month * (Math.pow(1 + i, n) - 1) / i : paid;
    q('[data-calc-when]').textContent = 'Σε ' + years + ' χρόνια, όταν το παιδί γίνει 18:';
    skyCount(q('[data-calc-paid]'), Math.round(paid), euro);
    skyCount(q('[data-calc-grown]'), Math.round(grown), euro);
    skyCount(q('[data-calc-gain]'), Math.round(grown - paid), euro);
    // one column per year: what was paid in (below) and what time would have added (above)
    var chart = q('[data-calc-chart]'); chart.textContent = '';
    for (var y = 1; y <= years; y++) {
      var py = month * 12 * y, gy = i ? month * (Math.pow(1 + i, 12 * y) - 1) / i : py;
      var col = document.createElement('div'); col.className = 'sky-chart__col';
      var a = document.createElement('b'); a.className = 'is-gain'; a.style.height = ((gy - py) / grown * 100).toFixed(2) + '%';
      var b2 = document.createElement('b'); b2.style.height = (py / grown * 100).toFixed(2) + '%';
      var lab = document.createElement('span'); lab.textContent = (y === 1 || y === years || (age + y) % 3 === 0) ? String(age + y) : '';
      col.appendChild(a); col.appendChild(b2); col.appendChild(lab); chart.appendChild(col);
    }
    q('[data-calc-label]').textContent = rate ? 'Με υποθετική απόδοση ' + rate + '% τον χρόνο' : 'Χωρίς καμία απόδοση';
    q('[data-calc-bar="paid"]').style.width = (paid / grown * 100).toFixed(2) + '%';
    q('[data-calc-bar="grown"]').style.width = ((grown - paid) / grown * 100).toFixed(2) + '%';
    q('[data-calc-more]').textContent = rate ? 'Οι αριθμοί κάτω από τις στήλες είναι η ηλικία του παιδιού. Όσο πιο νωρίς ξεκινά κανείς, τόσο μεγαλύτερο γίνεται το χρυσό κομμάτι.' : 'Οι αριθμοί κάτω από τις στήλες είναι η ηλικία του παιδιού.';
    out.hidden = false;
  }
  function press(t) {
    var group = t.parentNode.querySelectorAll('.sky-chip');
    for (var k = 0; k < group.length; k++) group[k].setAttribute('aria-pressed', group[k] === t ? 'true' : 'false');
  }
  box.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.sky-chip') : null;
    if (!t) return;
    press(t);
    if (t.hasAttribute('data-age')) age = parseInt(t.getAttribute('data-age'), 10) || 0;
    if (t.hasAttribute('data-rate')) rate = parseInt(t.getAttribute('data-rate'), 10) || 0;
    if (t.hasAttribute('data-month')) { month = parseInt(t.getAttribute('data-month'), 10) || 50; if (own) { own.value = ''; own.parentNode.classList.remove('is-on'); } }
    show();
  });
  if (own) own.addEventListener('input', function () {
    var v = Math.floor(Number(own.value));
    if (!(v >= 1)) return;
    month = Math.min(v, 5000);
    var chips = box.querySelectorAll('[data-month]');
    for (var k = 0; k < chips.length; k++) chips[k].setAttribute('aria-pressed', 'false');
    own.parentNode.classList.add('is-on'); show();
  });
  show();
})();

// Parts rise gently into view as the visitor reaches them, and «Στείλτε τη σελίδα» opens the phone's own share sheet
// (or copies the address). Nothing is sent by the page itself.
(function () {
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var parts = document.querySelectorAll('.sky-dream__pic, .sky-dream__text, .sky-goal__box, #gramma .sky-note, .sky-panel .booklet-steps li, .sky-calc, .sky-gift, .sky-gifts__church, .sky-check');
  if (!calm && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    for (var i = 0; i < parts.length; i++) { parts[i].classList.add('sky-rise'); io.observe(parts[i]); }
    // a part inside a tab that was hidden has no size; when its tab opens, let it in
    document.addEventListener('click', function () { setTimeout(function () {
      for (var k = 0; k < parts.length; k++) if (parts[k].offsetParent && parts[k].getBoundingClientRect().top < window.innerHeight) parts[k].classList.add('is-in');
    }, 80); });
  }
  var share = document.querySelector('[data-sky-share]');
  if (share) {
    var url = location.origin + location.pathname, can = !!navigator.share || !!(navigator.clipboard && navigator.clipboard.writeText);
    if (can) share.hidden = false;
    share.addEventListener('click', function () {
      if (navigator.share) { navigator.share({ title: document.title, text: 'Με αγάπη για τη Σκυλλούρα', url: url }).catch(function () {}); return; }
      navigator.clipboard.writeText(url).then(function () { var t = share.textContent; share.textContent = 'Η διεύθυνση αντιγράφηκε'; setTimeout(function () { share.textContent = t; }, 2200); }, function () {});
    });
  }
})();
