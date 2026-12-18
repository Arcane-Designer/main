#!/usr/bin/env python3
"""Writes every page of arcanedesigner.com. Run from the repo root:  python3 tools/build.py

The shared head (search and sharing details), header and footer live here, so every page matches.
Each page's own content is in tools/pages/<name>.html (its <style>, its <main> and any page script).
Blog posts come from tools/blog.json (format in tools/BLOG.md).
Bump V after changing css/ or js/ so browsers fetch the new files.
neosai/ is a separate personal app and is never touched."""
import datetime, html, json, os, re, sys

from string import Template

import products as P   # every product: kits, free guide, bundle

V = '10'
BASE = 'https://arcanedesigner.com'
YEAR = datetime.date.today().year
LINKEDIN = 'https://www.linkedin.com/company/arcane-designer/'
SOCIAL = [('LinkedIn', LINKEDIN),
          ('Facebook', 'https://www.facebook.com/arcanedesignerai/'),
          ('Instagram', 'https://www.instagram.com/arcanedesignerai/')]
LINKEDIN_NATHAN = 'https://www.linkedin.com/in/nathan-gellatly/'
LINKEDIN_JORDAN = 'https://www.linkedin.com/in/jordangellatly/'
PODCAST = [('YouTube', 'https://www.youtube.com/@AIMonday'),
           ('Spotify', 'https://open.spotify.com/show/3YuS205Pz6owg1eH1KXLul'),
           ('Apple Podcasts', 'https://podcasts.apple.com/us/podcast/ai-monday-ai-news-tools-and-leaders/id6834921078'),
           ('Instagram', 'https://www.instagram.com/aimondaypod/')]
COURSES = [m[:4] for m in P.MENU]   # the Courses menu: slug, name, line, hexagon color
GUMROAD = ''   # the Gumroad store address once it's live, e.g. 'https://arcanedesigner.gumroad.com'. Empty: Buy buttons go to /coming-soon/
FONTS = ('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Figtree:wght@400;500;600;700'
         '&family=Archivo:wdth,wght@90..112,500..800&display=swap')
TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
os.chdir(ROOT)
PREVIEW = '--drafts' in sys.argv
if PREVIEW:
    # Keep preview articles, paginated listings, RSS and sitemap out of the public build.
    os.makedirs('.draft-preview', exist_ok=True)
    os.chdir('.draft-preview')
    for folder in ('assets', 'css', 'js'):
        if not os.path.lexists(folder):
            os.symlink(os.path.join('..', folder), folder, target_is_directory=True)
    print('Draft preview only. Serve .draft-preview/ locally.')

ORG_ID = BASE + '/#org'
ORG = {'@context': 'https://schema.org', '@type': 'Organization', '@id': ORG_ID, 'name': 'Arcane Designer',
       'legalName': 'Arcane Designer LLC', 'url': BASE + '/', 'logo': BASE + '/android-chrome-512x512.png',
       'image': BASE + '/assets/og.png',
       'description': 'Practical AI courses for business owners, marketers and everyday people.',
       'founder': [{'@type': 'Person', 'name': 'Nathan', 'sameAs': LINKEDIN_NATHAN},
                   {'@type': 'Person', 'name': 'Jordan', 'sameAs': LINKEDIN_JORDAN}],
       'address': {'@type': 'PostalAddress', 'addressLocality': 'Spokane', 'addressRegion': 'WA', 'addressCountry': 'US'},
       'sameAs': [u for _, u in SOCIAL]}
WEBSITE = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': BASE + '/#site', 'name': 'Arcane Designer',
           'url': BASE + '/', 'publisher': {'@id': ORG_ID}, 'inLanguage': 'en'}

HEX = lambda c: f'/assets/hex-{c}.webp'
BRAND = ('<span class="mark3d" aria-hidden="true"><img class="hx" data-h="b" src="/assets/hex-blue.webp" alt="">'
         '<img class="hx" data-h="p" src="/assets/hex-pink.webp" alt=""><img class="hx" data-h="t" src="/assets/hex-teal.webp" alt="">'
         '</span><span class="word">Arcane Designer</span>')
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <symbol id="star" viewBox="0 0 20 20"><path fill="currentColor" d="M10 1.6l2.47 5.3 5.8.68-4.28 3.97 1.13 5.73L10 14.42l-5.12 2.86 1.13-5.73L1.73 7.58l5.8-.68z"/></symbol>
    <symbol id="arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
    <symbol id="check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7"/></symbol>
  </defs>
