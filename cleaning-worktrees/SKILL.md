---
name: cleaning-worktrees
description: Use when cleaning up git worktrees so none are lost - ensures each worktree's branch is committed, pushed, and has an open (draft) PR before the worktree is removed, and deletes local branches whose PRs have already been merged or closed.
---

# Cleaning Worktrees

## Overview

Safely decommission a pile of git worktrees without losing work. Every non-primary worktree ends up as either (a) a branch with an open PR on GitHub, or (b) a deleted local branch whose PR was already merged/closed. The on-disk worktree is removed in both cases.

## When to Use

- User says "clean up worktrees", "close out worktrees", "PR all my worktrees then delete them", or similar.
- Many `git worktree list` entries, not sure which are still active.
- About to switch machines or do a big branch audit.

**Do not use** if the user just wants to remove one specific worktree they've already merged — a plain `git worktree remove` is enough.

## The Iron Rule

**Never remove a worktree whose branch has unique, unpushed commits without first pushing + opening a PR.** If there is nothing to PR (0 commits vs the default branch, no dirty state), the branch can be deleted outright — there is no work to lose.

## Workflow

Run from the **primary** worktree (the one you don't want to delete).

### 1. Inventory

```bash
git worktree list
```

For each non-primary worktree, gather:

```bash
# dirty state
git -C "$wt" status --porcelain

# commits vs the default branch (NOT vs upstream — upstream can be stale)
base=$(git symbolic-ref --short refs/remotes/origin/HEAD)   # e.g. origin/main; if empty: git remote set-head origin -a
[ -n "$base" ] || { echo "no default branch for origin — stop"; exit 1; }
mb=$(git merge-base "$br" "$base")
git rev-list --count "$mb..$br"

# existing PR (any state)
gh pr list --head "$br" --state all --json number,state,isDraft,url
```

### 2. Classify

| Bucket | Criteria | Action |
|---|---|---|
| **Keep branch, add draft PR** | 1+ commits vs the default branch, no PR | commit dirty → push → `gh pr create --draft` |
| **Keep branch, PR already open** | has OPEN PR | just remove worktree |
| **Delete branch** | No dirty state **and** nothing unpushed, **and** either PR MERGED/CLOSED or 0 commits vs the default branch | remove worktree, then `git branch -d` |

### 3. Confirm with the user before pushing

Pushing and opening PRs is shared state. Always present the plan (see the table above filled in with real branches) and get explicit approval before `git push` or `gh pr create`. Local work is free; pushes are not.

### 4. Commit dirty worktrees

`cd` into the dirty worktree, run `git add` on specific files (not `-A`), write a real commit message, and let hooks run. Never `--no-verify`.

### 5. Push and draft-PR in parallel

Run the `git push -u` commands concurrently, then the `gh pr create --draft` commands concurrently. Preserve the repo's PR template — fill in its description sections, leave the rest intact.

### 6. Remove worktrees, then delete branches

Branches can't be deleted while checked out in a worktree, so order matters:

```bash
git worktree remove "$wt"         # try clean first
git worktree remove --force "$wt" # only if clean fails
```

Then for merged/closed/empty buckets:

```bash
git branch -d "$br"
```

`-d` refuses unmerged branches — that's the safety net. If it refuses, re-check the branch is clean and fully pushed, and ask the user before running `git branch -D`.

### 7. Sanity check

```bash
git worktree list   # should show only the primary
git branch          # merged/closed branches gone; open-PR branches remain
```

## Quick Reference

```bash
# one-liner to audit all worktrees in parallel-readable form
base=$(git symbolic-ref --short refs/remotes/origin/HEAD)
[ -n "$base" ] || { echo "no default branch for origin — stop"; exit 1; }
for wt in $(git worktree list --porcelain | awk '/^worktree /{print $2}'); do
  br=$(git -C "$wt" branch --show-current)
  dirty=$(git -C "$wt" status --porcelain | wc -l)
  mb=$(git merge-base "$br" "$base" 2>/dev/null)
  ahead=$(git rev-list --count "$mb..$br" 2>/dev/null)
  pr=$(gh pr list --head "$br" --state all --json number,state --jq '.[0] | "\(.number):\(.state)"' 2>/dev/null)
  printf '%-70s %s  dirty=%s  ahead=%s  pr=%s\n' "$wt" "$br" "$dirty" "$ahead" "${pr:-NONE}"
done
```

## Common Mistakes

- **Relying on `@{u}` ahead counts.** Upstream is often wrong (set to `origin/main` on a branch that never pushed). Always compare against the default branch via merge-base.
- **`git add -A` for dirty commits.** Picks up cruft. Stage explicit files.
- **Removing a worktree whose branch has 0 upstream tracking and unique commits.** You'll lose the commits when the local branch is deleted later. Push first.
- **Skipping the user confirmation step.** Pushing to origin / creating PRs is visible to the team — never assume blanket approval from an earlier "yes".
- **Force-removing worktrees by default.** Use plain `git worktree remove` first; `--force` only after the clean attempt fails, and only after you've verified no uncommitted work remains.
- **Deleting parent/container directories.** `.worktrees/`, `worktrees/`, etc. may be shared with other repos. Remove only the specific worktree directories git manages.
