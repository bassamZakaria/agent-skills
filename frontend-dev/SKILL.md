---
name: frontend-dev
description: >
  Figma-fidelity frontend development workflow for any React/Next web app built on a
  design system (MUI, Chakra, Tailwind-based, or a house library). Use this skill whenever you are turning a
  design into UI code or adjusting existing UI: building a page/section/component, implementing
  a Figma frame, matching a design, making something responsive or fixing it on mobile, fixing
  spacing/layout/color/typography, or wiring a design-system component — especially when a
  figma.com link or a ticket/story (Jira, Linear, GitHub issue, …) is in play. Trigger it on phrases like "build this screen",
  "implement this Figma", "make the X page", "match the design", "make it responsive", "the mobile
  layout is broken", "fix the spacing/colors/font", or any request that
  produces front-end UI. It enforces the loop that keeps UI honest: read the design (both
  breakpoints) and the story → build with design-system tokens → VERIFY IN A REAL BROWSER at
  desktop + mobile + RTL against the design, not just "it typechecks".
allowed-tools:
  - Bash(git worktree *)
  - Bash(git status *)
  - Bash(git add *)
  - Bash(git commit *)
  - Bash(git log *)
  - Bash(git diff *)
  - Bash(pnpm *)
  - Bash(npm *)
  - Bash(yarn *)
  - Bash(npx *)
  - Bash(node *)
  - Bash(lsof *)
  - Bash(curl *)
  - Read(./**)
  - Edit(./**)
  - Write(./**)
  - Skill
metadata:
  version: "1.0.0"
---

# Frontend Dev — design-to-code, verified

The failure mode this skill exists to prevent: code that **typechecks and lints but doesn't
match the design** — wrong color, drift on mobile, an icon that renders blank, a section that
only looks right on the one breakpoint you happened to open. Static checks are the floor, not
the goal. The fix is a disciplined loop with a real browser in it.

Work the loop in order. Each step has a reason; understand the reason and you can adapt the step.

## 1. Understand the design — from more than one source

A design has two sources of truth and they disagree more often than you'd expect:

- **Figma** — read the actual frames, not your memory of them. Pull `get_design_context` /
  `get_screenshot` / `get_metadata` for the node. Designs almost always have **separate desktop
  and mobile frames** — find and read *both*. The reordering, stacking, and which elements appear
  differs per breakpoint, and that's exactly what gets missed.
- **The story** (whatever tracker the team uses) — read the acceptance criteria. It lists required
  sections/fields the Figma render might not emphasize, and it's what the work is graded against.
  **If the task implements a feature/story and no story was given, ask the user for it** before
  building — e.g. "Is there a ticket for this? Its acceptance criteria are what the work gets
  checked against." Don't block on it for a tiny tweak, but for anything story-shaped it's worth
  the round-trip. (The user can save that round-trip by pasting the Figma **and** story links up
  front — encourage that.) If a tracker MCP server is connected, read the story through it;
  otherwise ask the user to paste the criteria.

When Figma and the story conflict, surface it rather than silently picking one. If the only Figma
URL you have lacks a `node-id`, ask for a node-specific link.

## 2. Learn the codebase before you add to it

Read the host project's `CLAUDE.md` and `README.md` first — they carry the layering rules,
the import conventions, and the "don't hand-roll, reuse the primitive" expectations that this repo
is graded on. Then find the existing primitive/composite that already does most of what you need
and extend it. A new wrapper element or a re-implemented button is a smell; reuse beats rebuild.

## 3. Build with design-system tokens — and know which tokens are real

Color and typography come from the **theme**, never raw values:

- **Color:** the theme's color tokens (MUI `theme.palette.*`, CSS variables, the Tailwind config) and surface/tone props on
  layout primitives. Don't eyeball hexes — pull the exact token the design references.
- **Font:** the typography variants (`<Typography variant="…">` / the project's slugged scale),
  never a hand-set `fontSize`/`fontFamily`. The variant also carries the right family per locale
  (many themes swap to an Arabic/Hebrew family under `dir="rtl"`), so hardcoding a family breaks RTL.

**Not every token group is authoritative.** Some token sets are real mirrors of the design; others
are generic placeholders a brand never overrode (radii and shadows are common offenders). Check the
host project's conventions — a project may deliberately **hardcode** a property straight from Figma
because its values don't fit a scale. Read `CLAUDE.md` / the theme files and follow the project's
decision rather than forcing everything through a token that doesn't match the design.
Validate colors against the theme file that actually mirrors Figma (usually the brand theme), not
the base/default tokens it overrides.

Don't reinvent React/Next patterns this skill already orchestrates — invoke the official skills
below. See "Lean on the official React/Next skills."

## 4. Work in isolation

Do the work on a dedicated git worktree/branch, not the current one, so it can't collide with
other work and is easy to discard. Commit early — a repo can have concurrent agents, and a
local commit protects the work even if the worktree is disturbed. Fresh worktrees may need a
dependency install and a couple of generated files (e.g. `next-env.d.ts`) before they build.
Removing a worktree can dangle other worktrees' `node_modules` symlinks — reinstall if a build
suddenly can't resolve modules.

## 5. Verify in a real browser — every breakpoint, plus RTL

This is the step that makes the skill worth invoking. Typecheck + lint cannot see a color, a
broken mobile stack, or an empty icon. Run the app and look at it:

- Screenshot the page/component at **desktop (~1440)** AND **mobile (~390)** widths, and — for any
  app with an RTL locale — at least one **RTL** capture (the app's RTL route, e.g. `/ar/…`). Compare each against the matching
  Figma frame *and* the story's criteria.
- The shared MCP browser is often locked by another session. When it is, **drive your own headless
  Playwright** instead of giving up. The full playbook (finding Playwright, screenshotting at
  breakpoints, and *probing computed styles + console warnings* to settle "is it really X?"
  questions objectively) is in [references/browser-verification.md](references/browser-verification.md),
  with a ready-to-use helper at [scripts/screenshot.mjs](scripts/screenshot.mjs).
- Don't trust a single confident claim — yours or a reviewer's. When in doubt, **probe**: read the
  computed `background-color`, check whether an icon actually rendered an `<svg>`, watch the console
  for warnings. Evidence over assertion, in both directions (it catches real bugs *and* kills false
  alarms).

## 6. Quality gate — then re-read the diff

Run the project's `typecheck`, `eslint`, and `prettier` on the changed files. Passing is necessary
but not sufficient: re-read the diff against the project's component-authoring rules. Did you add a
wrapper whose only job is a margin? Re-declare CSS a primitive already provides? Leave a magic value
where a token belongs? Those pass lint and still violate the bar.

## Lean on the official React/Next skills

This skill is the conductor, not the whole orchestra. A set of Vercel-maintained skills already
encode deep React/Next expertise — invoke the relevant one (via the `Skill` tool) at the matching
step rather than reasoning it out from scratch. Treat their output as input to adapt to the host
design system, not gospel to paste verbatim.

**These are external dependencies — this repo does not bundle them.** Before relying on them, run the
bundled check; if any are missing, **show the user its output (it includes the install command) and
don't silently proceed without them**:

Run it from this skill's directory (paths below are relative to it):

```bash
bash scripts/check-skills.sh vercel-react-best-practices vercel-composition-patterns vercel-react-view-transitions web-design-guidelines vercel-optimize
```

| Skill | Invoke when (step) |
|---|---|
| `vercel-react-best-practices` | Writing or refactoring any React/Next component or data fetching — 70 perf rules across re-render, bundle, and caching. (step 3) |
| `vercel-composition-patterns` | Shaping a component's API — boolean-prop sprawl, compound components, context, render props. (steps 2–3) |
| `vercel-react-view-transitions` | Adding route / enter-exit / shared-element animation. (step 3) |
| `web-design-guidelines` | The verify/review pass — auditing UI for accessibility, interaction, and layout best practices. (steps 5–6) |
| `vercel-optimize` | Deployed Next.js perf/cost work — Function invocations, caching, Core Web Vitals. |

They install from Vercel's official set (MIT) — `npx skills add https://github.com/vercel-labs/agent-skills --skill <name>` (source: <https://github.com/vercel-labs/agent-skills>); the check above prints the exact command per missing skill. For React Native / Expo work, also reach for `vercel-react-native-skills`.

## Common cross-cutting gotchas

- **Icons can render blank silently.** Icon components that resolve a name through a map render
  *nothing* (sometimes just a console warning) when the name isn't mapped — and it still typechecks
  and lints. After adding an icon, confirm in the browser that a glyph actually appears.
- **RTL is a layout concern, not a translation one.** Use logical CSS (`insetInlineEnd`,
  `marginInline`, `gridTemplateAreas` that mirror) instead of `left`/`right`, so the layout flips
  for free. Verify with an RTL screenshot.
- **i18n interpolation.** Client-side i18n libraries often only interpolate one brace style; a key
  written in the wrong style renders literally. Check user-facing strings actually resolve.
- **The dev server you're looking at may not be your branch.** With several worktrees, several dev
  servers run on different ports. "Missing UI" is usually branch divergence, not a bug. Bind a port
  to its checkout before trusting it (`lsof -a -p <pid> -d cwd -Fn`), or start your own on a free
  port.
- **"It works on my breakpoint" is not done.** The bug is almost always on the breakpoint you
  didn't open. Open both.

## Reference files

- [references/browser-verification.md](references/browser-verification.md) — how to drive headless
  Playwright when the MCP browser is locked: locating Playwright, multi-breakpoint + RTL
  screenshots, and the computed-style/console "probe" pattern for objective checks.
- [references/project-notes-template.md](references/project-notes-template.md) — a template for the
  project-specific facts (theme file map, token exceptions, icon maps, dev commands) to keep in the
  host repo's `CLAUDE.md`, so this skill stays project-agnostic.
- [scripts/screenshot.mjs](scripts/screenshot.mjs) — drop-in headless screenshotter
  (`node screenshot.mjs <url> [--out dir] [--widths 1440,390]`); also handles RTL when you point it
  at the app's RTL route.