</svg>'''
AC = ' aria-current="page"'


def esc(t):
    return html.escape(t, quote=False)


def attr(t):
    return html.escape(t, quote=True)


def plain(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return f'{dt.strftime("%B")} {dt.day}, {dt.year}'


def slugify(t):
    s = re.sub(r'[^a-z0-9]+', '-', plain(t).lower().replace('é', 'e').replace('’', '').replace("'", '')).strip('-')
    return s if len(s) <= 60 else s[:60].rsplit('-', 1)[0]


def faq_schema(items, route=None):
    """route: the page whose questions carry anchors (see anchor_faqs), so each answer has its own address."""
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        dict({'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}},
             **({'url': f'{BASE}{route}#{slugify(q)}'} if route else {})) for q, a in items]}


def anchor_faqs(markup):
    """Gives every question dropdown an id from its question, so an answer can be linked (and cited) on its own:
    /questions/#what-is-a-prompt opens that answer."""
    def one(m):
        q = re.search(r'<summary>(.*?)</summary>', m.group(0), re.S).group(1)
        return m.group(0).replace('<details', f'<details id="{slugify(re.sub(r"<span class=.pm.></span>", "", q))}"', 1)
    return re.sub(r'<details>.*?</details>', one, markup, flags=re.S)


OPEN_HASH = """<script>
(function () {
  function open() {
    const d = location.hash && document.getElementById(location.hash.slice(1));
    if (!d || d.tagName !== 'DETAILS') return;
    document.querySelectorAll('.faq details[open]').forEach(el => { if (el !== d) el.open = false; });
    d.open = true;
    const group = d.closest('.qg');
    const target = group && d === group.querySelector('details') ? group : d;
    if (group) group.classList.add('in');
    requestAnimationFrame(() => {
      const transform = group && getComputedStyle(group).transform;
      const delta = transform && transform !== 'none' ? new DOMMatrix(transform).m42 : 0;
      window.scrollTo({top: target.getBoundingClientRect().top + scrollY - delta - 96, behavior: 'instant'});
    });
  }
  addEventListener('hashchange', open); addEventListener('load', function () { setTimeout(open, 60); });
})();
</script>"""


def faqs_in(markup):
    """Every question and answer in a page's dropdowns, for its FAQ search data."""
    out = []
    for d in re.findall(r'<details\b.*?</details>', markup, re.S):
        q = re.search(r'<summary>(.*?)</summary>', d, re.S).group(1)
        a = d[d.index('</summary>') + 10:d.rindex('</details>')]
        out.append((re.sub(r'<span class="pm"></span>', '', q), a))
    return out


def crumbs(*trail):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + r} for i, (n, r) in enumerate((('Home', '/'),) + trail)]}


def head(title, desc, route, schema=(), noindex=False, og_type='website', og_image='/assets/og.png', extra='', canonical=None):
    canon = BASE + (canonical or route)
    s = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{attr(desc)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canon}">'}
<meta property="og:site_name" content="Arcane Designer">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}{og_image}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{attr(desc)}">
<link rel="alternate" type="application/rss+xml" title="Arcane Designer Blog" href="{BASE}/blog/feed.xml">
<meta name="theme-color" content="#f5f8fc">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon-32x32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/css/site.css?v={V}">
<script defer src="/js/analytics.js?v={V}" data-measurement="G-40C8312NBB"></script>
{extra}'''
    for sc in schema:
        s += '<script type="application/ld+json">' + json.dumps(sc, ensure_ascii=False) + '</script>\n'
    return s


def header(cur, start_url):
    items = ''.join(f'<a class="dd-item" href="/courses/{slug}/"><img src="{HEX(c)}" alt=""><span><b>{name}</b><small>{line}</small></span></a>'
                    for slug, name, line, c in COURSES)
    top = AC if cur.startswith('/courses/') else ''
    link = lambda h, t: f'<a href="{h}"{AC if cur.startswith(h) else ""}>{t}</a>'
    return f'''<header class="site-head" id="head">
  <div class="wrap">
    <div class="head-bar">
      <a class="brand" href="/" aria-label="Arcane Designer home">{BRAND}</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span></button>
      <nav class="nav" id="nav" aria-label="Main"><div class="nav-dd"><a class="dd-top" href="/courses/"{top} aria-haspopup="true" aria-expanded="false">Courses <svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></a><div class="dd-panel">{items}<a class="dd-all" href="/courses/">See all courses <svg><use href="#arrow"/></svg></a></div></div>{link("/blog/", "Blog")}{link("/questions/", "Questions")}{link("/about/", "About")}<a class="btn" href="{start_url}">Start learning</a></nav>
    </div>
  </div>
</header>'''


def footer(start_url):
    social = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{l}</a>' for l, u in SOCIAL)
    pod = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{l}</a>' for l, u in PODCAST)
    return f'''<footer class="site-foot">
  <div class="foot-hx" aria-hidden="true">
    <img src="/assets/hex-teal.webp" alt="" style="--s:120px;right:120px;bottom:40px;--r:-10deg">
    <img src="/assets/hex-blue.webp" alt="" style="--s:80px;right:70px;bottom:170px;--r:8deg;--dl:-3s">
    <img src="/assets/hex-pink.webp" alt="" style="--s:100px;right:24px;bottom:10px;--r:16deg;--dl:-6s">
  </div>
  <div class="wrap">
    <div class="foot-row">
      <div class="foot-brand">
        <a class="brand" href="/" aria-label="Arcane Designer home">{BRAND}</a>
        <span>Practical AI courses for business owners, marketers and everyday people.</span>
        <a class="btn" href="{start_url}">Start learning</a>
      </div>
      <div class="foot-cols">
        <div class="foot-col"><b>Learn</b><a href="/courses/">Courses</a><a href="/courses/ai-for-marketing/">AI for Marketing</a><a href="/questions/">Questions</a></div>
        <div class="foot-col"><b>Company</b><a href="/about/">About</a><a href="/blog/">Blog</a></div>
        <div class="foot-col"><b>AI Monday podcast</b>{pod}</div>
        <div class="foot-col"><b>Get in touch</b><a href="/contact">Contact</a>{social}</div>
      </div>
    </div>
    <div class="foot-base"><span>&copy; {YEAR} Arcane Designer LLC</span><span class="foot-legal"><a href="/refund/">Refund policy</a> &middot; <a href="/terms/">Terms</a> &middot; <a href="/privacy/">Privacy</a> &middot; <a href="/privacy/#cookies">Cookie Policy</a></span><span>Spokane, Washington</span></div>
  </div>
</footer>'''


WRITTEN = []   # (route, lastmod or None) for the sitemap


def write(route, text, index=True, lastmod=None):
    """'/' -> index.html, '/x/' -> x/index.html, '/contact' -> contact.html, '/404' -> 404.html"""
    path = 'index.html' if route == '/' else route.strip('/') + ('/index.html' if route.endswith('/') else '.html')
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w').write(text)
    if index:
        WRITTEN.append((route, lastmod))


def page(route, title, desc, body, cur='', schema=(), body_class='', noindex=False, extra='', og_type='website', og_image='/assets/og.png', lastmod=None):
    """body: the page's <style>, <main> and any page script."""
    style = re.search(r'<style>.*?</style>', body, re.S)
    rest = body.replace(style.group(0), '').strip() if style else body
    main = re.search(r'<main.*?</main>', rest, re.S).group(0)
    tail = rest[rest.index(main) + len(main):].strip()
    if not GUMROAD:
        main = re.sub(r'(<a class="btn" href="/coming-soon/">)[^<]+', r'\1Coming soon ', main)
    main = main.replace('<main>', '<main id="main">', 1).replace('<main class=', '<main id="main" class=', 1)
    out = head(title, desc, route, schema, noindex, og_type, og_image, extra + (style.group(0) + '\n' if style else ''))
    out += f'<script src="/js/site.js?v={V}"></script>\n</head>\n<body{f" class={chr(34)}{body_class}{chr(34)}" if body_class else ""}>\n'
    start_url = '/courses/' if route == '/' else '/courses/ai-for-marketing/'
    out += '<a class="skip" href="#main">Skip to content</a>\n' + SPRITE + '\n\n' + header(cur, start_url) + '\n\n' + main + '\n\n' + footer(start_url) + '\n'
    out += (tail + '\n' if tail else '') + '</body>\n</html>\n'
    write(route, out, index=not noindex, lastmod=lastmod)


