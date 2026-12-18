/* New-version toast (D-012): remember the version this page loaded with, ask our own
   server every few minutes and when the tab comes back, and offer a Refresh when it changed.
   Never reloads by itself; server down = say nothing. */
(function () {
  'use strict';
  var Plato = window.Plato, util = Plato.util;
  var CHECK_EVERY = 5 * 60 * 1000;
  var loaded = null, dismissed = null, shown = null, dirty = false;

  function fetchVersion() {
    return fetch('/healthz', { cache: 'no-store' })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) { return data && data.version ? String(data.version) : null; })
      .catch(function () { return null; });
  }

  function hide() {
    var el = document.getElementById('version-toast');
    if (el) el.remove();
    shown = null;
  }

  function show(version) {
    if (shown === version) return;
    hide();
    var el = document.createElement('div');
    el.id = 'version-toast';
    el.innerHTML = '<span class="toast version-toast">New version ' + util.esc(version) + ' is ready. ' +
      '<button type="button" class="btn btn-primary btn-xs" data-act="version-refresh">Refresh</button>' +
      '<button type="button" class="close" data-act="version-dismiss" title="Close" aria-label="Close">&times;</button></span>';
    document.getElementById('toast-root').appendChild(el);
    shown = version;
  }

  function check() {
    fetchVersion().then(function (v) {
      if (!v) return;                                  // server down: D-011 handles that
      if (!loaded) {
        loaded = v;
        var side = document.getElementById('side-version');      // D-011: version at the bottom of the sidebar
        if (side) side.textContent = v.split(' ')[0];
        if (side) side.title = v;
        return;
      }
      if (v !== loaded && v !== dismissed) show(v);
      else if (v === loaded) hide();
    });
  }

  /* Unsaved changes: something typed into a form that hasn't been submitted yet. */
  document.addEventListener('input', function (ev) { if (ev.target.closest && ev.target.closest('form')) dirty = true; });
  document.addEventListener('submit', function () { dirty = false; }, true);

  Plato.actions['version-refresh'] = function () {
    var editing = dirty && document.querySelector('form');
    if (editing && !confirm('You have changes that are not saved yet. Refresh anyway and lose them?')) return;
    location.reload();
  };
  Plato.actions['version-dismiss'] = function () { dismissed = shown; hide(); };

  Plato.version = { current: function () { return loaded; }, check: check };

  check();
  setInterval(check, CHECK_EVERY);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) check(); });
})();
