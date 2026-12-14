# Finding openings

## Sources, and what each one is good for

| Source | Good for | Watch out |
|---|---|---|
| Company careers pages (Greenhouse, Ashby, Lever, Workable boards) | The live, complete list for a known company. Best when a post or article names companies. | Read the posting date and location rules on each job. |
| ATS-index connectors (JobSweep, Workable, Himalayas, FoundRole and similar) | Broad keyword searches across many company boards. | "Remote" results are often limited to residents of one country. Thin coverage for some countries. |
| LinkedIn Jobs (logged-in browser) | Local roles, Easy Apply. Filters: date posted (past week), experience level (Mid-Senior), Easy Apply. | "Remote worldwide" tends to fall back to local results. The Jobs tab misses roles that exist only as posts. |
| LinkedIn hiring posts | "We're hiring, send your CV" posts that never reach a board. See [linkedin-posts.md](./linkedin-posts.md). | Rate limits. Search needs the logged-in browser. |
| Regional boards (e.g. Wuzzuf, Bayt, Naukri Gulf) | Local markets. | Usually need the user's login. |
| Niche boards (EU Remote Jobs, Landing.jobs, Welcome to the Jungle) | Occasional finds. | Small catalogues, sign-up walls. |
| Web search | Company names, careers-page URLs, salary data. | Almost never indexes recent LinkedIn posts. Don't use it to conclude "no posts exist". |

A connector that keeps asking to sign in again, or a board behind a sign-up wall, gets reported and skipped. Don't loop on it.

## When the user sends a link

- **A post that lists companies:** go to each company's own careers board and pull its current openings. Don't search LinkedIn for each one.
- **A single job:** read it fully, then check fit.
- **A post with several roles:** treat each role as its own row.

## Filter before you shortlist

1. **Country and residency first.** Most "remote" roles in Germany, the Netherlands, the UK and the US are limited to residents. If the user's country is excluded, skip it. This is the most common reason to drop a job.
2. **Stack and language** from the profile's skip lists.
3. **Seniority and role** match the targets.
4. **Freshness:** prefer the past 2 to 4 weeks. Note the posting date; old postings are often filled.
5. **Visa and relocation:** record only what the posting says. Don't infer sponsorship.

## Dedupe

Before adding or applying, check the tracker and every run log for the same company + role, whatever its status: sent, parked, skipped or drafted. Flag a second role at a company the user already applied to. Read only the Company and Role columns for this; it saves tokens.

## Fit and gaps

For each find, write one line on the match (stack, level, location) and one on the gap (missing skill, on-site only, residency, language). Put the strongest matches first.
