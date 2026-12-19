/* Runs in <head>, before first paint: applies the saved (or system) theme and the saved language. Loaded as a file so
   the page needs no inline script (CSP script-src 'self'). */
(function () {
  try {
    var h = document.documentElement, t = localStorage.getItem('aurateam.theme');
    if (!t) t = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    h.dataset.theme = t;
    var to = { '/': '/ar/', '/signup/': '/ar/signup/' }[location.pathname];
    if (to && h.lang === 'en' && localStorage.getItem('aurateam.lang') === 'ar' && !location.hash) location.replace(to);
  } catch (e) {}
})();