def src(name):
    return open(os.path.join(TOOLS, 'pages', name + '.html')).read()


# ================================================================ pages
home = src('home')
page('/', 'Practical AI Courses for Everyday Work | Arcane Designer',
     'Learn to use AI on the work you already do. Practical courses for business owners, marketers and everyday people, built around real tasks.',
     home, schema=[ORG, WEBSITE] + ([faq_schema(faqs_in(home))] if faqs_in(home) else []))

courses = src('courses').replace('Open soon', 'Available now' if GUMROAD else 'Open soon')
page('/courses/', 'AI Courses | Arcane Designer',
     'Explore practical, self-paced AI courses. Each one walks you through real tasks with tools like ChatGPT and Claude, at your own pace.',
     courses, cur='/courses/', schema=[crumbs(('Courses', '/courses/')),
     {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Arcane Designer courses', 'itemListElement': [
         {'@type': 'ListItem', 'position': i + 1, 'url': BASE + f'/courses/{slug}/', 'name': name} for i, (slug, name, _, _) in enumerate(COURSES)]}])

afm = src('ai-for-marketing').replace('href="/coming-soon/"', 'href="' + (f'{GUMROAD}/l/ai-for-marketing' if GUMROAD else '/coming-soon/') + '"')
page('/courses/ai-for-marketing/', 'AI for Marketing Course | Arcane Designer',
     'Use AI to write posts, emails and ads in your own voice, then put the routine work on a schedule. 35 lessons in four levels: Brand Brain, Ask, Automate and Build.',
     afm, cur='/courses/', schema=[crumbs(('Courses', '/courses/'), ('AI for Marketing', '/courses/ai-for-marketing/')),
     {'@context': 'https://schema.org', '@type': 'Course', 'name': 'AI for Marketing',
      'description': 'Use AI to write posts, emails and ads in your own voice, then put the routine work on a schedule.',
      'url': BASE + '/courses/ai-for-marketing/', 'provider': {'@id': ORG_ID, '@type': 'Organization', 'name': 'Arcane Designer', 'sameAs': BASE + '/'},
      'inLanguage': 'en', 'educationalLevel': 'Beginner',
      'offers': {'@type': 'Offer', 'category': 'Paid', 'price': '97', 'priceCurrency': 'USD'},
      'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online'}},
     faq_schema(faqs_in(afm))])

# ================================================================ kits, free guide and bundle (content in tools/products.py)
def buy_url(slug):
    return f'{GUMROAD}/l/{slug}' if GUMROAD else '/coming-soon/'


AFM_STYLE = re.search(r'<style>.*?</style>', afm, re.S).group(0)
KIT_STYLE = '''<style>
/* kit hero art: stats card, prompt card and Arc on the soft panel */
.made.k-made { min-height: 460px; }
.k-arc { position: absolute; right: 3%; bottom: 0; height: 74%; max-width: 36%; object-fit: contain; object-position: bottom; z-index: 1; filter: drop-shadow(0 18px 16px rgba(24,22,58,.18)); }
.k-stats { --rot: -2.5deg; left: 7%; top: 9%; width: 60%; padding: 20px 22px; transform: rotate(var(--rot)); animation-delay: .3s !important; z-index: 2; }
.k-stats > b { display: block; font-size: .95rem; margin-bottom: 14px; }
.k-stats .row3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.k-stats .st { padding: 12px 6px 10px; border-radius: 14px; background: var(--soft); text-align: center; }
.k-stats .st strong { display: block; font: 400 2rem/1 var(--mark); letter-spacing: .02em; color: var(--ink); }
.k-stats .st small { display: block; margin-top: 4px; font-size: .76rem; font-weight: 600; color: var(--ink-3); }
.k-prompt { --rot: 2deg; left: 9%; bottom: 9%; width: 58%; padding: 16px 18px; transform: rotate(var(--rot)); animation-delay: .6s !important; z-index: 2; }
.k-prompt small { display: flex; align-items: center; gap: 8px; font-size: .78rem; font-weight: 700; color: var(--teal-ink); text-transform: uppercase; letter-spacing: .06em; }
/* Leave space for the wider seated illustrations below the two cards. */
.k-made.seated {
  display: flex; flex-direction: column; gap: 18px; padding: 28px 6% 0;
}
.k-made.seated .m-card {
  position: relative; inset: auto; width: min(100%, 340px);
}
.k-made.seated .k-prompt { align-self: end; }
.seated .k-arc {
  position: relative; inset: auto; order: 1; height: 170px; max-width: 100%; margin-top: auto; align-self: center;
}
.k-prompt p { margin: 8px 0 0; font-size: .92rem; line-height: 1.45; color: var(--ink); }
.free-tag { display: inline-flex; align-items: center; padding: 6px 14px; border-radius: 999px; background: linear-gradient(180deg, #3ff0c0, #08d8a0); color: #063b2c; font: 400 1.5rem/1 var(--mark); letter-spacing: .04em; }
.days7 { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; margin-top: 4px; }
.days7 span { aspect-ratio: 1; display: grid; place-items: center; font: 400 1.2rem/1 var(--mark); color: #0c1a15; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); background: var(--soft-2); }
.days7 span.on { background: linear-gradient(180deg, #6ff8d3, #08cf99); }
/* bundle: what's included */
.inc-kits { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; margin-top: 52px; }
.ik { display: grid; gap: 10px; align-content: start; padding: 26px 26px 24px; border-radius: 24px; background: #fff; box-shadow: var(--shadow-sm), inset 0 0 0 1px var(--line); text-decoration: none; color: inherit; transition: transform .35s var(--ease), box-shadow .35s; }
.ik:hover { transform: translateY(-4px); box-shadow: var(--shadow), inset 0 0 0 1px var(--line); }
.ik img { width: 44px; height: 44px; filter: drop-shadow(0 8px 10px rgba(24,22,58,.18)); }
.ik-top { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.ik h3 { font-size: 1.2rem; }
.ik-top span { font-weight: 700; color: var(--ink-3); }
.ik p { color: var(--ink-2); font-size: .97rem; }
.ik.total { background: linear-gradient(160deg, #f1f4fa, #eaf0f7); box-shadow: inset 0 0 0 1px rgba(255,255,255,.8); }
.ik.total strong { font: 720 2.4rem/1 var(--head); letter-spacing: -.03em; }
.was { color: var(--ink-3); text-decoration: line-through; font-weight: 600; margin-right: 6px; }
@media (max-width: 960px) { .inc-kits { grid-template-columns: 1fr 1fr; } }
@media (max-width: 600px) {
  .inc-kits { grid-template-columns: 1fr; }
  .made.k-made { min-height: 440px; }
  .k-stats { width: 78%; left: 5%; padding: 15px 12px; }
  .k-prompt { width: 64%; left: 5%; padding: 14px; }
  .k-arc { height: 52%; right: 1%; max-width: 31%; }
}
@media (prefers-reduced-motion: reduce) {
  .js .m-card { animation-delay: 0s !important; }
}
</style>'''
STYLE_ALL = AFM_STYLE.replace('</style>', KIT_STYLE.replace('<style>', '', 1))
TICK = '<span class="tick-c"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7"/></svg></span>'
FACT_ICONS = ['<path d="M4 6h10M4 12h16M4 18h12"/>', '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
              '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', '<path d="M12 3l7 4v6c0 4-3 7-7 8-4-1-7-4-7-8V7z"/><path d="M9 12l2 2 4-4"/>']
