# Tracking

## One master tracker

Keep a single table (a spreadsheet works best) that the user can sort and filter. Suggested columns:

| Column | Meaning |
|---|---|
| Decision | Apply / Maybe / Skip / Done. **Only the user sets it.** |
| Region | A fixed list from the profile's targets |
| Stage | Found / Applied / Filled-awaiting-submit / Parked / Interview / Rejected / Offer |
| Company, Role, Location, Link | |
| Applied, Status date | |
| Platform | LinkedIn, Ashby, Greenhouse, email… |
| Applications at company | Catches repeat applications |
| Notes | Fit, gap, the answers used, blockers |

## Rules for agents

- Act only on rows where the user set Decision = Apply, or jobs the user told you to apply to in this conversation.
- Add new finds as rows with Stage = Found. Never delete a row.
- Dedupe as described in [finding.md](./finding.md).
- **Parallel runs:** each agent writes its own run log (`runs/<date>_<thread>.md`, with a table of Company | Role | Location | Link | Status | Notes), updated after every action. One agent then merges the logs into the master tracker. Never let two agents edit the master file at once.

## Rebuilding history

Mail confirmations ("Thank you for applying", ATS receipts) are the most reliable record of past applications. LinkedIn's "Applied" list needs the logged-in browser and is incomplete. Rebuild the tracker from mail first, then add board and run-log data.

## Uploading a sheet

Writes through a spreadsheet connector can fail on authentication. A path that worked: build an `.xlsx`, upload it in the user's browser (Drive, New, File upload), then use File, Save as Google Sheets.
