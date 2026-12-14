// Optional first-party site analytics. Don't load the Google tag on previews or before a choice.
(() => {
  const domain = 'arcanedesigner.com';
  if (location.protocol !== 'https:' || ![domain, 'www.' + domain].includes(location.hostname)) return;
  const id = document.currentScript.dataset.measurement;
  const key = 'arcane.analytics.v1';
  const panel = document.querySelector('#analytics-choice');
  const settings = document.querySelector('#cookie-settings');
  const allow = panel.querySelector('[data-choice="yes"]');
  const decline = panel.querySelector('[data-choice="no"]');
  let started = false;
  let choice = null;
  try { choice = localStorage.getItem(key); } catch { /* Ask again if storage is unavailable. */ }

  function start() {
    window['ga-disable-' + id] = false;
    if (started) return;
    started = true;
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('consent', 'default', {
      analytics_storage: 'granted', ad_storage: 'denied',
      ad_user_data: 'denied', ad_personalization: 'denied'
    });
    // Keep campaign attribution without forwarding arbitrary queries, fragments or form values.
    const page = new URL(location.pathname, location.origin);
    for (const [k, v] of new URLSearchParams(location.search)) {
      if (/^utm_(source|medium|campaign|content|term|id)$/.test(k) && /^[\w .~-]{1,120}$/.test(v)) page.searchParams.set(k, v);
    }
    const referrer = document.referrer.split(/[?#]/)[0];
    const context = { page_location: page.href, page_referrer: referrer };
    // Set defaults before initialization, including for automatically measured events.
    gtag('set', {
      ...context, send_page_view: false,
      allow_google_signals: false, allow_ad_personalization_signals: false
    });
    gtag('js', new Date());
    gtag('config', id, {
      allow_google_signals: false, allow_ad_personalization_signals: false,
      ...context, send_page_view: false, cookie_domain: domain
    });
    gtag('event', 'page_view', context);
    // Interest is distinct from checkout and never counts as a purchase.
    document.addEventListener('click', e => {
      if (choice !== 'yes') return;
      const link = e.target.closest('a.btn');
      if (!link || !/^\/(courses\/[a-z0-9-]+|free-guide)\/$/.test(location.pathname)) return;
      const url = new URL(link.href);
      const item = location.pathname.split('/').filter(Boolean).pop();
      if (url.origin === location.origin && url.pathname === '/coming-soon/') {
        gtag('event', 'coming_soon_click', { ...context, item_id: item });
      } else if (url.protocol === 'https:' && url.hostname.endsWith('.gumroad.com') && url.pathname.startsWith('/l/')) {
        gtag('event', item === 'free-guide' ? 'free_guide_click' : 'checkout_click', { ...context, item_id: item });
      }
    });
  }

  function stop() {
    window['ga-disable-' + id] = true;
    for (const name of ['_ga', '_ga_' + id.slice(2)]) {
      for (const scope of ['', '; Domain=' + domain]) {
        document.cookie = name + '=; Max-Age=0; Path=/; Secure' + scope;
      }
    }
  }

  function sync() {
    panel.hidden = choice === 'yes' || choice === 'no';
    settings.setAttribute('aria-expanded', String(!panel.hidden));
    if (choice === 'yes') start();
    else if (started || choice === 'no') stop();
  }

  settings.hidden = false;
  settings.addEventListener('click', () => {
    panel.hidden = false;
    settings.setAttribute('aria-expanded', 'true');
    (choice === 'yes' ? allow : decline).focus({preventScroll:true});
  });
  for (const button of [allow, decline]) {
    button.addEventListener('click', () => {
      choice = button.dataset.choice;
      try { localStorage.setItem(key, choice); } catch { /* Current page only. */ }
      sync();
      if (settings.getBoundingClientRect().top < innerHeight) settings.focus({preventScroll:true});
    });
  }
  addEventListener('storage', e => {
    if (e.key !== key && e.key !== null) return;
    choice = e.newValue;
    sync();
  });
  sync();
})();
