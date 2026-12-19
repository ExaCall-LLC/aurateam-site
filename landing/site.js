(function () {
  var root = document.documentElement;
  var theme = document.getElementById('theme');
  if (theme) theme.addEventListener('click', function () {
    var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('aurateam.theme', next); } catch (e) {}
  });
  document.querySelectorAll('[data-lang]').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('aurateam.lang', a.dataset.lang); } catch (e) {} });
  });
  var btn = document.querySelector('.menu-button'), nav = document.getElementById('main-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); } });
  }
  function copy(text, button) {
    var done = function () {
      var label = button.querySelector('span'), old = label.textContent;
      label.textContent = button.dataset.done;
      setTimeout(function () { label.textContent = old; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
  }
  document.querySelectorAll('.copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = b.dataset.copy ? document.getElementById(b.dataset.copy) : document.querySelector('[data-panel]:not([hidden])');
      if (el) copy(el.textContent, b);
    });
  });
  var tabs = document.querySelectorAll('[data-code]');
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      tabs.forEach(function (o) { o.setAttribute('aria-pressed', String(o === t)); });
      document.querySelectorAll('[data-panel]').forEach(function (p) { p.hidden = p.dataset.panel !== t.dataset.code; });
    });
  });
})();
