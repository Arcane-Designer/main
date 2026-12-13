# Blog automation (planned, not switched on)

A weekly scheduled task drafts the next guide from `tools/blog-queue.json` and opens a pull request. Nothing reaches the live site until a person merges it.

## The weekly drafting job (Thursdays, 7 AM Pacific)

1. Pick the first entry in `tools/blog-queue.json` with `"status": "planned"` whose `date` is within the next 12 days. If none, stop.
2. Research it on the web: current tool names, plans, prices and settings. Keep the sources.
3. Write the post into `tools/blog.json` with `"draft": true`, following the Guides rules in `tools/BLOG.md`.
4. Set the queue entry's `status` to `drafted`. Run `python3 tools/build.py`.
5. Push a branch `blog/<slug>` and open a pull request titled “Blog draft: <title>”, with the target question, the sources and a list of facts a person should check.
6. To publish: remove `"draft": true` in the pull request, rebuild and merge.

## The monthly freshness job (first Monday, 7 AM Pacific)

1. For every published guide older than 60 days, re-check its facts against current sources.
2. Fix what changed, set `updated` to today, rebuild, and open one pull request “Blog freshness: <month>” listing each change. If nothing changed, report that and stop.

## The monthly visibility check (same day)

Search each guide's `target_query` and note whether arcanedesigner.com shows up in the results. Report a short table (query, where we appear, who is cited instead) so the next posts can aim at the gaps.
