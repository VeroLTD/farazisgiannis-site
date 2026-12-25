// farazisgiannis.com — the film's own page (/liga-vimata-piso/), 25 Dec 2026.
// The film «Λίγα βήματα πίσω» plays from 25 December 2026, 09:00 Cyprus time (07:00 UTC); before that the page shows its
// cover and one line. The call-back form on the page says who is asking (grandparent, parent, other relative) through
// the request's source address, which callback.js reads from data-source-tag when the form is sent.
(function () {
  var v = document.getElementById('film-v'), box = document.getElementById('film-box'), play = document.getElementById('film-play');
  if (v && box) {
    var opens = Date.UTC(2026, 11, 25, 7, 0, 0);
    var open = function () { v.src = v.getAttribute('data-src'); v.controls = true; box.classList.add('is-open'); };
    var left = opens - Date.now();
    if (left <= 0) open(); else setTimeout(open, left);
    v.addEventListener('play', function () { box.classList.add('is-playing'); });
    if (play) play.addEventListener('click', function () { var p = v.play(); if (p && p.catch) p.catch(function () {}); });
  }
  var form = document.getElementById('callback');
  if (form) form.addEventListener('change', function (e) {
    var t = e.target;
    if (t && t.name === 'who' && t.checked) form.setAttribute('data-source-tag', '#tainia-' + t.value);
  });
})();
