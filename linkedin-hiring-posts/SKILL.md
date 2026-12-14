---
name: linkedin-hiring-posts
description: "Use when searching for jobs that are announced in LinkedIn posts rather than in job listings: \"find hiring posts\", \"search LinkedIn posts for jobs\", \"why didn't we find this post\", \"jobs where they say send your CV\", or any job search where the user wants posts from recruiters and companies, not only job boards. Runs LinkedIn's own post search in the user's logged-in Chrome, reads the posts, and returns a table of company, role, location, how to apply and fit."
---

# LinkedIn hiring posts

Many openings never reach a job board or a careers page. A recruiter or a company posts "We're hiring, send your CV to careers@…" and that is the whole ad. Job-board connectors and ATS indexes (JobSweep, Workable, Himalayas, Greenhouse, Ashby and the like) never see these posts. Web search almost never indexes posts from the past few weeks either. The only reliable source is LinkedIn's own post search, and it needs a logged-in session.

So: **search posts in the user's logged-in Chrome**. Don't treat web search or a job-board API as a substitute, and don't report "nothing found" from them.

## Inputs

Take these from the conversation, the user's CV or their career notes. Ask only for what's missing:

- **Roles:** titles and seniority, e.g. senior frontend, full stack, frontend lead, engineering manager.
- **Core stack or keywords:** e.g. React, Next.js, TypeScript.
- **Locations:** countries, regions ("Gulf", "any country in Europe") and whether remote counts. Expand regions into countries: Gulf = Saudi Arabia, UAE, Qatar, Kuwait, Bahrain, Oman.
- **Window:** past 24 hours or past week. Default to past week.

## Browser

Use the user's own Chrome, which is already signed in to LinkedIn: the browser-use MCP (`browser_exec`) attaches to it, or Claude in Chrome / `--chrome`. A fresh Playwright profile isn't signed in, and LinkedIn then shows only the sign-in wall.

If no signed-in browser is available, say so and hand the user the search URLs below to open themselves. Never ask for their LinkedIn password.

**Read only.** Never like, comment, react, repost, follow, connect, message or apply. Never click "Easy Apply" or "Send". LinkedIn restricts automated use, so keep the footprint small: run one search at a time, wait a few seconds between pages, read no more than about 3 pages of results per search, and stop at once on a CAPTCHA, a "unusual activity" warning or a sign-in prompt. Tell the user if any of those happen.

## Search URLs

Post search, newest first, filtered by date:

```
https://www.linkedin.com/search/results/content/?keywords=<url-encoded query>&datePosted=%22past-week%22&sortBy=%22date_posted%22
```

`datePosted` takes `%22past-24h%22`, `%22past-week%22` or `%22past-month%22`.

Build one query per role × location group, for example:

- `hiring "senior frontend" react egypt`
- `"we're hiring" "front-end" "send your CV" dubai`
- `hiring react OR next.js "careers@" riyadh`
- `hiring "full stack" typescript remote`
- `hiring "frontend lead" OR "engineering manager" react berlin`

Phrases that catch posts that are actually hiring: `hiring`, `"we're hiring"`, `"join our team"`, `"send your CV"`, `"careers@"`, `"apply now"`. In the Gulf and Egypt, Arabic posts are common too: also try `مطلوب` or `توظيف` with the role in English.

Group nearby countries into one query (`dubai OR abu dhabi OR riyadh OR doha`) rather than running one query per country. That keeps the number of searches small.

## Reading results

For each post in the results:

1. Expand "…see more" so you get the whole text.
2. Skip it if it's a job seeker's "open to work" post, a congratulation or a repost with no role, or older than the window.
3. Pull out the company, roles, location or remote, the way to apply (email, form, link or "DM"), the post date and the post URL. A post URL looks like `https://www.linkedin.com/feed/update/urn:li:activity:<id>/`.
4. Note what the post doesn't say (salary, visa, relocation) instead of guessing it.

Dedupe on the activity id and on company + role. The same opening is often reposted by several recruiters.

## Output

Lead with the count, then one table, best fit first:

| Company | Role | Location | How to apply | Posted | Fit and gap |
|---|---|---|---|---|---|
| [Company](post URL) | Senior Front-End Developer | Cairo, on-site | CV to careers@company.com | 1w | React/TS match; on-site only |

Then:

- Which searches ran, and which returned nothing.
- Anything that cut the run short, such as a CAPTCHA, a rate limit or a sign-in wall.
- The search URLs, so the user can bookmark and re-run them.

Offer next steps in one line, e.g. tailor the CV for the top match or draft the application email. Don't send any email or application without the user's explicit OK.
