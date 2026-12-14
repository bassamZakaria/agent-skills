# Applying

## The submit rule

Only for jobs the user picked (SKILL.md, step 3). Right before submitting, check the tracker for the same company + role. After a click with no visible result, look for a confirmation or an error before clicking again.

- **A form that asks only for contact details and a CV:** fill it and submit it.
- **Any other question** (salary, notice period, screening, free text): fill **every** field, **don't submit**, and leave the tab open. Log every answer next to the link so the user can check it and press Submit.
- **A posting that forbids AI-assisted applications:** don't fill it. Hand it to the user.
- **A posting that needs a references file, or a form made only of essays:** park it and tell the user.

## Answers

- Take every answer from the profile. Never guess a salary, a date or a year count.
- If a posted salary range starts above the profile's number, enter the bottom of the range and flag it.
- If a form forces a value the CV can't support (a dropdown with no matching city, or a minimum year count), pick the nearest truthful option and flag it.
- Check whether a date picker expects MM/DD or DD/MM.
- Platforms pre-fill skill years from old profile data. Correct them to the profile's numbers.
- Decline optional gender and EEO questions unless the profile says otherwise.
- Pass free-text answers and cover letters through a humanizer skill. Keep them short and specific to the job.

## Accounts and locks

- Create accounts only if the profile's account rule allows it, e.g. "Sign in with Google" when it's offered. If the profile has no rule, ask. With no Google option (common on Workday, iCIMS, SuccessFactors and Oracle), pre-fill the form and leave the password step to the user.
- Captchas (reCAPTCHA, hCaptcha), MFA codes and passkey prompts are the user's job. Stop at them and list them in the report.

## Platform notes

| Platform | Note |
|---|---|
| LinkedIn Easy Apply | Re-fills the cover letter from a previous application, sometimes one addressed to another company. Always overwrite it. Check the pre-filled years of experience. |
| Ashby | React-controlled inputs ignore plain value assignment. Set them with the native value setter and fire `input`/`change` events. Submit with a real click. If nothing seems to happen, look for a confirmation or an error before clicking again, so the application isn't sent twice. |
| Greenhouse / Lever | Usually standard. Upload the CV file; don't paste the CV text. |
| Forms in an iframe (some HR platforms) | Open the iframe's own URL directly. |
| Workday | Needs an account per company. The multi-page flow often has required questions, so most Workday forms end up filled but not submitted. |

## Shared browser

Open your own tab for each application (see the shared-browser rule in SKILL.md), and re-check the URL before typing into a form.

## After applying

Log it straight away (see [tracking.md](./tracking.md)) with one of these statuses:

- `sent`
- `filled-awaiting-submit`, with the tab and URL
- `parked`, with the reason
- `skipped`, with the reason

Connect with the company's recruiter only if the profile says to, and only after the user has picked the job.