LV_HEX = ['teal', 'blue', 'pink']
LV_GRAD = ['#6ff8d3,#08cf99', '#78cdf2,#2385b4', '#ffb3c8,#f0547f']


def facts_html(facts):
    return '<ul class="facts">' + ''.join(f'<li><svg viewBox="0 0 24 24">{FACT_ICONS[i % 4]}</svg>{f}</li>' for i, f in enumerate(facts)) + '</ul>'


def faq_html(items):
    return ''.join(f'<details{" open" if i == 0 else ""}><summary>{q}<span class="pm"></span></summary><div class="ans"><p>{a}</p></div></details>'
                   for i, (q, a) in enumerate(items))


def buy_card(title, items, price_html, label, href, note):
    lis = ''.join(f'<li>{TICK}{t}</li>' for t in items)
    return f'''<section class="sec buy-sec" id="buy">
  <div class="wrap">
    <div class="buy-card" data-r>
      <img class="b-hx" src="/assets/hex-teal.webp" alt="" aria-hidden="true">
      <div class="buy-left">
        <h2>{title}</h2>
        <ul>{lis}</ul>
      </div>
      <div class="buy-right">
        {price_html}
        <a class="btn" href="{href}">{label} <svg><use href="#arrow"/></svg></a>
        <small>{note}</small>
      </div>
    </div>
  </div>
</section>'''


def faq_sec(title, items):
    return f'''<section class="sec c-faq">
  <div class="wrap narrow">
    <h2 data-r>{title}</h2>
    <div class="faq" data-r>{faq_html(items)}</div>
  </div>
</section>'''


def kit_body(slug, k):
    stats = ''.join(f'<div class="st"><strong>{n}</strong><small>{l}</small></div>' for n, l in k['stats'])
    levels = ''.join(f'''<article class="lv" data-r style="--d:{i * .1:.1f}s">
        <span class="lv-n" style="--hx:url(/assets/hex-{LV_HEX[i]}.webp)">{i + 1}</span>
        <h3>{t}</h3>
        <p>{p}</p>
        <ul>{''.join(f'<li>{x}</li>' for x in xs)}</ul>
      </article>''' for i, (t, p, xs) in enumerate(k['levels']))
    n, groups = 1, ''
    for i, (part, lessons) in enumerate(k['syllabus']):
        groups += (f'<div class="syl-group"><div class="syl-head"><span class="syl-n" style="background:linear-gradient(180deg,{LV_GRAD[i % 3]})">{i + 1}</span><b>{part}</b></div>'
                   f'<ol start="{n}">' + ''.join(f'<li><span>{l}</span></li>' for l in lessons) + '</ol></div>')
        n += len(lessons)
    href = buy_url(slug)
    return f'''{STYLE_ALL}
<main>
<section class="c-hero">
  <div class="wrap c-hero-grid">
    <div class="c-copy">
      <h1>{k["name"]}</h1>
      <p class="lead">{k["lead"]}</p>
      <div class="c-buy">
        <span class="c-price">${k["price"]}</span>
        <a class="btn" href="{href}">{k.get("buy", "Buy the course")} <svg><use href="#arrow"/></svg></a>
        <a class="btn-quiet" href="#inside">See what&rsquo;s inside</a>
      </div>
      {facts_html(k["facts"])}
    </div>
    <div class="made k-made{' seated' if k['arc'] == 'laptop' else ''}" aria-hidden="true">
      <img class="m-hx" src="/assets/hex-{LV_HEX[1]}.webp" alt="" style="--s:54px;left:-18px;top:44%;--r:-12deg">
      <img class="m-hx" src="/assets/hex-{LV_HEX[2]}.webp" alt="" style="--s:36px;right:6%;top:-14px;--r:10deg;--dl:-4s">
      <img class="k-arc" src="/assets/{k["arc"]}.webp" alt="">
      <div class="m-card k-stats"><b>{k["name"]}</b><div class="row3">{stats}</div></div>
      <div class="m-card k-prompt"><small>Try this prompt</small><p>{k["prompt"]}</p></div>
    </div>
  </div>
</section>

<section class="sec levels-sec">
  <div class="wrap">
    <div class="sec-head" data-r>
      <h2>What you&rsquo;ll be able to do</h2>
      <p class="lead">Each part builds on the last, but you can jump to any lesson whenever you need it.</p>
    </div>
    <div class="lv-grid">{levels}</div>
  </div>
</section>

<section class="sec inside" id="inside">
  <div class="wrap inside-grid">
    <div class="inside-copy" data-r>
      <h2>What&rsquo;s inside</h2>
      <p class="lead">{k["syllabus_note"]}</p>
      <div class="every">
        <b>Every lesson comes with</b>
        <ul>
          <li>{TICK}A step-by-step walkthrough of one real task</li>
          <li>{TICK}Prompts that fill in your details, ready to copy</li>
          <li>{TICK}Something to try on your own business</li>
        </ul>
      </div>
    </div>
    <div class="syllabus" data-r="right">{groups}</div>
  </div>
</section>

{buy_card("Get " + k["name"], k["get"] + ["Updates when the tools change"], f'<span class="big-price">${k["price"]}</span>', k.get('buy', 'Buy the course'), href, k["need"])}

{faq_sec("Questions about the course", k["faq"])}
</main>'''


