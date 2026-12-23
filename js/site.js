// ABR PRO Towing: menus, folding groups, phone contact bar, photo viewer, form state, contact click counts.
// Every link works without this file. It only adds comfort.
(function () {
  const root = document.documentElement;
  root.classList.add('js');
  const all = (selector, from) => Array.from((from || document).querySelectorAll(selector));
  const wide = matchMedia('(min-width: 73.75em)');
  const phone = matchMedia('(max-width: 699px)');
  const CHEVRON = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';

  // Main menu on phones and tablets: one panel under the header.
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('nav');
  const behind = all('main, .site-footer, .skip');
  function showNav(open) {
    root.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.querySelector('span').textContent = open ? 'Close' : 'Menu';
    behind.forEach(function (part) { part.inert = open; });
    if (open) nav.scrollTop = 0;
  }
  if (toggle && nav) {
    toggle.addEventListener('click', function () { showNav(toggle.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (event) { if (event.target.closest('a')) { showNav(false); showMenu(null); } });
    wide.addEventListener('change', function () { showNav(false); showMenu(null); });
  }

  // Drop-down menus on wide screens. The word is a link; the arrow opens the menu.
  const menus = all('.menu-toggle');
  function showMenu(button) {
    menus.forEach(function (item) { item.setAttribute('aria-expanded', String(item === button)); });
  }
  const isOpen = function (button) { return button.getAttribute('aria-expanded') === 'true'; };
  menus.forEach(function (button) {
    const item = button.parentElement;
    let timer, opened = 0;
    button.addEventListener('click', function () {
      clearTimeout(timer);
      // Resting the mouse may have opened the menu a moment before this click. Don't close it again.
      showMenu(isOpen(button) && Date.now() - opened > 400 ? null : button);
    });
    // A mouse can also just rest on the item. Touch and keyboard use the button.
    const byMouse = function (event) { clearTimeout(timer); return event.pointerType === 'mouse' && wide.matches; };
    item.addEventListener('pointerenter', function (event) {
      if (byMouse(event)) timer = setTimeout(function () { if (!isOpen(button)) { showMenu(button); opened = Date.now(); } }, 90);
    });
    item.addEventListener('pointerleave', function (event) {
      if (byMouse(event)) timer = setTimeout(function () { if (isOpen(button)) showMenu(null); }, 220);
    });
    item.addEventListener('focusout', function (event) {
      if (wide.matches && event.relatedTarget && !item.contains(event.relatedTarget) && isOpen(button)) showMenu(null);
    });
  });
  document.addEventListener('click', function (event) {
    if (wide.matches && !event.target.closest('.has-menu')) showMenu(null);
  });
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    const open = menus.find(isOpen);
    if (open && wide.matches) { showMenu(null); if (open.parentElement.contains(document.activeElement)) open.focus(); }
    else if (toggle && toggle.getAttribute('aria-expanded') === 'true') { showNav(false); toggle.focus(); }
  });

  // Long link groups fold on phones. On wider screens the heading is plain text again.
  const folds = all('.fold').map(function (group, index) {
    const heading = group.querySelector('h2, h3'), list = group.querySelector('.fold-body');
    list.id = list.id || 'fold-' + index;
    return { group: group, heading: heading, list: list, text: heading.textContent };
  });
  function setFolds() {
    folds.forEach(function (fold) {
      fold.group.classList.remove('open');
      if (!phone.matches) { fold.heading.textContent = fold.text; return; }
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'fold-button';
      button.setAttribute('aria-expanded', 'false');
      button.setAttribute('aria-controls', fold.list.id);
      button.innerHTML = '<span></span>' + CHEVRON;
      button.firstChild.textContent = fold.text;
      button.addEventListener('click', function () {
        button.setAttribute('aria-expanded', String(fold.group.classList.toggle('open')));
      });
      fold.heading.replaceChildren(button);
    });
  }
  setFolds();
  phone.addEventListener('change', setFolds);

  // The phone contact bar steps in when the page's own call and text buttons leave the screen.
  const bar = document.querySelector('.callbar'), first = document.querySelector('[data-first-contact]');
  if (bar && first && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      bar.classList.toggle('waits', entries[entries.length - 1].intersectionRatio >= 0.98);
    }, { threshold: 0.98, rootMargin: '-60px 0px 0px 0px' }).observe(first);
  } else if (bar) bar.classList.remove('waits');
  // Menu, groups and bar work now. Without this line the inline script in the head shows everything after 3 seconds.
  window.abrReady = true;

  // Photo viewer. Without it, each photo link opens the picture itself.
  const photos = all('[data-photo]');
  if (photos.length && 'HTMLDialogElement' in window) {
    const viewer = document.createElement('dialog');
    viewer.className = 'viewer';
    viewer.setAttribute('aria-label', 'Photo viewer');
    viewer.innerHTML = '<header><p class="viewer-count" aria-live="polite"></p><button type="button" data-close>Close</button></header>' +
      '<img alt=""><footer><p class="viewer-text"></p><div><button type="button" data-step="-1">Previous</button><button type="button" data-step="1">Next</button></div></footer>';
    document.body.append(viewer);
    const picture = viewer.querySelector('img');
    let at = 0;
    const show = function (index) {
      at = (index + photos.length) % photos.length;
      const alt = photos[at].querySelector('img').alt;
      picture.removeAttribute('src'); // Never the last photo above the next caption.
      picture.src = photos[at].href;
      picture.alt = alt;
      viewer.querySelector('.viewer-text').textContent = alt;
      viewer.querySelector('.viewer-count').textContent = 'Photo ' + (at + 1) + ' of ' + photos.length;
    };
    photos.forEach(function (link, index) {
      link.addEventListener('click', function (event) {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.button) return;
        event.preventDefault();
        show(index);
        viewer.showModal();
      });
    });
    viewer.addEventListener('click', function (event) {
      const step = event.target.closest('[data-step]');
      if (step) show(at + Number(step.dataset.step));
      else if (event.target.closest('[data-close]') || event.target === picture || event.target === viewer) viewer.close();
    });
    viewer.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowLeft') show(at - 1);
      if (event.key === 'ArrowRight') show(at + 1);
    });
    viewer.addEventListener('close', function () { photos[at].focus(); });
  }

  all('.tow-form').forEach(function (form) {
    const button = form.querySelector('button[type="submit"]'), label = button.textContent;
    const ready = function () { button.disabled = false; button.textContent = label; };
    form.addEventListener('submit', function () {
      button.disabled = true; button.textContent = 'Sending…';
      setTimeout(ready, 15000); // No answer: let the visitor try again.
    });
    // Coming back to the page with the browser's back button must not leave a dead form.
    addEventListener('pageshow', function (event) { if (event.persisted) ready(); });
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
