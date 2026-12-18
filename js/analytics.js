// Production only. Respect saved opt-outs and the browser’s privacy signal.
(() => {
  const domain = 'arcanedesigner.com';
  if (location.protocol !== 'https:' || ![domain, 'www.' + domain].includes(location.hostname)) return;
  const id = document.currentScript.dataset.measurement;
  const key = 'arcane.analytics.v1';
  const settings = document.querySelector('#analytics-settings');
  const toggle = document.querySelector('#analytics-toggle');
  const status = document.querySelector('#analytics-status');
  const privacySignal = navigator.globalPrivacyControl === true;
  let started = false;
  let choice = null;
  let persistent = true;
  try { choice = localStorage.getItem(key); } catch { persistent = false; }

  function disabled() {
    return privacySignal || choice === 'no';
  }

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
    // The more specific region setting takes precedence over the global default.
    if (choice !== 'yes') {
      gtag('consent', 'default', {
        region: 'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO GB CH'.split(' '),
        analytics_storage: 'denied'
      });
    }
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
      if (disabled()) return;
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
    if (disabled()) stop();
    else start();
    if (!settings) return;
    settings.hidden = false;
    toggle.hidden = privacySignal;
    toggle.textContent = disabled() ? 'Restore default settings' : 'Turn off Google Analytics';
    status.textContent = privacySignal ? 'Global Privacy Control has turned off Google Analytics.'
      : (disabled() ? 'Google Analytics is off.' : 'Google Analytics uses the default settings for your region.')
        + (persistent ? '' : ' This browser cannot save changes beyond this page.');
  }

  toggle?.addEventListener('click', () => {
    choice = disabled() ? null : 'no';
    try {
      if (choice === null) localStorage.removeItem(key);
      else localStorage.setItem(key, choice);
      persistent = true;
    } catch { persistent = false; }
    sync();
  });
  addEventListener('storage', e => {
    if (e.key !== key && e.key !== null) return;
    choice = e.newValue;
    sync();
  });
  sync();
})();
