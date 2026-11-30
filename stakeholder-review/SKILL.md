---
name: stakeholder-review
description: Convene a panel of stakeholder agents (company roles from CEO to QA, plus client personas) to independently review a feature, screen, PR, spec or release, then synthesise their findings into meeting minutes. Use when the user asks for a stakeholder review, a stakeholder meeting, "what would the team/clients think", "run it past the stakeholders", or wants multi-role feedback on work.
---

# Stakeholder review

Global stakeholder agents live in the agents directory (`~/.claude/agents/` for Claude Code; this repo's `install.sh` puts them there). A project may define its
own agents with the same names in `<repo>/.claude/agents/`; those take
precedence and should be preferred.

## Roster

| Group | Agents |
|---|---|
| Leadership | `ceo-founder`, `cto`, `cfo`, `legal-compliance` |
| Product & design | `product-manager`, `ux-researcher`, `designer`, `ux-writer`, `localization-specialist`, `a11y-specialist` |
| Engineering | `tech-lead`, `team-lead`, `backend-engineer`, `frontend-engineer`, `mobile-engineer`, `qa-engineer`, `sre-devops`, `on-call`, `security-engineer`, `performance-engineer`, `data-analyst`, `delivery-manager`, `tech-writer` |
| Go-to-market | `marketing`, `sales`, `customer-success`, `support-agent`, `implementation-consultant` |
| Clients | `client-end-user`, `client-new-user`, `client-power-user`, `client-decision-maker`, `client-it-admin` |

Also list `<repo>/.claude/agents/` and include any project-specific
stakeholders (domain experts, industry client personas) that fit the subject.

Domain persona packs live in the `personas/` folder of the agent-skills repo
(https://github.com/bassamZakaria/agent-skills; if this skill is a symlink,
`readlink` it to find the local clone) and install per project with
`./install.sh --pack <name> <repo>`. `personas/erp` has 37
accounting, tax, operations, construction and SMB-client personas for ERP and
finance products, in any market, with Egypt-specific notes. If the subject is in
a pack's domain and the pack isn't installed, suggest installing it.

## Process

1. **Context.** Check for `<repo>/.claude/stakeholders/context.md`. If missing,
   offer to create it from `templates/context.md`, filled from the repo's
   CLAUDE.md, README and docs. Reviews without it are weaker; say so.
2. **Subject.** Pin down exactly what is under review: a PR/diff, named screens,
   a spec, a branch, a release. Every agent gets the same subject statement.
3. **Panel.** Pick the panel (see Panel presets). State the panel and why before
   launching.
4. **Run independently, in parallel.** One `Agent` call per stakeholder, all in a
   single message, with `subagent_type` set to the stakeholder name and `model`
   set to that agent's frontmatter model. Agents must not see each other's output
   — independence is the point.
5. **Synthesise.** Read all reports and write minutes:
   - Verdict (one paragraph: ship / ship with fixes / do not ship, and the demo
     path that survives).
   - Consensus findings (raised by 2+ roles) — ranked, with file:line or screen.
   - Conflicts between roles, stated as a decision with options for a human.
   - Role-specific must-fixes.
   - Positives the panel agreed on.
   - Open decisions that need an owner.
6. **Record.** Save minutes to
   `<repo>/.claude/stakeholders/meeting-<YYYY-MM-DD>.md` and append new decided
   items to the "Decisions already made" section of `context.md`. Offer to
   publish the minutes as an artifact.

## Panel presets

Use the preset that fits the subject, then add project-specific stakeholders that apply:

| Subject | Panel |
|---|---|
| UI change / screen | `product-manager`, `designer`, `ux-writer`, `a11y-specialist`, `frontend-engineer`, `qa-engineer`, `client-end-user`, `client-new-user` |
| Backend / API change | `tech-lead`, `backend-engineer`, `security-engineer`, `performance-engineer`, `on-call`, `qa-engineer` |
| Spec / new feature idea | `ceo-founder`, `product-manager`, `ux-researcher`, `tech-lead`, `sales`, `customer-success`, `client-decision-maker`, `client-power-user` |
| Release | `delivery-manager`, `qa-engineer`, `sre-devops`, `on-call`, `tech-writer`, `support-agent`, `customer-success`, `marketing` |
| Reporting / dashboards | `team-lead`, `data-analyst`, `client-decision-maker`, `client-power-user`, `designer` |
| Pricing / billing | `cfo`, `ceo-founder`, `legal-compliance`, `sales`, `client-decision-maker` |
| Data / privacy | `legal-compliance`, `security-engineer`, `data-analyst`, `client-it-admin` |

If no preset fits and the user named no roles, ask which panel to convene.
