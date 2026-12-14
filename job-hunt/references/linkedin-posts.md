# LinkedIn hiring posts

Many openings exist only as a post: "We're hiring, send your CV to careers@…". Job-board connectors, ATS indexes and web search don't see these. The only working source is LinkedIn's own post search, and it needs a logged-in session.

## Browser

Use the user's Chrome, already signed in to LinkedIn: the browser-use MCP (`browser_exec`) attaches to it, or Claude in Chrome / `--chrome`. Chrome asks "Allow remote debugging?" once per agent session. Tell the user to click Allow. A fresh Playwright profile isn't signed in and only sees the sign-in wall.

If there's no signed-in browser, say so and give the user the search URLs to open themselves. Never ask for their LinkedIn password.

**Read only.** Never like, comment, react, repost, follow, connect, message or apply from a post search.

## Search URL

```
https://www.linkedin.com/search/results/content/?keywords=<url-encoded query>&datePosted=%22past-month%22&sortBy=%22date_posted%22
```

`datePosted` takes `%22past-24h%22`, `%22past-week%22` or `%22past-month%22`.

## Queries that find the posts

- **Search the past month, not just the past week.** Hiring posts get reshared for weeks. A past-week search misses a post made 8 or more days ago, even while it is still being reshared.
- **Try every spelling of the role:** `front-end`, `frontend` and `front end` are different words to LinkedIn. Hyphenated titles don't match the unhyphenated spelling.
- **Keep queries short:** `hiring "<role>" <country>` finds more than a long `OR` chain. Long `OR` queries returned 2 or 3 results.
- **Add local hashtags** for the target country, e.g. `#UAEjobs`, `#KSAjobs`, `#BerlinJobs`.
- **Add hiring phrases:** `hiring`, `"we're hiring"`, `"join our team"`, `"send your CV"`, `"careers@"`. In markets where posts are often in another language, add that language's word for "hiring" (e.g. Arabic `توظيف`) with the role in English.
- **A company name plus the role** finds a known post fast: `<company> hiring "<role>"`.
- **Expect partial coverage.** Each query returns only a few dozen ranked posts. A broad query can miss a post that a narrower one finds, so use several narrow queries rather than one broad one.

## Loading results

- Results load lazily. Scroll the **last result** into view, wait about 3 seconds, and repeat until the count stops growing. Scrolling the window alone stops after about 9 results.
- Expand "… more" on each post before reading it.
- The page DOM has no post URLs. To link a post, use the post's "…" menu and "Copy link to post", and only for the final shortlist. Otherwise give the author name and the search URL.

## What to keep

**Keep** company and recruiter posts that offer a role. **Drop:**

- "Open to work" posts from job seekers. These match the same keywords: "I'm open to new opportunities", "#OpenToWork", "looking for a role".
- Congratulations, course ads and reposts that name no role.
- Anything older than the window, or for a role or country outside the profile.

From each kept post, take: company, roles, location or remote, how to apply (email, form, link or DM), the post's age, and the poster. Dedupe on company + role, because one opening is often reposted by several recruiters.

## Rate limits

Around 15 to 20 post searches in a short time can trigger LinkedIn's "unusual search traffic" notice, which pauses search. Keep under 10 searches per run. Wait 5 to 10 seconds between searches, and run only one LinkedIn thread at a time. Check for the notice after each search with a specific pattern such as `unusual search|search paused|detected unusual`. A bare "too many" also matches ordinary post text. When the notice appears, stop and tell the user.

## Output

| Company | Role | Location | How to apply | Posted | Fit and gap |
|---|---|---|---|---|---|

Then list the searches that ran and what stopped the run early, if anything. Include the search URLs so the user can re-run them.
