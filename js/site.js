// Arcane Designer: shared behavior for every page (header, courses dropdown, logo, reveal on scroll)
document.documentElement.classList.add('js');
(() => {
  const REDUCE = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ready = (fn) => (document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', fn) : fn());
  ready(() => {
  // header
  const head = $('#head'), mb = $('.menu-btn'), nav = $('#nav');
  const onScroll = () => head.classList.toggle('scrolled', scrollY > 20);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  mb.addEventListener('click', () => { const o = nav.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });
  $$('#nav a:not(.dd-top)').forEach((a) => a.addEventListener('click', () => { nav.classList.remove('open'); mb.setAttribute('aria-expanded', false); }));

  // logo: the three hexagons charge outward, swap places, bounce and settle; leaving plays it back
  $$('.brand .mark3d').forEach((mark) => {
    if (REDUCE) return;
    const brand = mark.closest('.brand');
    const home = { b: [10, 0], p: [0, 16], t: [20, 16] };
    const dest = { b: 't', p: 'b', t: 'p' };
    const C = [10, 10.67];
    const unit = ([x, y]) => { const dx = x - C[0], dy = y - C[1], d = Math.hypot(dx, dy) || 1; return [dx / d, dy / d]; };
    const T = ([x, y], s = 1) => `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${s})`;
    const zMid = { p: 5, b: 4, t: 1 }, zEnd = { b: 2, p: 3, t: 1 }, zStart = { b: 1, p: 2, t: 3 };
    const frames = (h) => {
      const A = home[h], B = home[dest[h]], ua = unit(A), ub = unit(B);
      const mid = [C[0] + (B[0] - C[0]) * .22, C[1] + (B[1] - C[1]) * .22];
      return [
        { transform: T(A), zIndex: zStart[h], easing: 'cubic-bezier(.3,0,.5,1)' },
        { transform: T([A[0] + ua[0] * 4, A[1] + ua[1] * 4], .93), zIndex: zStart[h], offset: .24, easing: 'cubic-bezier(.6,0,.9,.5)' },
        { transform: T(mid, 1.1), zIndex: zMid[h], offset: .5, easing: 'cubic-bezier(.1,.5,.3,1)' },
        { transform: T([B[0] + ub[0] * 4, B[1] + ub[1] * 4], 1.03), zIndex: zEnd[h], offset: .72, easing: 'ease-in-out' },
        { transform: T([B[0] - ub[0] * 1.2, B[1] - ub[1] * 1.2], .99), zIndex: zEnd[h], offset: .88, easing: 'ease-out' },
        { transform: T(B), zIndex: zEnd[h] },
      ];
    };
    let anims = null;
    const play = (dir) => {
      if (!anims) anims = $$('.hx', mark).map((h) => { const a = h.animate(frames(h.dataset.h), { duration: 1300, fill: 'both' }); a.pause(); return a; });
      anims.forEach((a) => { a.playbackRate = dir; a.play(); });
    };
    brand.addEventListener('mouseenter', () => play(1));
    brand.addEventListener('mouseleave', () => play(-1));
    brand.addEventListener('focus', () => play(1));
    brand.addEventListener('blur', () => play(-1));
  });

  // reveal
  const rio = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); rio.unobserve(e.target); } }), { threshold: .14, rootMargin: '0px 0px -6% 0px' });
  $$('[data-r]').forEach((el) => rio.observe(el));


  // question dropdowns: slide open and closed, and only one stays open at a time
  const faqs = $$('.faq details');
  const EASE = 'cubic-bezier(.22,.8,.24,1)';
  const slide = (d, opening) => {
    const sum = $('summary', d);
    if (d._a) d._a.cancel();
    const from = d.offsetHeight;
    if (opening) { d.classList.remove('closing'); d.open = true; }
    const to = opening ? d.offsetHeight : sum.offsetHeight + (d.offsetHeight - d.clientHeight);
    if (REDUCE) { if (!opening) d.open = false; return; }
    d.style.overflow = 'hidden';
    if (!opening) d.classList.add('closing');
    const a = d.animate({ height: [from + 'px', to + 'px'] }, { duration: opening ? 420 : 340, easing: EASE });
    d._a = a;
    const body = sum.nextElementSibling;
    if (opening && body) body.animate({ opacity: [0, 1], transform: ['translateY(-6px)', 'none'] }, { duration: 420, easing: EASE });
    a.onfinish = () => { if (!opening) { d.open = false; d.classList.remove('closing'); } d.style.overflow = ''; d._a = null; };
    a.oncancel = () => { d.style.overflow = ''; };
  };
  faqs.forEach((d) => {
    $('summary', d).addEventListener('click', (e) => {
      e.preventDefault();
      const opening = !d.open || d.classList.contains('closing');
      slide(d, opening);
      if (opening) faqs.forEach((o) => { if (o !== d && o.open && !o.classList.contains('closing')) slide(o, false); });
    });
  });

  // courses dropdown: opens on hover or focus on desktop, on tap in the phone menu
  $$('.nav-dd').forEach((dd) => {
    const top = $('.dd-top', dd), small = matchMedia('(max-width: 960px)');
    const set = (o) => { dd.classList.toggle('open', o); top.setAttribute('aria-expanded', o); };
    let t;
    dd.addEventListener('mouseenter', () => { if (!small.matches) { clearTimeout(t); set(true); } });
    dd.addEventListener('mouseleave', () => { if (!small.matches) t = setTimeout(() => set(false), 120); });
    dd.addEventListener('focusin', () => { if (!small.matches) set(true); });
    dd.addEventListener('focusout', (e) => { if (!dd.contains(e.relatedTarget)) set(false); });
    top.addEventListener('click', (e) => { if (small.matches) { e.preventDefault(); set(!dd.classList.contains('open')); } });
    dd.addEventListener('keydown', (e) => { if (e.key === 'Escape') { set(false); top.focus(); } });
  });
  });
})();
