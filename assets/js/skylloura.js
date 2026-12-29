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
      box.querySelector('[data-sky-sum="' + y + '"]').textContent = euro(sum(y));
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
    q('[data-calc-paid]').textContent = euro(paid);
    q('[data-calc-grown]').textContent = euro(grown);
    q('[data-calc-label]').textContent = rate ? 'Με υποθετική απόδοση ' + rate + '% τον χρόνο' : 'Χωρίς καμία απόδοση';
    q('[data-calc-bar="paid"]').style.width = Math.round(paid / grown * 100) + '%';
    q('[data-calc-bar="grown"]').style.width = '100%';
    q('[data-calc-more]').textContent = rate ? 'Η διαφορά, ' + euro(grown - paid) + ', είναι ό,τι θα είχε προσθέσει ο χρόνος σε αυτό το παράδειγμα. Όσο πιο νωρίς ξεκινά κανείς, τόσο μεγαλύτερη γίνεται.' : '';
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
