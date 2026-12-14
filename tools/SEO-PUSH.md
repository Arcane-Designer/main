# The SEO and AEO push (Nathan's playbook, launch to March)

Ads stay at about $100 in January, so search is the main way people find us. The scheduled tasks do the repeat work. Nathan does the parts only a person can: approving, putting our names on things and earning mentions on other sites. AI assistants mostly cite pages that other places already talk about, so the mentions matter as much as the posts.

## Before Jan 1 (about 1 hour, once)

- Merge the SEO branch, then add arcanedesigner.com to Google Search Console and submit https://arcanedesigner.com/sitemap.xml.
- Import the site into Bing Webmaster Tools from Search Console (Bing's index feeds Copilot and other AI search).
- Approve the first two guides in `tools/blog.json` (remove `"draft": true`).

## Every week (about 2 hours)

1. Review and merge the guide the drafting task opened as a pull request (15 minutes). Check the facts it lists.
2. Put a name on it: guides by Nathan or Jordan, with a line on why you know this. Named people with real experience get cited more than a company byline. (Needs a small byline field in build.py; ask Claude.)
3. Share it once where our buyers are: LinkedIn post from your own profile, and one honest answer on a forum or group where someone asked that exact question, linking only if it helps.
4. Mention it on AI Monday when it fits, and link the episode from the post.
5. Ask for one mention: a Spokane outlet, a podcast guest spot, a partner's resources page or Launch Spokane. One a week adds up to a dozen by March.

## Every month (30 minutes)

- Read the visibility report from the monthly task: which questions we show up for in search and AI answers, and who gets cited instead.
- In Search Console, look at which questions bring impressions but few clicks, and tell Claude to rewrite those titles and opening answers.
- Pick next month's guides from questions people actually searched (Search Console "Queries") and add them to `tools/blog-queue.json`.

## What runs on its own (after Jordan switches it on)

- Weekly drafting task: next guide drafted, pull request opened (tools/BLOG-AUTOMATION.md).
- Monthly freshness task: stale facts fixed in one pull request.
- Monthly visibility check: the report above.
- Every build refreshes the sitemap, RSS feed and llms.txt.

## Bigger moves worth considering

- Two guides a week instead of one through February, if review time allows. Claude can fill the queue with 12 more questions.
- AI Monday episode pages on the site with show notes and a transcript: long, original, quotable text that nobody else has.
