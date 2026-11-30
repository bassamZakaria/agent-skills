---
name: component-reuse-review
description: Catches duplicated components and hooks by comparing changed files against the WHOLE codebase (not just the diff), then prescribes one composed generic component instead of copies, and flags branch changes that silently revert fixes already merged on the base. Use it on every code review or PR review that touches UI components, forms, modals, editors, list items or hooks, and BEFORE building any new component, form, modal, page section or hook, even when nobody mentions duplication. Trigger on phrases like "review this PR", "looks the same as", "this is a copy of", "can we make this generic", "reuse", "DRY", "duplicate", "composition", "HOC", "extract a shared component", "add a new X editor/form/modal like the existing Y", and whenever a new file sits next to similarly named siblings (FooForm beside BarForm, AddXModal beside AddYModal).
---

# Component reuse review

Reviewers and builders both look at the diff. Duplication lives in the gap between the diff and the files it never touched: a new `FeaturedDesignTypeForm` reads fine on its own and only looks wrong next to the `CountriesForm` that was already there. This skill closes that gap with two scripts and a fixed way of turning what they find into one composed component.

It answers three questions:

1. Does a file in this change duplicate something that already exists?
2. If so, what single component or hook should replace the copies?
3. Does this branch undo fixes that are already on the base branch?

## When to run which part

- **Reviewing a PR or a diff**: run both scripts (steps 1 and 2), then steps 3 to 5.
- **About to build a component, form, modal, section or hook**: do the pre-build search (below) first, then build on what you find. Run step 1 again on your own files before reporting the work done.

## Step 1: find the siblings

From the repository (or worktree) that has the change checked out:

```bash
python3 ~/.claude/skills/component-reuse-review/scripts/find_clones.py --base <base-ref>
```

`--base` is the branch the PR targets (for example `origin/main`); omit it to auto-detect. The script runs `jscpd` over the whole source root of each changed package, in an exact pass and a renamed-plus-structural pass, drops import lines and declaration-only files (enums, constants, types), and prints:

- **Clusters**: groups of files that are substantially the same file. Members marked `EXISTING, outside the change` are the ones a diff-only review never sees. A cluster is included when at least one member is in the change, and it lists the unchanged members too, because the fix has to cover all of them.
- **Partial overlaps**: a shared block inside otherwise different files (a repeated toggle row, a repeated dialog footer).

It needs Node (`npx` fetches `jscpd`) and takes a few seconds. Use `--json` for the full pair list, `--root <dir>` to widen or narrow the scan, `--files a.tsx b.tsx` to check specific files instead of a diff.

The numbers are leads. A score says two files share a shape; only reading them says whether they share a purpose.

## Step 2: find reverted fixes

```bash
python3 ~/.claude/skills/component-reuse-review/scripts/find_reverts.py --base <base-ref>
```

For every file the branch modified, this replays the base branch's recent commits to that file and reports the ones whose change exists at the merge base but is missing at HEAD. A whole-file match ("byte-identical to its state before <commit>") is near-certain evidence of a bad conflict resolution or a stale copy pasted over a newer file. Exit code 1 means it found something.

Report each hit as a blocker with the undone commit's hash and subject, and the fix: `git checkout <base-ref> -- <file>` followed by re-applying only the intended change. If a revert is deliberate it belongs in its own commit with a stated reason, so still raise it.

A clean run does not prove there are no reverts: it only replays the last 20 base commits per file and misses reverts whose surrounding lines also changed. Skim the diff of any shared file outside the feature's own folder for lines that look like a step backwards (a removed guard, a deleted "must stay" comment, a re-added job).

## Step 3: read each cluster side by side

For every cluster and every partial overlap worth acting on, open all the member files, including the unchanged ones, and sort each difference between them into exactly one bucket:

| Bucket | What differs | Example | Becomes |
|---|---|---|---|
| **Data** | labels, limits, enum members, field names, which picker or mapper to use | "Projects" vs "Countries", max 9 vs max 5 | an entry in a config object |
| **Structure** | one variant renders extra or different elements | one form has two more text fields | a `children` slot or a named slot prop |
| **Behaviour** | one variant runs different logic | one resolves names with a query, one validates differently | a hook, or a function in the config |