for slug, k in P.KITS.items():
    body = kit_body(slug, k)
    page(f'/courses/{slug}/', f'{k["title"]} | Arcane Designer', plain(k['desc']), body, cur='/courses/',
         schema=[crumbs(('Courses', '/courses/'), (plain(k['name']), f'/courses/{slug}/')),
                 {'@context': 'https://schema.org', '@type': 'Course', 'name': plain(k['name']), 'description': plain(k['desc']),
                  'url': BASE + f'/courses/{slug}/', 'provider': {'@id': ORG_ID, '@type': 'Organization', 'name': 'Arcane Designer', 'sameAs': BASE + '/'},
                  'inLanguage': 'en', 'educationalLevel': 'Beginner',
                  'offers': {'@type': 'Offer', 'category': 'Paid', 'price': str(k['price']), 'priceCurrency': 'USD'},
                  'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online'}},
                 faq_schema(k['faq'])])

# free guide
F = P.FREE
fdays = ''.join(f'<li><span>Day {i + 1}: {t}</span><small>{s}</small></li>' for i, (t, s) in enumerate(F['days']))
FG_STYLE = STYLE_ALL.replace('</style>', '.fg-days li small { float: none; display: block; margin: 2px 0 0; }\n</style>')
fg = f'''{FG_STYLE}
<main>
<section class="c-hero">
  <div class="wrap c-hero-grid">
    <div class="c-copy">
      <h1>{F["name"]}</h1>
      <p class="lead">{F["lead"]}</p>
      <div class="c-buy">
        <span class="free-tag">Free</span>
        <a class="btn" href="{buy_url("free-7-days")}">Get the free guide <svg><use href="#arrow"/></svg></a>
        <a class="btn-quiet" href="#inside">See the seven days</a>
      </div>
      {facts_html(F["facts"])}
    </div>
    <div class="made k-made seated" aria-hidden="true">
      <img class="m-hx" src="/assets/hex-pink.webp" alt="" style="--s:54px;left:-18px;top:44%;--r:-12deg">
      <img class="m-hx" src="/assets/hex-blue.webp" alt="" style="--s:36px;right:6%;top:-14px;--r:10deg;--dl:-4s">
      <img class="k-arc" src="/assets/relaxed.webp" alt="">
      <div class="m-card k-stats"><b>Your week with AI</b><div class="days7"><span class="on">1</span><span class="on">2</span><span class="on">3</span><span>4</span><span>5</span><span>6</span><span>7</span></div></div>
      <div class="m-card k-prompt"><small>Day 1</small><p>Here&rsquo;s something on my to-do list I keep putting off. Help me finish it in 15 minutes.</p></div>
    </div>
  </div>
</section>

<section class="sec inside" id="inside">
  <div class="wrap inside-grid">
    <div class="inside-copy" data-r>
      <h2>The seven days</h2>
      <p class="lead">One small task a day, each with a prompt to copy and a small win to show for it. Every day works on the free plans of ChatGPT, Claude or Gemini.</p>
      <div class="every">
        <b>What&rsquo;s inside</b>
        <ul>
          <li>{TICK}A 5-minute setup that helps you pick a tool</li>
          <li>{TICK}A ready-to-copy prompt for every day</li>
          <li>{TICK}Follow-ups for when the first answer isn&rsquo;t right</li>
          <li>{TICK}A certificate when you finish all seven days</li>
        </ul>
      </div>
    </div>
    <div class="syllabus fg-days" data-r="right"><div class="syl-group"><div class="syl-head"><span class="syl-n" style="background:linear-gradient(180deg,{LV_GRAD[0]})">7</span><b>One task a day</b></div><ol>{fdays}</ol></div></div>
  </div>
</section>

{buy_card("Your free seven-day guide", ["All seven days, ready to go", "One short email a day with that day&rsquo;s task", "A certificate when you finish", "Unsubscribe anytime"], '<span class="free-tag">Free</span>', 'Get the free guide', buy_url("free-7-days"), 'Enter your email and the guide is yours. All you need is a free ChatGPT, Claude or Gemini account.')}

{faq_sec("Questions about the guide", F["faq"])}
</main>'''
page('/free-guide/', 'Free Guide: Your First 7 Days with AI | Arcane Designer', plain(F['desc']), fg, cur='/free-guide/',
     schema=[crumbs(('Free guide', '/free-guide/')),
             {'@context': 'https://schema.org', '@type': 'Course', 'name': plain(F['name']), 'description': plain(F['desc']), 'url': BASE + '/free-guide/',
              'provider': {'@id': ORG_ID, '@type': 'Organization', 'name': 'Arcane Designer', 'sameAs': BASE + '/'}, 'inLanguage': 'en',
              'educationalLevel': 'Beginner', 'isAccessibleForFree': True,
              'offers': {'@type': 'Offer', 'category': 'Free', 'price': '0', 'priceCurrency': 'USD'},
              'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online'}},
             faq_schema(F['faq'])])

# bundle
B = P.BUNDLE
in_bundle = [m for m in P.MENU if m[0] != 'complete-bundle']
separate = sum(m[4] for m in in_bundle)
cards = ''.join(f'''<a class="ik" href="/courses/{s}/" data-r style="--d:{i * .06:.2f}s"><img src="{HEX(c)}" alt=""><div class="ik-top"><h3>{n}</h3><span>${pr}</span></div><p>{l}</p></a>'''
                for i, (s, n, l, c, pr) in enumerate(in_bundle))
