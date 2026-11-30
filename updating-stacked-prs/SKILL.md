---
name: updating-stacked-prs
description: Use when the user has open PRs stacked on each other (one PR's base is another PR's head) and needs to cascade updates from the root base branch down through the chain. Triggers on phrases like "update my stacked PRs", "refresh my PR chain", "my PRs are stacked and need rebasing from main", or when managing a forest of open PRs where order matters.
---

# Updating Stacked PRs

## Overview

Cascade updates through a chain (or forest) of stacked open PRs: for each PR in topological order, merge its base branch in and push. Strategy is **merge, not rebase** — no force-pushes. On merge conflict, **stop and ask**; never attempt automatic resolution.

**Core principle:** Update roots first, then descendants. A PR is never pushed before its base PR has been updated and pushed.

## When to Use

- User has multiple open PRs where one PR's `base` is another PR's `head` (stacked PRs).
- `main` (or the ultimate base) has advanced and the whole chain needs to be refreshed.
- User wants to preview the update order before executing (dry-run).
- User says things like: "update my stack", "refresh my PR chain", "cascade base into all my PRs".

**Do NOT use when:**
- There is only one PR (just `gh pr checkout && git merge` directly).
- The user wants to rebase the chain or rewrite history (this skill merges only).
- The user wants to re-request reviews or auto-merge — those are out of scope.

## Required Tools

- `gh` CLI (authenticated).
- `git` (inside a working copy of the target repo).

## Workflow

Follow these steps in order. Do not skip or reorder.

### Step 1 — Choose the repo

Ask the user which repo to target. Show options:

1. The **current working directory** if it is a git repo.
2. Any other local repos the user mentions.

Confirm the choice before proceeding. `cd` into that repo for all subsequent commands.

### Step 2 — Verify clean working tree

```bash
git status --porcelain
```

If output is non-empty → **abort** and tell the user to stash or commit first. Do not proceed.

Also save the current branch so it can be restored at the end:

```bash
STARTING_BRANCH=$(git rev-parse --abbrev-ref HEAD)
```

### Step 3 — List open PRs

Default filter is the user's own PRs, including drafts:

```bash
gh pr list --state open --author @me \
  --json number,title,headRefName,baseRefName,isDraft,author,url
```

Show the list to the user as a numbered table. Let the user:
- Remove PRs they don't want included.
- Add PRs authored by others (re-run `gh pr list` without `--author @me` if needed).

Confirm the final selection.

### Step 4 — Build the dependency graph

For each selected PR, you have `headRefName` and `baseRefName`.

- If `baseRefName` matches another selected PR's `headRefName`, that PR is a **child** of that other PR.
- Otherwise, that PR is a **root** (its base is the repo's default branch or another non-PR branch).

Get the default branch for reference:

```bash
gh repo view --json defaultBranchRef -q .defaultBranchRef.name
```

Build the graph in your head (or on scratch). Keep it simple: list nodes with parent pointers.

### Step 5 — Topological sort

Produce an ordered list: roots first, then their children, then grandchildren, etc.

**Cycle detection:** if you cannot produce a topological order (every remaining node has an unprocessed parent), you have a cycle. Abort and print the cycle to the user.

### Step 6 — Show the plan (dry-run always first)

Print the update order like:

```
Plan:
  1. PR #101 (feature/auth-base)     ← merge from main
  2. PR #102 (feature/auth-tokens)   ← merge from feature/auth-base
  3. PR #103 (feature/auth-ui)       ← merge from feature/auth-tokens
  4. PR #110 (feature/billing)       ← merge from main   [independent chain root]
```

Ask the user: **"Proceed, dry-run only, or edit selection?"** Do not continue without explicit confirmation.

If "dry-run only" → stop here.

### Step 7 — Execute the cascade

For each PR in topological order:

```bash
gh pr checkout <number>
git fetch origin <baseRefName>
git merge origin/<baseRefName> --no-edit
```

**If the merge produces a conflict:**

1. **STOP the cascade.** Do not continue to the next PR.
2. Show the user the conflicted files: `git status`.
3. Tell the user to resolve conflicts, then run `git merge --continue`.
4. Wait for the user. Do not proceed autonomously.
5. Once the user confirms resolution, run `git push` for this PR, then resume the cascade at the next PR.

**If the merge succeeds (or was already up-to-date):**

```bash
git push
```

**If `git push` is rejected** (remote advanced):

```bash
git pull --no-rebase
git push
```

If push still fails, stop and report. Do not force-push.

### Step 8 — Restore and summarize

```bash
git checkout "$STARTING_BRANCH"
```

Print a summary:
- ✅ Updated (with new commit SHAs)
- ⏭ Skipped (already up-to-date)
- ❌ Failed / halted (with reason)

## Quick Reference

| Task | Command |
|---|---|
| List user's open PRs | `gh pr list --state open --author @me --json number,title,headRefName,baseRefName,isDraft,author,url` |
| Default branch | `gh repo view --json defaultBranchRef -q .defaultBranchRef.name` |
| Checkout a PR | `gh pr checkout <number>` |
| Update from base | `git fetch origin <base> && git merge origin/<base> --no-edit` |
| Resume after conflict | `git merge --continue && git push` |
| Push (no force) | `git push` |
| Push rejected retry | `git pull --no-rebase && git push` |

## Common Mistakes

- **Pushing a child before its parent is pushed.** Always follow topological order.
- **Using `--force` or `--force-with-lease`.** This skill is merge-only. If force-push is needed, you picked the wrong skill.
- **Auto-resolving conflicts.** Never. Stop and wait for the user.
- **Skipping the dry-run.** Always show the plan and get confirmation first.
- **Forgetting to restore `$STARTING_BRANCH`.** Users notice when their branch changes under them.
- **Treating a merged/closed base PR as still a node.** If a selected PR's base is a closed/merged PR, treat it as a root (its remote base is where it actually lives now).

## Red Flags

If any of these thoughts appear, STOP:

- "I'll just force-push this one, the user will understand."
- "The conflict looks trivial, I'll fix it myself."
- "I can skip the dry-run, this chain is short."
- "I'll push the child first to see if CI passes."

All of these mean: follow the workflow as written.
