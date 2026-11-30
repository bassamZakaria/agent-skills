# Project notes template

`frontend-dev` and `frontend-review` are project-agnostic. The facts that differ per repo belong in
that repo's `CLAUDE.md` (or `AGENTS.md`), where both skills read them before building or reviewing. Copy the sections
that apply and fill them in.

```markdown
## Frontend notes

### Theme & tokens
- Brand theme (mirrors Figma — validate colors here): `<path>`
- Base/default tokens (placeholders — do NOT validate against): `<path>`
- Typography: `<Typography variant="…">` slugs follow `<naming rule>`
- Deliberate token exceptions: e.g. "radii are hardcoded from Figma per element; no radius scale"

### Icons
- Icon component: `<path>`; names resolve through `<map file>`. Unmapped names render blank —
  grep the map before using a name.

### RTL & i18n
- RTL route: `<rtl route, e.g. /ar/…>`; RTL font: `<family>`, applied automatically under `dir="rtl"`
- Interpolation style: `{{var}}` (client) vs `{var}` (server)

### Commands
- Dev server: `<command> --port=<port>`
- Quality gate: `<typecheck>`, `<lint>`, `<format>`
- Fresh worktree setup: `<install>` + `<generated files>`

### Design source
- Figma file: `<name / key>`; desktop and mobile frames live `<where>`
```