cards += f'<div class="ik total" data-r style="--d:.3s"><div class="ik-top"><h3>All of it</h3><span class="was">${separate}</span></div><strong>${B["price"]}</strong><p>You save ${separate - B["price"]}.</p></div>'
bd = f'''{STYLE_ALL}
<main>
<section class="c-hero">
  <div class="wrap c-hero-grid">
    <div class="c-copy">
      <h1>{B["name"]}</h1>
      <p class="lead">{B["lead"]}</p>
      <div class="c-buy">
        <span class="c-price"><span class="was">${separate}</span>${B["price"]}</span>
        <a class="btn" href="{buy_url("complete-bundle")}">Buy the bundle <svg><use href="#arrow"/></svg></a>
        <a class="btn-quiet" href="#inside">See what&rsquo;s included</a>
      </div>
      {facts_html([f"{len(in_bundle)} kits", f"Save ${separate - B['price']}", "One business profile", "Certificates"])}
    </div>
    <div class="made k-made" aria-hidden="true">
      <img class="m-hx" src="/assets/hex-teal.webp" alt="" style="--s:54px;left:-18px;top:44%;--r:-12deg">
      <img class="m-hx" src="/assets/hex-pink.webp" alt="" style="--s:36px;right:6%;top:-14px;--r:10deg;--dl:-4s">
      <img class="k-arc" src="/assets/presents.webp" alt="">
      <div class="m-card k-stats"><b>Everything we teach</b><div class="row3"><div class="st"><strong>{len(in_bundle)}</strong><small>kits</small></div><div class="st"><strong>${B["price"]}</strong><small>all of it</small></div><div class="st"><strong>${separate - B["price"]}</strong><small>saved</small></div></div></div>
      <div class="m-card k-prompt"><small>Where to start</small><p>New to AI? Open the AI Beginner Kit first. Already using it? Pick the course you need this month.</p></div>
    </div>
  </div>
</section>

<section class="sec levels-sec" id="inside">
  <div class="wrap">
    <div class="sec-head" data-r>
      <h2>What&rsquo;s included</h2>
      <p class="lead">Learn AI by using it on real work: your marketing, your business, your website and your day.</p>
    </div>
    <div class="inc-kits">{cards}</div>
  </div>
</section>

{buy_card("Get the Complete Bundle", [f"All {len(in_bundle)} kits, ${separate} bought one at a time", "One business profile across every kit", "A certificate for each course you finish", "Updates when the tools change"], f'<span class="big-price">${B["price"]}</span>', 'Buy the bundle', buy_url("complete-bundle"), 'Most lessons work on free AI plans. The automation and build lessons say when a paid plan is needed.')}

{faq_sec("Questions about the bundle", B["faq"])}
</main>'''
page('/courses/complete-bundle/', 'The Complete Bundle: Every AI Course | Arcane Designer', plain(B['desc']), bd, cur='/courses/',
     schema=[crumbs(('Courses', '/courses/'), ('The Complete Bundle', '/courses/complete-bundle/')),
             {'@context': 'https://schema.org', '@type': 'Product', 'name': 'The Complete Arcane Designer Bundle', 'description': plain(B['desc']),
              'url': BASE + '/courses/complete-bundle/', 'brand': {'@id': ORG_ID},
              'offers': {'@type': 'Offer', 'price': str(B['price']), 'priceCurrency': 'USD', 'url': BASE + '/courses/complete-bundle/'}},
             faq_schema(B['faq'])])


page('/coming-soon/', 'Coming Soon | Arcane Designer', 'Our courses open early in the new year.', src('coming-soon'), noindex=True)

page('/about/', 'About Us | Arcane Designer',
     'We’re Nathan and Jordan, a Spokane marketing team using AI across email, social, content and websites. Arcane Designer is where we teach it.',
     src('about'), cur='/about/', schema=[crumbs(('About', '/about/')),
     {'@context': 'https://schema.org', '@type': 'AboutPage', 'url': BASE + '/about/', 'name': 'About Arcane Designer', 'mainEntity': {'@id': ORG_ID}}, ORG])

qs = anchor_faqs(src('questions')) + '\n' + OPEN_HASH
page('/questions/', 'AI Questions for Beginners, Work and Careers | Arcane Designer',
     'Get practical answers about learning AI, checking your work, showing AI skills on your résumé and choosing tools for marketing or a small business.',
     qs, cur='/questions/', schema=[crumbs(('Questions', '/questions/')), faq_schema(faqs_in(qs), '/questions/')])

page('/contact', 'Contact | Arcane Designer',
     'Send Arcane Designer a message about a course, training for your team or anything else. We read every message and reply by email.',
     Template(src('contact')).substitute(dict(SOCIAL)), cur='/contact', schema=[crumbs(('Contact', '/contact')),
     {'@context': 'https://schema.org', '@type': 'ContactPage', 'url': BASE + '/contact', 'name': 'Contact Arcane Designer', 'about': {'@id': ORG_ID}}])

page('/404', 'Page Not Found | Arcane Designer', 'This page doesn’t exist.', src('404'), noindex=True)
page('/refund/', 'Refund Policy | Arcane Designer', 'Our 14-day refund policy for Arcane Designer courses.', src('refund'), schema=[crumbs(('Refund policy', '/refund/'))])
page('/terms/', 'Terms of Use | Arcane Designer', 'The terms for using arcanedesigner.com and buying Arcane Designer courses.', src('terms'), schema=[crumbs(('Terms of use', '/terms/'))])
page('/privacy/', 'Privacy Policy | Arcane Designer', 'What Arcane Designer collects when you visit the site or buy a course, and the choices you have.', src('privacy'), schema=[crumbs(('Privacy policy', '/privacy/'))])

