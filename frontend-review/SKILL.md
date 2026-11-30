---
name: frontend-review
description: >
  Review frontend / UI pull requests for BOTH code quality AND design fidelity. Use this whenever
  the change under review is visual — "review this frontend PR", "does this match the design?",
  "check the UI on mobile", "review #123 against the Figma / story", "is the responsive layout
  right?", "did the design get implemented correctly?". It runs whichever code-review skill is
  installed (or its own code pass) for quality, security, and story-requirements, THEN adds a live
  design-fidelity pass a static review cannot do: it reads the Figma frames + the story, runs the app in a REAL
  browser at desktop + mobile + RTL, and reports the visual gaps a static diff can't see — wrong
  theme tokens, mobile drift, blank icons, RTL breakage. It is the review counterpart to the
  `frontend-dev` build skill. Prefer it over a plain code review whenever a PR touches UI.
allowed-tools:
  - Skill
  - Bash(git worktree *)
  - Bash(git fetch *)
  - Bash(git checkout *)
  - Bash(gh pr view *)
  - Bash(gh pr diff *)
  - Bash(gh pr checkout *)
  - Bash(pnpm *)
  - Bash(npm *)
  - Bash(yarn *)
  - Bash(npx *)
  - Bash(node *)
  - Bash(lsof *)
  - Bash(curl *)
  - Read(./**)
metadata:
  version: "1.0.0"
---

# Frontend Review — code quality + design fidelity

Plain code review catches bugs, security, and requirements — but it **cannot see the rendered UI**.
It can't tell you the section is the wrong color, the mobile layout collapsed, an icon renders
blank, or the layout doesn't mirror in RTL. Those are exactly the defects that ship in "looks good,
typechecks" frontend PRs. This skill composes a code review with a live browser pass so the
review covers both.

## Preflight: required skills

`frontend-dev` is required — run the bundled check and, if it's missing, **show the user its output
(it includes the install command) and stop** rather than half-running:

Run it from the project root:

```bash
bash <this skill's directory>/scripts/check-skills.sh frontend-dev
```

`frontend-dev` installs from this repo (`./install.sh frontend-dev`) and runs its own check for the
Vercel React/Next skills it uses.

## Inputs to gather first

- **The PR or branch** under review (number, URL, or branch name).
- **The Figma node(s)** for the changed screens — desktop *and* mobile frames.
- **The story** with the acceptance criteria, from whatever tracker the team uses (Jira, Linear,
  GitHub issue, …). **If the PR is story-shaped and no story was provided, ask for it** ("Is there
  a ticket for this PR? Its acceptance criteria are what I'll check the UI against."). Read it
  through a connected tracker MCP server if there is one; otherwise ask for the criteria. The
  reviewer can paste the Figma + story links up front to skip the round-trip.

## 1. Code review for quality, security, and requirements

If a PR/code-review skill is installed (e.g. `code-review`, `security-review`), invoke
it on the PR/branch and pass the story/Figma links. Otherwise do the pass yourself: read the full
diff plus the files it touches, check correctness, security, and each acceptance criterion, and
check the code against the host repo's `CLAUDE.md` rules. Capture the findings — you'll merge them
with the live pass. Don't re-derive what a delegated skill already covers; your job is to add the
dimension it can't reach.

## 2. Live design-fidelity pass — the part a static review can't do

Get the PR's UI running and look at it, the same way the `frontend-dev` skill verifies a build:

- **Get it running.** Reuse the review's checkout (or `gh pr checkout` into a worktree), install deps,
  and start the dev server on a free port. Bind the port to the checkout (`lsof -a -p <pid> -d cwd
  -Fn`) so you're sure you're looking at *this* branch.
- **Screenshot every changed screen** at **desktop (~1440)**, **mobile (~390)**, and — for any
  app with an RTL locale — its **RTL** route (e.g. `/ar/…`). Use the bundled
  `frontend-dev`'s [scripts/screenshot.mjs](../frontend-dev/scripts/screenshot.mjs); the shared MCP browser is often locked, so it
  drives its own headless Playwright. Read each PNG back and compare to the matching Figma frame
  *and* the story's criteria. Check **both** breakpoints — the defect is almost always on the one
  nobody opened.
- **Probe to settle doubt, don't argue from a thumbnail.** Read the computed `background-color`
  (token correctness), check whether an icon actually rendered an `<svg>`, and watch the console for
  warnings (silent failures like an unmapped icon name). A computed `rgb(34,34,34)` or an empty
  `<svg>` check turns "I think it's off" into a fact. This catches real regressions *and* kills
  false alarms.

For the deeper verification playbook (server discovery, element crops, the full probe pattern),
invoke the companion **`frontend-dev`** skill — this skill mirrors its `references/browser-
verification.md`.

## 3. Synthesize one review

Merge the two streams into a single, deduped, severity-ranked review:

- Combine the code/security/requirements findings with your live design-fidelity findings.
- For each fidelity gap, cite **the breakpoint**, **the Figma frame or acceptance criterion it
  violates**, and **the probe evidence** (computed value / console warning / screenshot). That's
  what makes a visual finding actionable instead of "looks a bit off."
- **Adversarially verify high-impact visual claims before reporting.** Re-probe a confident finding
  so you don't report a capture artifact as a bug — e.g. a `position: fixed` header painting over an
  element crop reads as "broken layout" but isn't. Evidence over assertion, in both directions.

## 4. Report

Post code findings the way the review skill (or the team) posts them; attach the design-fidelity findings —
with their screenshots and probe evidence — in the same review or alongside it. Lead with blockers
(a section that doesn't match the design on mobile is a blocker, not a nit). If everything matches,
say so plainly and show the desktop + mobile + RTL captures as evidence.

## Frontend-specific gotchas to check for

- **Theme tokens.** Colors/fonts should come from the theme, not raw values; confirm the rendered
  color is the intended token (probe it). Some token groups are placeholders a project deliberately
  hardcodes from Figma (e.g. per-element radii) — read the host `CLAUDE.md` before flagging.
- **Blank icons.** Icon components that map names render *nothing* for an unmapped name (console
  warning only). Confirm glyphs actually appear.
- **RTL.** Layout should mirror via logical CSS (`insetInlineEnd`, `gridTemplateAreas`), not
  `left`/`right`. Verify with the RTL screenshot.
- **i18n.** User-facing strings should resolve, not render a literal `{var}` key.

## Companions

- Any installed code-review skill — delegated for code quality, security, requirements, and PR
  posting.
- **`frontend-dev`** — the build-side counterpart; its `references/browser-verification.md` is the
  full live-verification playbook this skill applies to a PR.
- `frontend-dev`'s [scripts/screenshot.mjs](../frontend-dev/scripts/screenshot.mjs) — multi-breakpoint + RTL screenshotter
  (`node screenshot.mjs <url> [--widths 1440,390]`).
