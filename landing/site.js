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

  // Sign-up request form: collects details only (no account is created); posts JSON to the public API.
  var dlg = document.getElementById('signup');
  var form = document.getElementById('signup-form');
  if (form) {
    var cfg = JSON.parse(document.getElementById('signup-config').textContent);
    var sel = document.getElementById('su-country');
    var CODES = 'AF AL DZ AD AO AG AR AM AU AT AZ BS BH BD BB BY BE BZ BJ BT BO BA BW BR BN BG BF BI CV KH CM CA CF TD CL CN CO KM CG CD CR CI HR CU CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FJ FI FR GA GM GE DE GH GR GD GT GN GW GY HT HN HU IS IN ID IR IQ IE IL IT JM JP JO KZ KE KI KW KG LA LV LB LS LR LY LI LT LU MG MW MY MV ML MT MH MR MU MX FM MD MC MN ME MA MZ MM NA NR NP NL NZ NI NE NG KP MK NO OM PK PW PS PA PG PY PE PH PL PT QA RO RU RW KN LC VC WS SM ST SA SN RS SC SL SG SK SI SB SO ZA KR SS ES LK SD SR SE CH SY TW TJ TZ TH TL TG TO TT TN TR TM TV UG UA AE GB US UY UZ VU VA VE VN YE ZM ZW'.split(' ');
    try {
      var names = new Intl.DisplayNames([cfg.lang], { type: 'region' });
      CODES.map(function (c) { return [c, names.of(c) || c]; })
        .sort(function (a, b) { return a[1].localeCompare(b[1], cfg.lang); })
        .forEach(function (p) { var o = document.createElement('option'); o.value = p[0]; o.textContent = p[1]; sel.appendChild(o); });
    } catch (e) { CODES.forEach(function (c) { var o = document.createElement('option'); o.value = c; o.textContent = c; sel.appendChild(o); }); }
    var formView = document.getElementById('signup-form-view'), thanks = document.getElementById('signup-thanks');
    var errBox = document.getElementById('signup-error'), submit = document.getElementById('su-submit');
    function reset() { formView.hidden = false; thanks.hidden = true; errBox.hidden = true; }
    // The Sign up buttons are real links to /signup/ (plain page). Where <dialog> works, the dialog takes over.
    if (dlg && dlg.showModal) {
      document.querySelectorAll('a[data-signup]').forEach(function (b) {
        b.addEventListener('click', function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
          e.preventDefault(); reset(); dlg.showModal();
        });
      });
      dlg.querySelectorAll('[data-close]').forEach(function (b) { b.addEventListener('click', function () { dlg.close(); }); });
      dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    }
    function fail(id, msg) { var f = document.getElementById(id), e = document.getElementById(id + '-err'); e.textContent = msg; e.hidden = false; f.setAttribute('aria-invalid', 'true'); f.setAttribute('aria-describedby', id + '-err'); return f; }
    function clear() { form.querySelectorAll('[aria-invalid]').forEach(function (f) { f.removeAttribute('aria-invalid'); f.removeAttribute('aria-describedby'); }); form.querySelectorAll('.at-error-text').forEach(function (e) { e.hidden = true; }); }
    var FIELD = { name: 'su-name', email: 'su-email', company: 'su-company', country: 'su-country', phone: 'su-phone', goal: 'su-build', use_case: 'su-build' };
    var LIMITS = { 'su-name': [2, 120], 'su-company': [2, 160], 'su-build': [10, 1000] };
    function range(id) { return cfg.range.replace('{min}', LIMITS[id][0]).replace('{max}', LIMITS[id][1]); }
    function showError(t) { document.getElementById('signup-error-title').textContent = t[0]; document.getElementById('signup-error-text').textContent = t[1]; errBox.hidden = false; errBox.scrollIntoView({ block: 'nearest' }); }
    // 422 details: a list of {field|param|loc, message} (or a map field -> message). Returns the first field it could mark.
    function mapDetails(details) {
      var items = [], first = null;
      if (Array.isArray(details)) items = details; else if (details && typeof details === 'object') items = Object.keys(details).map(function (k) { return { field: k, message: details[k] }; });
      items.forEach(function (it) {
        var key = it.field || it.param || it.name || (Array.isArray(it.loc) ? it.loc[it.loc.length - 1] : it.loc);
        var id = FIELD[String(key || '').split('.').pop()];
        if (id) { var f = fail(id, typeof it.message === 'string' ? it.message : cfg.required); first = first || f; }
      });
      return first;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault(); clear(); errBox.hidden = true;
      var v = function (id) { return document.getElementById(id).value.trim(); }, first = null, bad;
      Object.keys(LIMITS).forEach(function (id) { var n = v(id).length; if (n < LIMITS[id][0] || n > LIMITS[id][1]) { bad = fail(id, n ? range(id) : cfg.required); first = first || bad; } });
      if (!v('su-country')) { bad = fail('su-country', cfg.required); first = first || bad; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v('su-email'))) { bad = fail('su-email', v('su-email') ? cfg.email : cfg.required); first = first || bad; }
      var phone = v('su-phone').replace(/[\s().-]/g, '').replace(/^00/, '+');
      if (phone && !/^\+\d{7,15}$/.test(phone)) { bad = fail('su-phone', cfg.phone); first = first || bad; }
      if (!document.getElementById('su-consent').checked) { var ce = document.getElementById('su-consent-err'); ce.textContent = cfg.consent; ce.hidden = false; first = first || document.getElementById('su-consent'); }
      if (first) { first.focus(); return; }
      var body = { name: v('su-name'), email: v('su-email'), company: v('su-company'), country: v('su-country'), goal: v('su-build'), consent: true, website: document.getElementById('su-hp').value, language: cfg.lang };
      if (phone) body.phone = phone;
      submit.disabled = true; submit.textContent = cfg.sending;
      var ctl = new AbortController(), timer = setTimeout(function () { ctl.abort(); }, 15000);
      fetch(cfg.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: ctl.signal, credentials: 'omit' })
        .then(function (r) {
          if (r.status === 201 || r.ok) { formView.hidden = true; thanks.hidden = false; thanks.focus(); form.reset(); return; }
          if (r.status === 422) {
            return r.json().catch(function () { return {}; }).then(function (b) {
              var err = (b && b.error) || {}, f = mapDetails(err.details);
              showError(cfg.e422);
              if (!f && err.message) document.getElementById('signup-error-text').textContent += ' ' + err.message;
              if (f) f.focus();
            });
          }
          if (r.status === 429) {
            var s = parseInt(r.headers.get('Retry-After'), 10);
            showError([cfg.e429[0], s > 0 ? cfg.e429[1].replace('{s}', s) : cfg.e429[2]]);
            if (s > 0) { submit.dataset.hold = '1'; setTimeout(function () { delete submit.dataset.hold; submit.disabled = false; }, Math.min(s, 600) * 1000); }
            return;
          }
          if (r.status === 503) { showError(cfg.e503); return; }
          showError(cfg.e0);
        })
        .catch(function () { showError(cfg.e0); })
        .then(function () { clearTimeout(timer); submit.textContent = cfg.submit; submit.disabled = !!submit.dataset.hold; });
    });
  }
})();
