#!/usr/bin/env python3
"""Find changes on this branch that undo commits already merged on the base.

A branch that resolves a conflict badly, or is rebuilt from a stale copy of a
file, silently restores old content. The diff then looks like an ordinary edit.
For every file the branch modified, this replays the base branch's recent
commits to that file and reports the ones whose change is present at the merge
base but missing at HEAD.

Usage:
  find_reverts.py                     # HEAD vs the default base
  find_reverts.py --base origin/main
  find_reverts.py --depth 30          # base commits to replay per file (default 20)
"""

import argparse
import os
import subprocess
import sys
import tempfile


def git(args, cwd, check=True, binary=False):
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=not binary)
    if check and result.returncode != 0:
        stderr = result.stderr if not binary else result.stderr.decode(errors="replace")
        raise RuntimeError(f"git {' '.join(args)}\n{stderr.strip()}")
    return result.stdout


def default_base(root):
    for candidate in ("origin/HEAD", "origin/main", "origin/master", "main", "master"):
        if subprocess.run(["git", "rev-parse", "--verify", "--quiet", candidate], cwd=root, capture_output=True).returncode == 0:
            return candidate
    raise RuntimeError("Could not detect a base ref; pass --base <ref>.")


def blob(root, rev, path):
    result = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}:{path}"], cwd=root, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def patch_applies(root, patch, rev, path):
    """True when `patch` (a forward diff for `path`) applies cleanly to the file as it is at `rev`."""
    content = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=root, capture_output=True)
    if content.returncode != 0:
        return False
    with tempfile.TemporaryDirectory(prefix="revert-check-") as work:
        target = os.path.join(work, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as handle:
            handle.write(content.stdout)
        check = subprocess.run(["git", "apply", "--check", "--unsafe-paths", "-"], cwd=work, input=patch, capture_output=True)
        return check.returncode == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="base ref (default: auto-detect)")
    parser.add_argument("--depth", type=int, default=20, help="base commits to replay per file")
    args = parser.parse_args()

    root = git(["rev-parse", "--show-toplevel"], cwd=os.getcwd()).strip()
    base = args.base or default_base(root)
    merge_base = git(["merge-base", "HEAD", base], cwd=root).strip()
    modified = [line for line in git(["diff", "--name-only", "--diff-filter=M", f"{merge_base}", "HEAD"], cwd=root).splitlines() if line]

    findings = []
    for path in modified:
        head_blob = blob(root, "HEAD", path)
        commits = git(["log", "--no-merges", f"-n{args.depth}", "--format=%H", merge_base, "--", path], cwd=root).split()
        undone = []
        whole_file = None
        for commit in commits:
            parent_blob = blob(root, f"{commit}^", path)
            if parent_blob and parent_blob == head_blob and whole_file is None:
                whole_file = commit
            patch = git(["diff", f"{commit}^", commit, "--", path], cwd=root, check=False, binary=True)
            if not patch.strip():
                continue
            if patch_applies(root, patch, "HEAD", path) and not patch_applies(root, patch, merge_base, path):
                undone.append(commit)
        if undone or whole_file:
            findings.append((path, undone, whole_file))

    if not findings:
        print(f"No reverted base commits found in {len(modified)} modified files (base {base}, merge base {merge_base[:8]}).")
        return 0

    print(f"Base {base}, merge base {merge_base[:8]}. {len(findings)} of {len(modified)} modified files undo commits already on the base:\n")
    for path, undone, whole_file in findings:
        print(f"## {path}")
        if whole_file:
            subject = git(["log", "-1", "--format=%h %s", whole_file], cwd=root).strip()
            print(f"- WHOLE FILE is byte-identical to its state before: {subject}")
        for commit in undone:
            subject = git(["log", "-1", "--format=%h %s (%an, %cs)", commit], cwd=root).strip()
            print(f"- change missing at HEAD: {subject}")
        introduced = git(["log", "--format=%h %s", "-n3", f"{merge_base}..HEAD", "--", path], cwd=root).strip()
        if introduced:
            print("  branch commits touching this file:")
            for line in introduced.splitlines():
                print(f"    {line}")
        print()
    print("Each hit means the base commit's change is present at the merge base and absent at HEAD.")
    print("Confirm intent with the author: a deliberate revert belongs in its own commit with a reason.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        print(f"find_reverts: {error}", file=sys.stderr)
        sys.exit(2)
