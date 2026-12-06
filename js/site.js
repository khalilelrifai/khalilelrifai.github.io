// ABR Pro Towing — mobile menu + form submit state
(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
  }
  document.querySelectorAll('.tow-form').forEach(function (f) {
    f.addEventListener('submit', function () {
      var b = f.querySelector('button[type="submit"]');
      if (b) { b.disabled = true; b.textContent = 'Sending…'; }
    });
  });

  if (location.origin === 'https://abrprotowing.com' && window.crypto?.randomUUID) {
    const lastClick = new Map();
    document.addEventListener('click', function (event) {
      if (!event.isTrusted || !(event.target instanceof Element)) return;
      const link = event.target.closest('a');
      if (!link || !['tel:', 'sms:'].includes(link.protocol)) return;
      const action = link.protocol === 'tel:' ? 'phone_cta_click' : 'sms_cta_click';
      const placement = link.closest('.callbar') ? 'sticky' :
        link.closest('.site-header, .topline') ? 'header' :
        link.closest('.site-footer') ? 'footer' : 'content';
      const key = action + ':' + placement;
      const now = Date.now();
      if (now - (lastClick.get(key) || 0) < 1500) return;
      lastClick.set(key, now);
      fetch('/api/contact-interaction', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'omit',
        redirect: 'error',
        referrerPolicy: 'origin',
        keepalive: true,
        body: JSON.stringify({ id: crypto.randomUUID(), action, path: location.pathname, placement })
      }).catch(function () {});
    }, { passive: true });
  }
})();
