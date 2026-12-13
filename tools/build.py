#!/usr/bin/env python3
"""Writes every page of arcanedesigner.com. Run from the repo root:  python3 tools/build.py

The shared head (search and sharing details), header and footer live here, so every page matches.
Each page's own content is in tools/pages/<name>.html (its <style>, its <main> and any page script).
Blog posts come from tools/blog.json (format in tools/BLOG.md).
Bump V after changing css/ or js/ so browsers fetch the new files.
neosai/ is a separate personal app and is never touched."""
import datetime, html, json, os, re, sys

V = '6'
BASE = 'https://arcanedesigner.com'
YEAR = datetime.date.today().year
LINKEDIN = 'https://www.linkedin.com/company/arcane-designer/'
LINKEDIN_NATHAN = 'https://www.linkedin.com/in/nathan-gellatly/'
LINKEDIN_JORDAN = 'https://www.linkedin.com/in/jordangellatly/'
PODCAST = [('YouTube', 'https://www.youtube.com/@AIMonday'),
           ('Spotify', 'https://open.spotify.com/show/3YuS205Pz6owg1eH1KXLul'),
           ('Apple Podcasts', 'https://podcasts.apple.com/us/podcast/ai-monday-ai-news-tools-and-leaders/id6834921078'),
           ('Instagram', 'https://www.instagram.com/aimondaypod/')]
COURSES = [('ai-for-marketing', 'AI for Marketing', 'Posts, emails and ads with AI', 'teal')]   # the Courses menu
FONTS = ('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Figtree:wght@400;500;600;700'
         '&family=Archivo:wdth,wght@90..112,500..800&display=swap')
TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
os.chdir(ROOT)

ORG_ID = BASE + '/#org'
ORG = {'@context': 'https://schema.org', '@type': 'Organization', '@id': ORG_ID, 'name': 'Arcane Designer',
       'legalName': 'Arcane Designer LLC', 'url': BASE + '/', 'logo': BASE + '/android-chrome-512x512.png',
       'image': BASE + '/assets/og.png',
       'description': 'Practical AI courses for business owners, marketers and everyday people.',
       'founder': [{'@type': 'Person', 'name': 'Nathan', 'sameAs': LINKEDIN_NATHAN},
                   {'@type': 'Person', 'name': 'Jordan', 'sameAs': LINKEDIN_JORDAN}],
       'address': {'@type': 'PostalAddress', 'addressLocality': 'Spokane', 'addressRegion': 'WA', 'addressCountry': 'US'},
       'sameAs': [LINKEDIN] + [u for _, u in PODCAST]}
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
    s = re.sub(r'[^a-z0-9]+', '-', plain(t).lower().replace('’', '').replace("'", '')).strip('-')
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
  function open() { var d = location.hash && document.getElementById(location.hash.slice(1));
    if (d && d.tagName === 'DETAILS') { d.open = true; scrollTo(0, d.getBoundingClientRect().top + scrollY - 110); } }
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
{extra}'''
    for sc in schema:
        s += '<script type="application/ld+json">' + json.dumps(sc, ensure_ascii=False) + '</script>\n'
    return s


def header(cur):
    items = ''.join(f'<a class="dd-item" href="/courses/{slug}/"><img src="{HEX(c)}" alt=""><span><b>{name}</b><small>{line}</small></span></a>'
                    for slug, name, line, c in COURSES)
    top = AC if cur.startswith('/courses/') else ''
    link = lambda h, t: f'<a href="{h}"{AC if cur.startswith(h) else ""}>{t}</a>'
    return f'''<header class="site-head" id="head">
  <div class="wrap">
    <div class="head-bar">
      <a class="brand" href="/" aria-label="Arcane Designer home">{BRAND}</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span></button>
      <nav class="nav" id="nav" aria-label="Main"><div class="nav-dd"><a class="dd-top" href="/courses/"{top} aria-haspopup="true" aria-expanded="false">Courses <svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></a><div class="dd-panel">{items}<a class="dd-all" href="/courses/">See all courses <svg><use href="#arrow"/></svg></a></div></div>{link("/blog/", "Blog")}{link("/questions/", "Questions")}{link("/about/", "About")}<a class="btn" href="/courses/ai-for-marketing/">Start learning</a></nav>
    </div>
  </div>