# ================================================================ blog
ALL_POSTS = json.load(open(os.path.join(TOOLS, 'blog.json')))
DRAFTS = [p for p in ALL_POSTS if p.get('draft')]   # "draft": true keeps a post off the site until it is approved
POSTS = sorted([p for p in ALL_POSTS if PREVIEW or not p.get('draft')], key=lambda p: (p['date'], p['title']), reverse=True)
LAYOUTS = {'brief'}            # article themes in css/blog.css (.blog-post--brief: light pink reading area)
for p in POSTS:
    assert p.get('layout', 'brief') in LAYOUTS, f'{p["slug"]}: unknown layout {p.get("layout")}'
PER_PAGE = 5
BLOG_CSS = f'<link rel="stylesheet" href="/css/blog.css?v={V}">\n'
BLOG_DESC = 'What changed in the AI tools you use, from new features to new models. Short, plain reads so you know what’s worth trying.'


def card(p, i, lead=False):
    art = f'<img src="{p["cover"]}" alt="" loading="lazy">' if p.get('cover') else '<span class="pat"></span>'
    cat = f'<span class="cat">{esc(p["category"])}</span>' if p.get('category') else ''
    return (f'<a class="pc{" lead" if lead else ""}" href="/blog/{p["slug"]}/" data-r style="--d:{i * .06:.2f}s">'
            f'<span class="pc-art">{art}</span>'
            f'<span class="pc-text"><span class="meta">{cat}<time datetime="{p["date"]}">{nice_date(p["date"])}</time></span>'
            f'<b class="pc-title">{esc(p["title"])}</b><span class="pc-sum">{esc(p["summary"])}</span>'
            f'<span class="pc-go">Read it <svg><use href="#arrow"/></svg></span></span></a>')


route = lambda n: '/blog/' if n == 1 else f'/blog/page/{n}/'
chunks = [POSTS[i:i + PER_PAGE] for i in range(0, len(POSTS), PER_PAGE)] or [[]]
list_css = open(os.path.join(TOOLS, 'pages', 'blog-list.css')).read()
for n, chunk in enumerate(chunks, 1):
    pager = ''
    if len(chunks) > 1:
        nums = ''.join(f'<a href="{route(k)}"{AC if k == n else ""}>{k}</a>' for k in range(1, len(chunks) + 1))
        prev = f'<a href="{route(n - 1)}" rel="prev">Newer</a>' if n > 1 else ''
        nxt = f'<a href="{route(n + 1)}" rel="next">Older</a>' if n < len(chunks) else ''
        pager = f'<nav class="pager" aria-label="Blog pages">{prev}<span class="pager-nums">{nums}</span>{nxt}</nav>'
    body = f'''<style>
{list_css}</style>
<main class="bl">
<section class="bl-hero">
  <img class="bl-hx" src="/assets/hex-pink.webp" alt="" aria-hidden="true" style="--s:42px;right:24%;top:32%;--r:12deg">
  <img class="bl-hx" src="/assets/hex-teal.webp" alt="" aria-hidden="true" style="--s:30px;right:34%;top:58%;--r:-8deg;--dl:-4s">
  <div class="wrap">
    <div class="bl-head">
      <h1>{'The blog.' if n == 1 else f'The blog, page {n}.'}</h1>
      <p class="lead">What changed in the AI tools you use, from new features to new models. Short reads, so you know what&rsquo;s worth trying.</p>
    </div>
  </div>
  <img class="bl-arc" src="/assets/laptop.webp" alt="" aria-hidden="true">
</section>
<section class="bl-list">
  <div class="wrap">
    <div class="pgrid">{''.join(card(p, i, lead=(i == 0 and n == 1)) for i, p in enumerate(chunk))}</div>
    {pager}
  </div>
</section>
</main>'''
    page(route(n), 'Blog | Arcane Designer' if n == 1 else f'Blog, Page {n} | Arcane Designer', BLOG_DESC, body, cur='/blog/', body_class='on-dark',
         schema=[crumbs(('Blog', '/blog/')),
                 {'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Arcane Designer Blog', 'url': BASE + '/blog/', 'publisher': {'@id': ORG_ID},
                  'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': BASE + f'/blog/{p["slug"]}/', 'datePublished': p['date']} for p in chunk]}],
         lastmod=max((p.get('updated', p['date']) for p in chunk), default=None))


def article(p):
    dates = f'<time datetime="{p["date"]}">{nice_date(p["date"])}</time>'
    if p.get("updated"):
        dates += f' <span>Last edited <time datetime="{p["updated"]}">{nice_date(p["updated"])}</time></span>'
    cover = f'<img class="blog-cover-art" src="{p["cover"]}" alt="">' if p.get('cover') else '<span class="blog-cover-art post-card-pattern" aria-hidden="true"></span>'
    body = f'<p class="blog-lead">{esc(p["lead"])}</p>' if p.get('lead') else ''
    if p.get('settings'):
        body += f'<dl class="blog-settings" aria-label="{attr(p.get("settings_label", "The settings"))}">' + ''.join(
            f'<div data-anim="up"><dt>{esc(s["name"])}</dt>\n          <dd><p>{esc(s["description"])}</p>'
            + (f'<p class="blog-settings-path">{esc(s["path"])}</p>' if s.get('path') else '') + '</dd>\n        </div>' for s in p['settings']) + '</dl>'
    for sec in p.get('sections', []):
        body += (f'<section id="{sec["id"]}"><div data-anim="up"><h2>{esc(sec["heading"])}</h2>'
                 + ''.join(f'<p>{esc(t)}</p>' for t in sec['paragraphs']) + '</div></section>')
    if p.get('related'):
        link = p['related']
        href = link['url']
        if not re.fullmatch(r'/(?:[a-z0-9-]+/)+(?:#[a-z0-9-]+)?', href):
            raise ValueError(f'Invalid internal link for {p["slug"]}: {href}')
        body += (f'<p class="blog-related">{esc(link["intro"])} '
                 f'<a class="link" href="{attr(href)}">{esc(link["label"])}</a>.</p>')
    if p.get('sources'):
        body += '<ul class="blog-source" aria-label="Further reading" data-anim="up">' + ''.join(
            f'<li><a href="{s["url"]}" target="_blank" rel="noopener">{esc(s["name"])}</a></li>' for s in p['sources']) + '</ul>'
    faq = ''
    if p.get('faq'):
        faq = ('\n      <section class="wrap blog-faq" id="faq" aria-labelledby="blog-faq-heading">\n'
               '        <h2 id="blog-faq-heading" data-anim="up">Frequently asked questions</h2>\n        <div class="faq">'
               + ''.join(f'<details data-anim="up"><summary>{esc(q)}</summary><div><p>{esc(a)}</p></div></details>' for q, a in p['faq'])
               + '</div>\n      </section>')
    return f'''<article class="blog-post blog-post--{p.get("layout", "brief")}">
      <header class="blog-cover">
        {cover}
        <div class="wrap blog-cover-grid">
          <div class="blog-headline">
            <a class="blog-back" href="/blog/">Blog</a>
            <h1>{esc(p["title"])}</h1><p>{esc(p["summary"])}</p>
            <div class="blog-meta">{dates}</div>
          </div>
        </div>
      </header>
      <div class="wrap blog-reading"><div class="blog-body">{body}</div></div>{faq}
    </article>'''


