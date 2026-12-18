/* Aiden box in Settings: Want-to-try places are sent to Aiden as stories (server side, plato/aiden.py). */
(function () {
  'use strict';
  var Plato = window.Plato, util = Plato.util, esc = util.esc;

  function html(s) {
    if (!s.configured) {
      return '<b>Aiden</b><p class="muted">Off. Put <code>AIDEN_URL</code> and <code>AIDEN_TOKEN</code> (Plato\'s write token from Aiden &gt; Settings &gt; People) ' +
        'in Plato\'s settings to send every “Want to try” place to Aiden as a story.</p>';
    }
    return '<b>Aiden</b><p>Every “Want to try” place goes to Aiden as a story for you. ' +
      s.sent_total + ' sent so far, ' + s.pending + ' waiting.' +
      (s.last_run ? '<br><span class="muted small">Last check ' + esc(util.fmtDateTime(s.last_run)) + '</span>' : '') + '</p>' +
      (s.last_error ? '<div class="alert alert-warning">' + esc(s.last_error) + '. Plato tries again by itself.</div>' : '') +
      '<button type="button" class="btn btn-default btn-sm" data-act="aiden-sync">Send now</button>';
  }
  function fill(s) { var box = document.getElementById('aiden-box'); if (box) box.innerHTML = html(s); }

  Plato.aiden = {
    box: function () { return '<div class="aiden-box" id="aiden-box"><span class="muted">Checking Aiden…</span></div>'; },
    load: function () {
      if (Plato.store.mode !== 'server') { fill({ configured: false }); return; }
      util.api('GET', '/api/aiden').then(fill).catch(function () {
        var box = document.getElementById('aiden-box'); if (box) box.innerHTML = '<span class="muted">Aiden status needs the Plato server.</span>';
      });
    }
  };
  Plato.actions['aiden-sync'] = function (el) {
    el.disabled = true;
    Plato.store.flush().then(function () { return util.api('POST', '/api/aiden/sync'); }).then(function (s) {
      fill(s);
      var r = s.result || {};
      Plato.toast(r.error ? r.error : 'Sent ' + r.sent + (r.sent === 1 ? ' place' : ' places') + ' to Aiden', r.error ? 'error' : 'success');
    }).catch(function (err) { el.disabled = false; Plato.toast('Aiden: ' + err.message, 'error'); });
  };
})();
