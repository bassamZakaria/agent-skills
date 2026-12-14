# Agent Skills

Skills I wrote for Claude Code (and other agents that read `SKILL.md`). Each skill is a folder with a
`SKILL.md` the agent follows, plus any scripts or references it needs. None of them is tied to a
specific project, tracker or company: project facts belong in the host repo's `CLAUDE.md`.

They follow the [Agent Skills specification](https://agentskills.io/specification).

## Skills

| Skill | What it does |
|---|---|
| [`component-reuse-review`](./component-reuse-review/) | Compares changed files against the whole codebase (not just the diff) to find duplicated components and hooks, prescribes one composed component instead of copies, and flags branch changes that silently revert fixes already on the base. Ships a `jscpd`-based clone finder and a git-based revert finder. |
| [`frontend-dev`](./frontend-dev/) | Design-to-code loop for React/Next apps: read the Figma frames for both breakpoints and the story, build with design-system tokens, then verify in a real browser at desktop, mobile and RTL. Drives its own headless Playwright when the shared browser is busy. |
| [`frontend-review`](./frontend-review/) | Reviews UI PRs for code quality and design fidelity. Runs a code review, then a live browser pass (desktop, mobile, RTL) with computed-style probes to catch wrong tokens, mobile drift, blank icons and RTL breakage. The review side of `frontend-dev`, which it requires (`install.sh` adds it). |
| [`stakeholder-review`](./stakeholder-review/) | Convenes a panel drawn from 33 stakeholder agents (CEO to QA, plus client personas), picked per subject, to review a feature, PR, spec or release independently, then writes up their findings as meeting minutes. The agents ship in [`agents/`](./agents/). |
| [`pr`](./pr/) | Writes PR descriptions that are fast to review: a summary with a visual of the change, the evidence it works, and the merge dangers. |
| [`updating-stacked-prs`](./updating-stacked-prs/) | Cascades updates from the root base branch down a chain of stacked PRs, in order. |
| [`site-feature-audit`](./site-feature-audit/) | Crawls a live web app as a state machine (every route, control, modal, form and API call) and turns the findings into a feature spec, an API inventory and a rebuild backlog. Read-only by default; stops when the target refuses automation. |
| [`job-hunt`](./job-hunt/) | A whole job search: find openings (job boards, careers pages, LinkedIn jobs and LinkedIn hiring posts), shortlist in one tracker, apply with a fill-but-don't-submit rule, write to recruiters, and keep the CV honest and in sync. Your private facts (salary, targets, answers) live in a profile file outside the repo. |
| [`cleaning-worktrees`](./cleaning-worktrees/) | Removes git worktrees safely: before any is deleted, its branch must be committed, pushed and have a (draft) PR. Then it deletes local branches whose PRs are merged or closed. |

## Stakeholder agents and persona packs

[`agents/`](./agents/) holds 33 general stakeholder agents: leadership, product and design, engineering (including `on-call`, `team-lead` and `tech-writer`), go-to-market and client personas. `install.sh` puts them in `~/.claude/agents`.

[`personas/`](./personas/) holds domain packs that install per project:

| Pack | Personas |
|---|---|
| [`erp`](./personas/erp/) | 37 personas for ERP, accounting and construction products. **Finance:** accountant, chartered accountant, cost, fixed-assets and revenue-recognition specialists, tax expert, internal auditor, treasury, credit control, HR/payroll, reports analyst. **Operations:** procurement, warehouse, production, sales manager, owner, security officer, print forms, Arabic linguist. **Construction:** quantity surveyor, estimator, site engineer, project cost controller, subcontracts, plant, technical office, consultant engineer, contract administrator, project manager. **Clients:** retail, wholesale, restaurant, pharmacy, manufacturer, contractor, real-estate developer, accounting office. Each one works in any market and ends with Egypt-specific and other-market notes. |

```bash
./install.sh --pack erp ~/code/my-erp   # copies into ~/code/my-erp/.claude/agents, keeps existing files
```

Every agent reads the project's `.claude/stakeholders/context.md` first. That file is where the product, its market and its scope are written down. `stakeholder-review` offers to create it from a template.

## Install

```bash
git clone https://github.com/bassamZakaria/agent-skills.git
cd agent-skills
./install.sh                    # symlink every skill into ~/.claude/skills (+ agents into ~/.claude/agents)
./install.sh frontend-dev pr    # only these skills
./install.sh --copy             # copy instead of symlink
./install.sh --target ~/.codex  # another agent's config dir
```

Re-running refreshes the links. A real (non-link) folder with the same name is left alone, so to update a `--copy` install, delete the old copy first.

With symlinks, a `git pull` updates the installed skills.

### Dependencies

- `frontend-dev` requires Vercel's React/Next skills: it checks for them first and stops if any are
  missing. Install them with `npx skills add https://github.com/vercel-labs/agent-skills --skill <name>`.
- `frontend-dev` and `frontend-review` use a Figma MCP server when one is connected. They also read
  the story from a tracker MCP server (Jira, Linear, GitHub), or ask you to paste it.
- `cleaning-worktrees`, `updating-stacked-prs` and `frontend-review` use an authenticated `gh` CLI.
- `job-hunt` needs a browser signed in to LinkedIn and the job sites (browser-use MCP, Claude in Chrome or `--chrome`), and a private profile file it asks for on first use.
- `site-feature-audit` runs a Node + Playwright crawler (`scripts/package.json`).
- `component-reuse-review` runs `jscpd` via `npx` and needs Python 3.

## Project-specific notes

Keep per-repo facts (theme file map, token exceptions, icon maps, dev commands) in that repo's
`CLAUDE.md`. [`frontend-dev/references/project-notes-template.md`](./frontend-dev/references/project-notes-template.md)
is a starting point.

## License

MIT. `pr` adapts part of Dex Horthy's `show-me` skill; see [`pr/CREDITS.md`](./pr/CREDITS.md).
