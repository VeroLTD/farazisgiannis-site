// «Ο απολογισμός» (/2027/): on a wide screen show the horizontal film, when the page names one (data-h); phones keep the vertical one.
(function () {
  var v = document.getElementById('ny-v'); if (!v) return;
  var h = v.getAttribute('data-h');
  if (h && window.matchMedia && window.matchMedia('(min-width: 860px) and (min-aspect-ratio: 1/1)').matches) {
    v.poster = v.getAttribute('data-h-poster') || v.poster; v.src = h; v.width = 1920; v.height = 1080;
    var head = v.closest ? v.closest('.ny-head') : null; if (head) head.classList.add('is-wide');
  }
})();