for p in POSTS:
    url = BASE + f'/blog/{p["slug"]}/'
    img = p.get('cover') or '/assets/og.png'
    schema = [crumbs(('Blog', '/blog/'), (p['title'], f'/blog/{p["slug"]}/')),
              {'@context': 'https://schema.org', '@type': 'BlogPosting', 'mainEntityOfPage': url, 'headline': p['title'], 'description': p['summary'],
               'datePublished': p['date'], 'dateModified': p.get('updated', p['date']), 'image': BASE + img, 'inLanguage': 'en',
               'author': {'@id': ORG_ID, '@type': 'Organization', 'name': 'Arcane Designer', 'url': BASE + '/'}, 'publisher': {'@id': ORG_ID}}]
    if p.get('faq'):
        schema.append(faq_schema(p['faq']))
    page(f'/blog/{p["slug"]}/', esc(f'{p["title"]} | Arcane Designer'), p['summary'], f'<main>\n{article(p)}\n</main>', cur='/blog/',
         body_class='post-page', schema=schema,
         extra=BLOG_CSS + f'<meta property="article:published_time" content="{p["date"]}">\n<meta property="article:modified_time" content="{p.get("updated", p["date"])}">\n', og_type='article', og_image=img, lastmod=p.get('updated', p['date']))

# ================================================================ old addresses forward to their new pages
MOVED = {'/kits/': '/courses/', **{f'/kits/{m[0]}/': f'/courses/{m[0]}/' for m in P.MENU}, '/podcast/': '/'}
for old, new in MOVED.items():
    write(old, f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved | Arcane Designer</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{BASE}{new}">
<meta http-equiv="refresh" content="0; url={new}">
<script>location.replace('{new}' + location.hash)</script>
</head>
<body>
<p>This page moved to <a href="{new}">{BASE}{new}</a>.</p>
</body>
</html>
''', index=False)

# ================================================================ blog feed (RSS), for readers, newsletters and AI search
def rfc822(d):
    return datetime.date.fromisoformat(d).strftime('%a, %d %b %Y 12:00:00 +0000')


items = ''.join(f'''  <item>
    <title>{esc(p["title"])}</title>
    <link>{BASE}/blog/{p["slug"]}/</link>
    <guid isPermaLink="true">{BASE}/blog/{p["slug"]}/</guid>
    <pubDate>{rfc822(p["date"])}</pubDate>
    {f'<category>{esc(p["category"])}</category>' if p.get("category") else ''}
    <description>{esc(p["summary"])}</description>
  </item>
''' for p in POSTS[:20])
with open('blog/feed.xml', 'w') as f:
    f.write(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Arcane Designer Blog</title>
  <link>{BASE}/blog/</link>
  <atom:link href="{BASE}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>{esc(BLOG_DESC)}</description>
  <language>en-us</language>
  {f'<lastBuildDate>{rfc822(POSTS[0]["date"])}</lastBuildDate>' if POSTS else ''}
{items}</channel>
</rss>
''')

# ================================================================ llms.txt: a plain summary of the site for AI tools (llmstxt.org)
def strip_md(t):
    return plain(t).replace('\n', ' ')


llms = [f'# Arcane Designer', '', f'> {ORG["description"]} Based in {ORG["address"]["addressLocality"]}, Washington. '
        'AI for Marketing includes 35 lessons across four levels: Brand Brain, Ask, Automate and Build.', '',
        'Arcane Designer LLC is run by Nathan and Jordan, a Spokane marketing team who use AI across email, social, content and websites. '
        'They also host the AI Monday podcast about AI news, tools and leaders.', '', '## Courses', '']
llms += [f'- [{name}]({BASE}/courses/{slug}/): {line}.' for slug, name, line, _ in COURSES]
llms += [f'- [Free 7-day guide]({BASE}/free-guide/): {plain(F["desc"])}',
         f'- [All courses]({BASE}/courses/): what each course covers and who it is for.', '',
         '## Questions, answered', '']
llms += [f'- [{strip_md(q)}]({BASE}/questions/#{slugify(q)}): {strip_md(a)}' for q, a in faqs_in(qs)]
llms += ['', '## Blog', '']
llms += [f'- [{p["title"]}]({BASE}/blog/{p["slug"]}/) ({p["date"]}): {p["summary"]}' for p in POSTS]
llms += ['', '## Company', '', f'- [About]({BASE}/about/): who we are and why we teach AI this way.',
         f'- [Contact]({BASE}/contact): questions about a course or training for a team.',
         f'- [Blog feed]({BASE}/blog/feed.xml)']
llms += [f'- [Arcane Designer on {n}]({u})' for n, u in SOCIAL] + ['', '## AI Monday podcast', '']
llms += [f'- [AI Monday on {n}]({u})' for n, u in PODCAST] + ['']
open('llms.txt', 'w').write('\n'.join(llms))

# ================================================================ sitemap
with open('sitemap.xml', 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for r, mod in WRITTEN:
        f.write(f'  <url><loc>{BASE}{r}</loc>' + (f'<lastmod>{mod}</lastmod>' if mod else '') + '</url>\n')
    f.write('</urlset>\n')
print(f'{len(WRITTEN)} pages in the sitemap, {len(MOVED)} forwarding pages, {len(POSTS)} posts, {len(DRAFTS)} drafts waiting, llms.txt and blog/feed.xml')