If every difference fits a bucket, the files are one component. If a difference fits none (the two files do different jobs that happen to look alike today), they are not duplicates: say so and move on.

Do not report a cluster you have not read. Dismiss, with a one-line reason, anything that is intentional sameness: test fixtures, generated code, route tables, files whose only shared part is boilerplate under about ten lines.

## Step 4: prescribe the merge

Recommend the smallest structure that removes the copies. Read `references/composition-recipes.md` for worked before/after shapes (list-section form, picker modal, editor wrapper, shared row, hook). The rules behind them:

- **Composition, not a higher-order component.** A wrapper function that returns a component hides props, breaks generic typing and stacks badly. A generic component that takes a config plus `children` does the same job and stays readable.
- **Data differences go in a typed config object**, one entry per variant, keyed by an existing `enum` (never string literals). The generic component reads the config; variant files shrink to a config entry.
- **Structural differences go in `children` or a named slot**, never a boolean prop. `hasSubtitle`, `showSpinner`, `isProjects` are the smell: each one is a branch every future variant must think about.
- **Behavioural differences go in a hook** the variant calls, or a function field on the config. Keep the existing shared hook as the data layer; do not fold view code into it.
- **Type the seam.** If merging needs `as unknown as` or `as never` to compile, the generic component is missing a type parameter. Fix the type instead of casting.
- **Extend before adding.** When an existing component almost fits, the recommendation is to widen it (a slot, a config field), not to add a sibling. Name the existing file.
- **Leave real one-offs alone.** Two copies with no third in sight and a small shared part can stay; say it is a judgement call. Three or more copies, or two large ones, should be merged.
- **Keep variant-only behaviour.** List anything the copies do differently today (a toast, a reset on cancel, a width) and say for each whether the merged version keeps it as config or drops it. Silent behaviour changes are how refactors break things.

Follow the user's own standing conventions over these defaults where they conflict (their CLAUDE.md and memory win).

## Step 5: report

Lead with reverted fixes (they block a merge), then duplication. Use this shape:

```markdown
## Reverted fixes
| File | Undone commit | Effect | Fix |

## Duplicated components
### <name for the family>, <N> copies (<M> outside this change)
- Files: <every member, with line counts; mark the ones outside the diff>
- Same in all: <the shared skeleton, one line>
- Differences: <each one tagged Data / Structure / Behaviour>
- Recommended: <generic component or hook name, its props, where it lives>
- Each variant becomes: <what is left of each file>
- Behaviour to settle: <variant-only behaviour and what happens to it>

## Shared blocks
| Block | Where it repeats | Extract as |

## Checked and dismissed
- <cluster or pair>: <why it is not a duplicate>
```

State what was not checked (scripts that could not run, files skipped). When the review is of someone else's PR, phrase recommendations as review comments and do not edit their files unless asked.

## Pre-build search

Before writing a new component, form, modal, section or hook:

1. Name what it is in two or three words ("add-items modal", "list section form").
2. Search for siblings by suffix and by imports, in the target folder and one or two levels up:
   ```bash
   ls <feature-folder> | grep -iE "Form|Modal|Editor|Item|Field|Section"
   grep -rlE "useFieldArray|<Dialog|SectionListField" <feature-root> --include="*.tsx"
   ```
   Search for the building blocks the new file would import; files that import the same set are its siblings.
3. Read the two closest matches in full.
4. Decide, and tell the user which you chose and why: **reuse** an existing component as is; **extend** it with a slot or config field; or **create** a new one because nothing fits (name what you compared against).
5. After building, run `find_clones.py --files <your new files>` and resolve any cluster it reports before calling the work done.

## Related skills

Installed alongside this one; use them when the task goes beyond this skill's scope:

- `jscpd`: full flag reference for the detector, hotspot summaries, dead-code and health reports.
- `dry-refactoring`: the generic remove-a-clone workflow for non-component code (functions, constants, modules).
- `dry`: whole-codebase audit across UI, database schema and workflow logic.
- `reviewing-duplication`: jsinspect-based detection and grep patterns, as a fallback when jscpd is unavailable.
- `vercel-composition-patterns`: detailed compound-component and context patterns for shaping the merged component.
