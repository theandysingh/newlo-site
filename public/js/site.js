/* Newlo - site behaviour. Plain JS, no libraries. */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  // header: border after scroll, mobile menu
  var hdr = $('.hdr');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('scrolled', window.scrollY > 8); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
    var mb = $('.menu-btn');
    if (mb) mb.addEventListener('click', function () {
      var open = document.body.classList.toggle('menu-open');
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // reveal on scroll
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.rv').forEach(function (el) { io.observe(el); });
  } else { $$('.rv').forEach(function (el) { el.classList.add('in'); }); }

  // rotating hero headline ("New home." / "New address." ...)
  var rot = $('[data-rotate]');
  if (rot && !reduce) {
    var words = rot.getAttribute('data-rotate').split('|'), i = 0, span = $('span', rot);
    setInterval(function () {
      rot.classList.add('out');
      setTimeout(function () { i = (i + 1) % words.length; span.textContent = words[i]; rot.classList.remove('out'); }, 450);
    }, 3200);
  }

  // hero search -> browse page with ?q=
  $$('form[data-search]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = (f.q.value || '').trim();
      location.href = '/browse/' + (q ? '?q=' + encodeURIComponent(q) : '');
    });
  });

  // browse filters (all listings are in the page; this just shows and hides them)
  var list = $('[data-listings]');
  if (list) {
    var form = $('[data-filters]'), cards = $$('[data-card]', list), count = $('[data-count]'), empty = $('[data-empty]'), sort = $('[data-sort]');
    var params = new URLSearchParams(location.search);
    if (params.get('q') && form.q) form.q.value = params.get('q');
    if (params.get('region') && form.region) form.region.value = params.get('region');
    var num = function (v) { v = String(v || '').replace(/[^0-9.]/g, ''); return v ? parseFloat(v) : null; };
    var apply = function () {
      var q = (form.q ? form.q.value : '').toLowerCase().trim();
      var region = form.region.value, dev = form.developer.value;
      var min = num(form.min.value), max = num(form.max.value);
      var from = form.from.value, to = form.to.value;
      var types = $$('input[name=type]:checked', form).map(function (i) { return i.value; });
      var shown = 0;
      cards.forEach(function (c) {
        var d = c.dataset, p = +d.price, ok = true;
        if (q && d.search.indexOf(q) < 0) ok = false;
        if (region && d.region !== region) ok = false;
        if (dev && d.developer !== dev) ok = false;
        if (min !== null && p < min) ok = false;
        if (max !== null && p > max) ok = false;
        if (from && d.settles < from) ok = false;
        if (to && d.settles > to + '-31') ok = false;
        if (types.length && types.indexOf(d.type) < 0) ok = false;
        c.hidden = !ok; if (ok) shown++;
      });
      var key = sort.value, sorted = cards.slice().sort(function (a, b) {
        if (key === 'price-asc') return a.dataset.price - b.dataset.price;
        if (key === 'price-desc') return b.dataset.price - a.dataset.price;
        if (key === 'settles') return a.dataset.settles < b.dataset.settles ? -1 : 1;
        return a.dataset.listed < b.dataset.listed ? 1 : -1;
      });
      sorted.forEach(function (c) { list.appendChild(c); });
      count.textContent = shown + (shown === 1 ? ' home found' : ' homes found');
      empty.hidden = shown > 0;
    };
    form.addEventListener('submit', function (e) { e.preventDefault(); apply(); });
    form.addEventListener('change', apply);
    form.addEventListener('reset', function () { setTimeout(apply, 0); });
    sort.addEventListener('change', apply);
    apply();
  }

  // area guide tabs
  var tabs = $('[data-tabs]');
  if (tabs) {
    var gcards = $$('[data-guide]');
    tabs.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      $$('button', tabs).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var r = b.dataset.region;
      gcards.forEach(function (c) { c.hidden = r && c.dataset.guide !== r; });
    });
  }

  // save listing (kept in this browser only)
  var save = $('[data-save]');
  if (save) {
    var KEY = 'newlo-saved', id = save.dataset.save, get = function () { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } };
    var paint = function () { var on = get().indexOf(id) > -1; save.setAttribute('aria-pressed', on); save.textContent = on ? '♥ Saved' : '♡ Save this listing'; };
    save.addEventListener('click', function () {
      var s = get(), i = s.indexOf(id); if (i > -1) s.splice(i, 1); else s.push(id);
      try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {}
      paint();
    });
    paint();
  }

  // forms -> /send.php
  $$('form[data-form]').forEach(function (f) {
    var t0 = Date.now();
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = $('.form-msg', f), btn = $('button[type=submit]', f);
      var fd = new FormData(f); fd.append('_t', String(Math.round((Date.now() - t0) / 1000))); fd.append('_page', location.pathname);
      btn.disabled = true; msg.className = 'form-msg'; msg.textContent = 'Sending...';
      fetch('/send.php', { method: 'POST', body: fd }).then(function (r) { return r.json(); }).then(function (j) {
        if (!j.ok) throw new Error();
        f.reset(); msg.className = 'form-msg ok'; msg.textContent = f.dataset.ok || 'Got it - we will get back to you shortly.';
      }).catch(function () {
        msg.className = 'form-msg err'; msg.innerHTML = 'That did not send. Email us at <a class="link" href="mailto:' + f.dataset.email + '">' + f.dataset.email + '</a>.';
      }).then(function () { btn.disabled = false; });
    });
  });
})();
