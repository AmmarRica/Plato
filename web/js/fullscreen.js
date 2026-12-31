/* "Full screen" for phones and tablets: hides the browser's address bar and buttons. The same file in every child.
   Adds one line at the end of the menu (the bottom tab bar, or its "More" list). Load it after the scripts that build the menu.
   Not shown with a mouse, nor where the browser can't do it (iPhone).
   Phones drop out of full screen when a page reloads, and only a tap may start it: after a reload the first tap brings it back. */
(function () {
  var root = document.documentElement, KEY = 'fullscreen';
  var nav = document.querySelector('.sidebar .nav-more') || document.querySelector('.sidebar nav');
  if (!nav || !root.requestFullscreen || !document.fullscreenEnabled) return;

  var tab = document.createElement('a'), touch = matchMedia('(max-width: 760px), (hover: none) and (pointer: coarse)');
  tab.id = 'fullscreenTab';
  tab.tabIndex = 0;
  tab.setAttribute('role', 'button');
  tab.style.cursor = 'pointer';
  nav.insertBefore(tab, nav.querySelector('.nav-theme'));      // Aiden: its Theme button stays last

  function on() { return !!document.fullscreenElement; }
  function remember(yes) { try { yes ? sessionStorage.setItem(KEY, '1') : sessionStorage.removeItem(KEY); } catch (e) { /* private window */ } }
  function wanted() { try { return sessionStorage.getItem(KEY) === '1'; } catch (e) { return false; } }
  function enter() { return root.requestFullscreen({ navigationUI: 'hide' }).then(function () { remember(true); }, function () { /* the browser said no */ }); }
  function draw() {
    var label = on() ? 'Exit full screen' : 'Full screen';
    tab.style.display = touch.matches ? '' : 'none';
    tab.title = label;
    tab.setAttribute('aria-label', label);
    tab.innerHTML = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' +
      (on() ? 'M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5' : 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5') + '"/></svg><span>' + (on() ? 'Exit full' : label) + '</span>';
    tab.lastChild.style.fontSize = 'inherit';      // Aiden's narrow menu has its own size for a span
  }

  tab.addEventListener('click', function (e) {
    e.preventDefault();
    document.body.classList.remove('nav-open');
    if (on()) document.exitFullscreen(); else enter();
  });
  tab.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tab.click(); } });
  document.addEventListener('fullscreenchange', function () { if (!on()) remember(false); draw(); });
  touch.addEventListener('change', draw);
  if (wanted()) window.addEventListener('click', function again(e) {
    if (on() || !wanted()) return window.removeEventListener('click', again);
    if (!tab.contains(e.target)) enter();
  });
  draw();
})();