</header>'''


def footer():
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
        <a class="btn" href="/courses/ai-for-marketing/">Start learning</a>
      </div>
      <div class="foot-cols">
        <div class="foot-col"><b>Learn</b><a href="/courses/">Courses</a><a href="/courses/ai-for-marketing/">AI for Marketing</a><a href="/questions/">Questions</a></div>
        <div class="foot-col"><b>Company</b><a href="/about/">About</a><a href="/blog/">Blog</a></div>
        <div class="foot-col"><b>AI Monday podcast</b>{pod}</div>
        <div class="foot-col"><b>Get in touch</b><a href="/contact">Contact</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></div>
      </div>
    </div>
    <div class="foot-base"><span>&copy; {YEAR} Arcane Designer LLC</span><span>Spokane, Washington</span></div>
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
    main = main.replace('<main>', '<main id="main">', 1).replace('<main class=', '<main id="main" class=', 1)
    out = head(title, desc, route, schema, noindex, og_type, og_image, extra + (style.group(0) + '\n' if style else ''))
    out += f'<script src="/js/site.js?v={V}"></script>\n</head>\n<body{f" class={chr(34)}{body_class}{chr(34)}" if body_class else ""}>\n'
    out += '<a class="skip" href="#main">Skip to content</a>\n' + SPRITE + '\n\n' + header(cur) + '\n\n' + main + '\n\n' + footer() + '\n'
    out += (tail + '\n' if tail else '') + '</body>\n</html>\n'
    write(route, out, index=not noindex, lastmod=lastmod)


def src(name):
    return open(os.path.join(TOOLS, 'pages', name + '.html')).read()


# ================================================================ pages
home = src('home')
page('/', 'Practical AI Courses for Everyday Work | Arcane Designer',
     'Learn to use AI on the work you already do. Practical courses for business owners, marketers and everyday people, built around real tasks.',
     home, schema=[ORG, WEBSITE] + ([faq_schema(faqs_in(home))] if faqs_in(home) else []))

courses = src('courses')
page('/courses/', 'AI Courses | Arcane Designer',
     'Practical AI courses you can start right away. Each one walks you through real tasks with tools like ChatGPT and Claude, at your own pace.',
     courses, cur='/courses/', schema=[crumbs(('Courses', '/courses/')),
     {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Arcane Designer courses', 'itemListElement': [
         {'@type': 'ListItem', 'position': i + 1, 'url': BASE + f'/courses/{slug}/', 'name': name} for i, (slug, name, _, _) in enumerate(COURSES)]}])

afm = src('ai-for-marketing')
page('/courses/ai-for-marketing/', 'AI for Marketing Course | Arcane Designer',
     'Use AI to write posts, emails and ads in your own voice, then put the routine work on a schedule. Six practical lessons at three levels: Ask, Automate and Build.',
     afm, cur='/courses/', schema=[crumbs(('Courses', '/courses/'), ('AI for Marketing', '/courses/ai-for-marketing/')),
     {'@context': 'https://schema.org', '@type': 'Course', 'name': 'AI for Marketing',
      'description': 'Use AI to write posts, emails and ads in your own voice, then put the routine work on a schedule.',
      'url': BASE + '/courses/ai-for-marketing/', 'provider': {'@id': ORG_ID, '@type': 'Organization', 'name': 'Arcane Designer', 'sameAs': BASE + '/'},
      'inLanguage': 'en', 'educationalLevel': 'Beginner',
      'offers': {'@type': 'Offer', 'category': 'Paid', 'price': '97', 'priceCurrency': 'USD'},
      'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': 'PT%dM' % sum(int(m) for m in re.findall(r'(\d+) min', afm))}},
     faq_schema(faqs_in(afm))])

page('/coming-soon/', 'Coming Soon | Arcane Designer', 'Our courses open early in the new year.', src('coming-soon'), noindex=True)

page('/about/', 'About Us | Arcane Designer',
     'We’re Nathan and Jordan, a Spokane marketing team using AI across email, social, content and websites. Arcane Designer is where we teach it.',
     src('about'), cur='/about/', schema=[crumbs(('About', '/about/')),
     {'@context': 'https://schema.org', '@type': 'AboutPage', 'url': BASE + '/about/', 'name': 'About Arcane Designer', 'mainEntity': {'@id': ORG_ID}}, ORG])

qs = anchor_faqs(src('questions')) + '\n' + OPEN_HASH
page('/questions/', 'AI Questions, Answered Plainly | Arcane Designer',
     'Plain answers to common questions about AI: how to get started, which tool to use, what a prompt is, using AI for marketing and learning it at your own pace.',
     qs, cur='/questions/', schema=[crumbs(('Questions', '/questions/')), faq_schema(faqs_in(qs), '/questions/')])

page('/contact', 'Contact | Arcane Designer',
     'Send Arcane Designer a message about a course, training for your team or anything else. We read every message and reply by email.',
     src('contact'), cur='/contact', schema=[crumbs(('Contact', '/contact')),
     {'@context': 'https://schema.org', '@type': 'ContactPage', 'url': BASE + '/contact', 'name': 'Contact Arcane Designer', 'about': {'@id': ORG_ID}}])

page('/404', 'Page Not Found | Arcane Designer', 'This page doesn’t exist.', src('404'), noindex=True)

# ================================================================ blog
ALL_POSTS = json.load(open(os.path.join(TOOLS, 'blog.json')))
DRAFTS = [p for p in ALL_POSTS if p.get('draft')]   # "draft": true keeps a post off the site until it is approved
PREVIEW = '--drafts' in sys.argv   # python3 tools/build.py --drafts builds drafts too, to look at them locally (don't commit that build)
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
         lastmod=chunk[0]['date'] if chunk else None)


def article(p):
    """The article markup, unchanged from the approved design."""
    cover = f'<img class="blog-cover-art" src="{p["cover"]}" alt="">' if p.get('cover') else '<span class="blog-cover-art post-card-pattern" aria-hidden="true"></span>'
    body = f'<p class="blog-lead">{esc(p["lead"])}</p>' if p.get('lead') else ''
    if p.get('settings'):
        body += f'<dl class="blog-settings" aria-label="{attr(p.get("settings_label", "The settings"))}">' + ''.join(
            f'<div data-anim="up"><dt>{esc(s["name"])}</dt>\n          <dd><p>{esc(s["description"])}</p>'
            + (f'<p class="blog-settings-path">{esc(s["path"])}</p>' if s.get('path') else '') + '</dd>\n        </div>' for s in p['settings']) + '</dl>'
    for sec in p.get('sections', []):
        body += (f'<section id="{sec["id"]}"><div data-anim="up"><h2>{esc(sec["heading"])}</h2>'
                 + ''.join(f'<p>{esc(t)}</p>' for t in sec['paragraphs']) + '</div></section>')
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
            <div class="blog-meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time></div>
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
MOVED = {'/kits/': '/courses/', '/kits/ai-for-marketing/': '/courses/ai-for-marketing/', '/kits/ai-beginner/': '/courses/',
         '/kits/start-a-business/': '/courses/', '/kits/build-your-website/': '/courses/', '/kits/top-100-prompts/': '/courses/',
         '/kits/complete-bundle/': '/courses/', '/free-guide/': '/', '/podcast/': '/'}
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
        'Courses teach AI by doing real work in three levels: Ask (get good answers), Automate (put routine work on a schedule) '
        'and Build (make your own tools).', '',
        'Arcane Designer LLC is run by Nathan and Jordan, a Spokane marketing team who use AI across email, social, content and websites. '
        'They also host the AI Monday podcast about AI news, tools and leaders.', '', '## Courses', '']
llms += [f'- [{name}]({BASE}/courses/{slug}/): {line}.' for slug, name, line, _ in COURSES]
llms += [f'- [All courses]({BASE}/courses/): what each course covers and who it is for.', '',
         '## Questions, answered', '']
llms += [f'- [{strip_md(q)}]({BASE}/questions/#{slugify(q)}): {strip_md(a)}' for q, a in faqs_in(qs)]
llms += ['', '## Blog', '']
llms += [f'- [{p["title"]}]({BASE}/blog/{p["slug"]}/) ({p["date"]}): {p["summary"]}' for p in POSTS]
llms += ['', '## Company', '', f'- [About]({BASE}/about/): who we are and why we teach AI this way.',
         f'- [Contact]({BASE}/contact): questions about a course or training for a team.',
         f'- [Blog feed]({BASE}/blog/feed.xml)', '', '## Optional', '']
llms += [f'- [AI Monday on {n}]({u})' for n, u in PODCAST] + [f'- [LinkedIn]({LINKEDIN})', '']
open('llms.txt', 'w').write('\n'.join(llms))

# ================================================================ sitemap
with open('sitemap.xml', 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for r, mod in WRITTEN:
        f.write(f'  <url><loc>{BASE}{r}</loc>' + (f'<lastmod>{mod}</lastmod>' if mod else '') + '</url>\n')
    f.write('</urlset>\n')
print(f'{len(WRITTEN)} pages in the sitemap, {len(MOVED)} forwarding pages, {len(POSTS)} posts, {len(DRAFTS)} drafts waiting, llms.txt and blog/feed.xml')
