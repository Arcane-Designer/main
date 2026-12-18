# Adding a blog post

Every post is one entry in `tools/blog.json` (a list). Add the new entry anywhere in the list, put its cover image in `assets/blog/`, then run `python3 tools/build.py` from the repo root.

The builder sorts posts newest first by `date` and puts five on each page: `/blog/` is page 1, then `/blog/page/2/`, `/blog/page/3/` and so on, with page numbers at the bottom once there are more than five. Each post gets its own page at `/blog/<slug>/`, plus sitemap and search data (BlogPosting, and FAQPage when it has FAQs).

What to cover: mostly recent changes in AI tools (new features, launches, models). Publish practical guides alongside tool news. The full training belongs in the courses.

When a published article, answer or course helps with the task, add one contextual link before the sources. Use the optional `related` field shown below. Check the destination and any question anchor in the public build. The builder adds a space before the linked words and a period after them.

## Entry format

```json
{
  "slug": "canva-generative-ai-controls",
  "date": "2026-11-20",
  "related": {"intro": "For a photo you already have, see", "label": "how Canva Craft builds a design around it", "url": "/blog/canva-craft-image-references/"},
  "layout": "brief",
  "category": "Tool update",
  "title": "Canva now lets you turn off its generative AI tools",
  "summary": "One or two sentences. Shown under the title, on the card and in search results.",
  "cover": "/assets/blog/canva-ai-controls.jpg",
  "lead": "The opening paragraph, shown in bold.",
  "settings_label": "Canva’s two AI settings",
  "settings": [
    { "name": "Setting name", "description": "What it does.", "path": "Profile / Settings / Permissions" }
  ],
  "sections": [
    { "id": "short-anchor", "heading": "Section heading", "paragraphs": ["Paragraph one.", "Paragraph two."] }
  ],
  "sources": [
    { "name": "Link text", "url": "https://example.com/announcement" }
  ],
  "faq": [
    ["Question?", "Answer."]
  ]
}
```

Required: `slug` (lowercase words with hyphens; becomes the address), `date` (YYYY-MM-DD), `title`, `summary`.

Optional: `category` (small label on the card, like "Tool update", "Model launch", "New feature"), `cover` (wide image, about 1800×900; without one the card and cover use a brand pattern), `lead`, `settings` (the two-column box; leave it out for posts that aren't about settings), `sections`, `sources`, `faq`, `updated` (YYYY-MM-DD, if the post is revised).

`layout`: `brief` is the only article theme so far (dark cover with the light pink reading area). New themes are added in `css/blog.css` as `.blog-post--<name>` and listed in `LAYOUTS` in `tools/build.py`.

Write text with real apostrophes and quotes (’ “ ”). Plain text only: no HTML in the fields.

## Drafts

Add `"draft": true` to an entry to keep it off the site. Run `python3 tools/build.py --drafts` to build an isolated local preview in `.draft-preview/`. Use `python3 -m http.server --bind 127.0.0.1 --directory .draft-preview` to view it. The normal build excludes drafts. Source files in this public repository are readable even for unpublished posts. To publish a draft, remove that line and rebuild normally. Keep the original publication date on later edits. Set `updated` to the YYYY-MM-DD date of a substantive edit to display “Last edited” beside the original date.

## Guides (evergreen posts)

Alongside tool news, the blog carries evergreen guides (`"category": "Guide"`) planned in `tools/blog-queue.json`. They are written so search engines and AI assistants can quote them:

- The title is the question people type, in their words.
- `lead` answers it in two to four sentences (about 40 to 60 words) that make sense on their own.
- Section headings are questions or steps, and each section opens with its answer.
- Name real tools and real numbers, check every fact the week it publishes and add `updated` when a post is revised.
- End with three FAQs. Link to a course only where it genuinely helps.
- Example businesses (like Sunny Paws, Spokane) are described as examples, never as customers.

## Search and AI files the builder writes

`sitemap.xml`, `blog/feed.xml` (RSS, newest 20 posts) and `llms.txt` (a plain summary of the site, every Questions answer and every post, for AI tools) are all regenerated on each build. Every Questions answer has its own address, such as `/questions/#what-is-a-prompt`.
