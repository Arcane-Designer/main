"""Prepare only the public Arcane Designer files for Cloudflare Workers Static Assets."""
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

if len(sys.argv) != 1:
    raise SystemExit("Run python3 tools/cloudflare.py without preview flags.")
import build  # Generate the same production pages as python3 tools/build.py.

root = Path(build.ROOT)
out = root / '.cloudflare-dist'
if out.is_symlink():
    raise ValueError("Output cannot be a symbolic link.")
if out.exists():
    if not (out / '_redirects').is_file():
        raise ValueError("Output directory already exists without a previous build.")
    shutil.rmtree(out)
out.mkdir()


def copy(rel):
    src = root / rel
    if src.resolve() != src or not src.is_file() or src.stat().st_size > 25 * 1024 * 1024:
        raise ValueError(f'Invalid or oversized asset: {rel}')
    dest = out / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def page_file(path):
    return path.lstrip('/') + ('index.html' if path.endswith('/') else '.html')


class Links(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.links = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.links.extend(v for k, v in attrs if k in ('src', 'href') and v)


urls = [r for r, _ in build.WRITTEN]
if not {'/', '/courses/', '/free-guide/', '/contact', '/blog/', '/privacy/'} <= set(urls):
    raise ValueError("Missing core page")
if len(urls) != len(set(urls)):
    raise ValueError("Duplicate canonical page")
if any('/blog/' + post['slug'] + '/' in urls for post in build.DRAFTS):
    raise ValueError("Draft article included in sitemap")
for route in urls + ['/404', '/coming-soon/']:
    copy(page_file(route))
for rel in ('blog/feed.xml', 'robots.txt', 'sitemap.xml', 'llms.txt', 'favicon.ico',
            'apple-touch-icon.png', 'android-chrome-192x192.png', 'android-chrome-512x512.png',
            'favicon-16x16.png', 'favicon-32x32.png', 'favicon-48x48.png'):
    copy(rel)
for directory, extensions in {
    'css': {'.css'}, 'js': {'.js'}, 'assets': {'.png', '.webp', '.jpeg', '.jpg', '.svg', '.avif', '.gif', '.woff2'},
    'neosai': {'.html', '.js', '.webmanifest', '.ico', '.svg', '.png', '.css', '.webp'}
}.items():
    for file in (root / directory).rglob('*'):
        if any(part.startswith('.') for part in file.relative_to(root).parts):
            continue
        if file.is_file() and file.suffix.lower() in extensions:
            copy(file.relative_to(root))
for app_file in ('index.html', 'characters.js', 'dashboard.js', 'manifest.webmanifest',
                 'favicon.ico', 'favicon.svg', 'apple-touch-icon.png', 'favicon-16x16.png',
                 'favicon-32x32.png', 'favicon-48x48.png', 'android-chrome-192x192.png',
                 'android-chrome-512x512.png'):
    if not (out / 'neosai' / app_file).is_file():
        raise ValueError(f'Missing Neosai file: {app_file}')
for route in urls + ['/404', '/coming-soon/']:
    text = (out / page_file(route)).read_text()
    if route in urls and (f'rel="canonical" href="{build.BASE}{route}"' not in text or 'name="robots" content="noindex' in text):
        raise ValueError(f'Indexing mismatch: {route}')
    for link in Links(text).links:
        url = urlsplit(urljoin(build.BASE + route, link))
        if url.netloc != urlsplit(build.BASE).netloc or url.path in build.MOVED:
            continue
        if not any((out / f).is_file() for f in (url.path.lstrip('/'), page_file(url.path))):
            raise ValueError(f'Missing internal destination on {route}: {url.path}')
for xml in ('sitemap.xml', 'blog/feed.xml'):
    ElementTree.parse(out / xml)
redirects = []
for old, new in build.MOVED.items():
    if new not in urls or old in urls or not re.fullmatch('/[a-z0-9/-]+/', old):
        raise ValueError(f'Unexpected redirect: {old} to {new}')
    redirects.extend(f'{path} {new} 301' for path in (old, old[:-1], old + 'index.html'))
(out / '_redirects').write_text('\n'.join(redirects) + '\n')
print(f'Cloudflare build ready with {len(redirects)} redirect rules.')
