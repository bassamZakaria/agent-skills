---
name: job-hunt
description: "Use for any part of a job search: finding openings (job boards, careers pages, LinkedIn jobs and LinkedIn hiring posts), shortlisting, applying through web forms or email, tracking applications, writing to recruiters, and improving the CV or LinkedIn profile. Triggers: \"find me jobs\", \"search LinkedIn posts for jobs\", \"apply to these\", \"fill this application\", \"email HR\", \"update my CV\", \"fix my resume\", \"track my applications\", a pasted job link or a LinkedIn post link."
---

# Job hunt

Find openings, let the user pick, apply carefully, keep one record of everything, and keep the CV honest. Each step has a reference file; read the one for the step you're on.

## Before anything: read the user's profile

The user's private facts live in a profile file **outside this repo**: target roles and countries, salary expectations, current pay, start date, screening answers, skills they must never claim, CV file paths, tracker location. Ask the user where it is the first time. If there is none, copy [`profile-template.md`](./profile-template.md) to a private folder (next to their CV), fill it with them, and remember its path.

Never copy profile facts into this skill, a public repo, a commit message or a PR.

## Workflow

1. **Find.** Search job boards, connectors and careers pages ([`references/finding.md`](./references/finding.md)) and LinkedIn hiring posts ([`references/linkedin-posts.md`](./references/linkedin-posts.md)). Posts are a separate source: board and web searches never see them.
2. **Shortlist.** Dedupe against everything already in the tracker. Check the country/residency restriction first. Add new finds with fit and gaps ([`references/tracking.md`](./references/tracking.md)).
3. **The user picks.** By default, only collect: no applying, Easy Apply, connection requests or emails until the user chooses. When the user says "apply" to a set of shortlisted jobs in this conversation, that set counts as picked: apply to those, keep deduping and keep the submit rule. A bulk phrase like "send everything" never counts as permission to send emails, DMs or connection requests. Each of those needs an explicit "send" for that message.
4. **Apply.** Follow [`references/applying.md`](./references/applying.md). Submit only forms that ask for nothing beyond contact details and a CV. Fill every other form, leave it unsubmitted in an open tab, and log the answers.
5. **Reach out** when a post says to email or DM ([`references/outreach.md`](./references/outreach.md)).
6. **Log every action** as it happens, not at the end.
7. **CV and profile changes** follow [`references/cv.md`](./references/cv.md): every claim backed by evidence, then a fact-check.

## Ground rules

- **Truth only.** Never invent a metric, skill, title, date or year count. Never claim a skill the profile says to never claim. If a form needs a fact the profile lacks, ask the user.
- **The user's browser is shared.** Use the user's logged-in Chrome, open your own tabs, and never close or navigate tabs you didn't open. Other agents may be working in the same browser.
- **The user handles locks.** Captchas, MFA, passkeys and passwords are the user's job: stop and hand over.
- **Write like a person.** Run every piece of text a human will read through a humanizer skill when one is installed: cover letters, form answers, emails and messages. Keep it short and plain.
- **Stop on platform warnings.** On a LinkedIn "unusual activity" or "search paused" notice, a rate-limit page or a sign-in wall, stop that platform and report it. Don't retry around it.
- **Report briefly:** counts per status, the "filled, awaiting your submit" list with links, and the questions only the user can answer.
