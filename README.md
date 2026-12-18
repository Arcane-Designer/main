# Arcane Designer website

arcanedesigner.com. Practical AI courses for business owners, marketers and everyday people, from Arcane Designer LLC in Spokane. Static HTML, CSS and JS on Cloudflare Workers Static Assets, no framework.

## Pages

| Address | What it is | Source |
|---|---|---|
| `/` | Home | `tools/pages/home.html` |
| `/courses/` | All courses | `tools/pages/courses.html` |
| `/courses/ai-for-marketing/` | AI for Marketing course | `tools/pages/ai-for-marketing.html` |
| `/coming-soon/` | Where "Buy the course" goes until checkout opens (not indexed) | `tools/pages/coming-soon.html` |
| `/about/` | About Nathan, Jordan and Arc | `tools/pages/about.html` |
| `/questions/` | AI questions, answered plainly | `tools/pages/questions.html` |
| `/contact` | Contact form (Formspree) | `tools/pages/contact.html` |
| `/blog/`, `/blog/page/N/`, `/blog/<slug>/` | Blog list and posts | `tools/blog.json` (see `tools/BLOG.md`) |
| `/404.html` | Page not found | `tools/pages/404.html` |

The old `/kits/...`, `/free-guide/` and `/podcast/` addresses forward to their new pages (list in `MOVED` in `tools/build.py`).

`neosai/` is Nathan's separate personal app. Leave it alone when working on the business site.

## Editing

The HTML is generated. Each page's own content (its styles and its `<main>`) is in `tools/pages/`. The shared head (titles, descriptions, sharing image, search data), header and footer are in `tools/build.py`. After any change run:

```
python3 tools/build.py
```

That rewrites every page, the forwarding pages and `sitemap.xml`. Shared styles: `css/site.css`; article styles: `css/blog.css`; behavior: `js/site.js`. Bump `V` in `tools/build.py` after changing CSS or JS so browsers fetch the new files.

The sharing image `assets/og.png` comes from `tools/og.html` (render command inside it).

## Publishing

Push or merge into `main` as usual. [Publish Arcane Designer](https://github.com/Arcane-Designer/main/actions/workflows/cloudflare.yml) builds and deploys the website automatically. You only need GitHub write access for normal edits and blog posts.

To check a release locally, run `python3 tools/cloudflare.py` from the repo root. It runs the site generator, checks links and indexing, and prepares `.cloudflare-dist/` with the public pages, assets, Neosai and permanent redirects. Keep new public assets in the published folders and update the build script if adding a new folder or file type. Keep drafts in the existing draft workflow.

The production Worker is `arcane-designer-site`. Domain routing and the HTTPS and www redirect are managed in Cloudflare separately from publishing.

## Brand

Colors: ink `#18163A`, teal `#08D8A0`, blue `#238DBB`, pink `#FF6B93`. The hexagons come from the logo. Arc (the mascot) art is in `assets/`. Fonts: Archivo (headings), Figtree (body), Bebas Neue (wordmark and numbers). Copy follows `Brand/AI-Tone-Guide.md` in the project folder: plain, no em dashes, no hype words.
