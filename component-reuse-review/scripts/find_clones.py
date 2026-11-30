#!/usr/bin/env python3
"""Find existing files that the changed (or named) files duplicate.

Runs jscpd over the whole source root, not just the diff, groups strongly
matching files into clusters (one component written several times), and keeps
the clusters that contain a changed file, including their unchanged members.

Usage:
  find_clones.py                       # changed files on HEAD vs the default base
  find_clones.py --base origin/main    # explicit base ref
  find_clones.py --files a.tsx b.tsx   # build mode: compare these files to the codebase
  find_clones.py --json                # machine-readable output
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict

SOURCE_EXTENSIONS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte")
FORMATS = "typescript,tsx,javascript,jsx,vue,svelte"
IGNORE_GLOBS = ",".join(
    [
        "**/node_modules/**",
        "**/dist/**",
        "**/build/**",
        "**/.next/**",
        "**/coverage/**",
        "**/__tests__/**",
        "**/__mocks__/**",
        "**/*.test.*",
        "**/*.spec.*",
        "**/*.stories.*",
        "**/*.d.ts",
        "**/*.generated.*",
    ]
)
SKIP_FILE = re.compile(r"(\.test\.|\.spec\.|\.stories\.|\.d\.ts$|/__tests__/|/__mocks__/|\.generated\.)")
PACKAGE_MARKERS = ("package.json", "project.json")
JSCPD_PACKAGE = "jscpd@^5.4.0"

MIN_SHARED_LINES = 10
STRONG_COVERAGE = 0.40
STRONG_AST = 0.85
STRONG_AST_MIN_LINES = 15
MAX_PAIRS_SHOWN = 8
MAX_PARTIAL_SHOWN = 12


def run(cmd, cwd=None, check=True):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{result.stderr.strip()}")
    return result.stdout


def repo_root():
    return run(["git", "rev-parse", "--show-toplevel"]).strip()


def default_base(root):
    for candidate in ("origin/HEAD", "origin/main", "origin/master", "main", "master"):
        if subprocess.run(["git", "rev-parse", "--verify", "--quiet", candidate], cwd=root, capture_output=True).returncode == 0:
            return candidate
    raise RuntimeError("Could not detect a base ref; pass --base <ref>.")


def changed_files(root, base):
    out = run(["git", "diff", "--name-only", "--diff-filter=AMR", f"{base}...HEAD"], cwd=root)
    return [line for line in out.splitlines() if line.strip()]


def is_source(path):
    return path.endswith(SOURCE_EXTENSIONS) and not SKIP_FILE.search(path)


def scan_root_for(root, rel_path):
    directory = os.path.dirname(os.path.join(root, rel_path))
    while directory.startswith(root) and directory != root:
        if any(os.path.exists(os.path.join(directory, marker)) for marker in PACKAGE_MARKERS):
            src = os.path.join(directory, "src")
            return src if os.path.isdir(src) else directory
        directory = os.path.dirname(directory)
    src = os.path.join(root, "src")
    return src if os.path.isdir(src) else os.path.dirname(os.path.join(root, rel_path))


def jscpd_command():
    if shutil.which("jscpd"):
        return ["jscpd"]
    if shutil.which("npx"):
        return ["npx", "-y", JSCPD_PACKAGE]
    raise RuntimeError("Neither jscpd nor npx is on PATH. Install Node.js or `npm i -g jscpd`.")


def run_jscpd(scan_roots, extra_flags):
    out_dir = tempfile.mkdtemp(prefix="jscpd-")
    try:
        cmd = jscpd_command() + [
            "--reporters",
            "json",
            "--silent",
            "--no-tips",
            "--absolute",
            "--output",
            out_dir,
            "--format",
            FORMATS,
            "--ignore",
            IGNORE_GLOBS,
            *extra_flags,
            *scan_roots,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        report = os.path.join(out_dir, "jscpd-report.json")
        if result.returncode != 0 or not os.path.exists(report):
            raise RuntimeError(f"jscpd failed (exit {result.returncode}): {result.stderr.strip()[-500:]}")
        with open(report) as handle:
            return json.load(handle).get("duplicates", [])
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


LOGIC_MARKER = re.compile(r"=>|\bfunction\b|\bclass\b|\breturn\b")


def import_lines(abs_path):
    """Import/re-export line numbers, total line count, and whether the file is declarations only.

    Enum, constant and type files look alike by design once names and values are
    ignored, so a file with no functions or classes is never clustered.
    """
    try:
        with open(abs_path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    except OSError:
        return set(), 0, True
    lines = text.splitlines()
    declarative = not LOGIC_MARKER.search(text)
    inside = False
    found = set()
    for number, text in enumerate(lines, start=1):
        stripped = text.strip()
        if not inside and re.match(r"^(import\b|export\s+(\*|\{)[^=]*\bfrom\b|export\s+\{)", stripped):
            inside = True
        if inside:
            found.add(number)
            if re.search(r"""(['"]\s*;?\s*$)|(;\s*$)""", stripped):
                inside = False
    return found, len(lines), declarative


class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, item):
        self.parent.setdefault(item, item)
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, a, b):
        self.parent[self.find(a)] = self.find(b)


def collect(root, targets, scan_roots):
    target_abs = {os.path.realpath(os.path.join(root, path)) for path in targets}
    passes = [
        ("exact", []),
        ("renamed+similar", ["--ignore-identifiers", "--ignore-literals", "--min-tokens", "60", "--similarity", "0.8"]),
    ]
    pairs = {}
    for _label, flags in passes:
        for dup in run_jscpd(scan_roots, flags):
            first, second = dup["firstFile"], dup["secondFile"]
            a, b = os.path.realpath(first["name"]), os.path.realpath(second["name"])
            if a == b:
                continue
            if a > b:
                a, b, first, second = b, a, second, first
            entry = pairs.setdefault(
                (a, b),
                {"lines_a": set(), "lines_b": set(), "kinds": set(), "ast": 0.0, "ast_lines": 0},
            )
            entry["lines_a"].update(range(first["start"], first["end"] + 1))
            entry["lines_b"].update(range(second["start"], second["end"] + 1))
            entry["kinds"].add(dup.get("kind", "exact"))
            if dup.get("method") == "ast":
                similarity = float(dup.get("similarity") or 0)
                span = min(first["end"] - first["start"], second["end"] - second["start"]) + 1
                if (similarity, span) > (entry["ast"], entry["ast_lines"]):
                    entry["ast"], entry["ast_lines"] = similarity, span
    return pairs, target_abs


def analyse(root, pairs, target_abs):
    cache = {}

    def info(path):
        if path not in cache:
            cache[path] = import_lines(path)
        return cache[path]

    rows = []
    for (a, b), entry in pairs.items():
        imports_a, total_a, declarative_a = info(a)
        imports_b, total_b, declarative_b = info(b)
        if declarative_a or declarative_b:
            continue
        body_a = max(total_a - len(imports_a), 1)
        body_b = max(total_b - len(imports_b), 1)
        shared_a = len(entry["lines_a"] - imports_a)
        shared_b = len(entry["lines_b"] - imports_b)
        if min(shared_a, shared_b) < MIN_SHARED_LINES:
            continue
        coverage_a, coverage_b = shared_a / body_a, shared_b / body_b
        strong = max(coverage_a, coverage_b) >= STRONG_COVERAGE or (
            entry["ast"] >= STRONG_AST and entry["ast_lines"] >= STRONG_AST_MIN_LINES
        )
        rows.append(
            {
                "a": os.path.relpath(a, root),
                "b": os.path.relpath(b, root),
                "a_changed": a in target_abs,
                "b_changed": b in target_abs,
                "shared_a": shared_a,
                "shared_b": shared_b,
                "coverage_a": round(coverage_a, 2),
                "coverage_b": round(coverage_b, 2),
                "kinds": sorted(entry["kinds"]),
                "ast": round(entry["ast"], 2),
                "ast_lines": entry["ast_lines"],
                "strong": strong,
            }
        )
    rows.sort(key=lambda row: (-max(row["coverage_a"], row["coverage_b"]), -row["shared_a"]))

    groups = UnionFind()
    for row in rows:
        if row["strong"]:
            groups.union(row["a"], row["b"])
    clusters = defaultdict(lambda: {"files": set(), "pairs": []})
    for row in rows:
        if row["strong"]:
            key = groups.find(row["a"])
            clusters[key]["files"].update([row["a"], row["b"]])
            clusters[key]["pairs"].append(row)
    changed_rel = {os.path.relpath(path, root) for path in target_abs}
    relevant = [cluster for cluster in clusters.values() if cluster["files"] & changed_rel]
    ordered = sorted(relevant, key=lambda cluster: (-len(cluster["files"]), sorted(cluster["files"])[0]))
    result_clusters = [
        {
            "files": [{"path": path, "changed": path in changed_rel} for path in sorted(cluster["files"])],
            "pairs": sorted(cluster["pairs"], key=lambda row: (not (row["a_changed"] or row["b_changed"]), -row["shared_a"])),
        }
        for cluster in ordered
    ]
    weak = sorted(
        (row for row in rows if not row["strong"] and (row["a_changed"] or row["b_changed"])),
        key=lambda row: -row["shared_a"],
    )
    return result_clusters, weak


def describe(row):
    parts = [f"{row['shared_a']}/{row['shared_b']} shared lines", f"{int(row['coverage_a'] * 100)}%/{int(row['coverage_b'] * 100)}% of body"]
    if row["ast"]:
        parts.append(f"structure {row['ast']:.2f} over {row['ast_lines']} lines")
    parts.append("+".join(row["kinds"]))
    return ", ".join(parts)


def render(clusters, weak, targets, scan_roots, root):
    out = []
    out.append(f"Scanned: {', '.join(os.path.relpath(path, root) or '.' for path in scan_roots)}")
    out.append(f"Files under review: {len(targets)}")
    out.append("")
    if not clusters:
        out.append("No strong duplicate clusters found.")
    for index, cluster in enumerate(clusters, start=1):
        existing = sum(1 for item in cluster["files"] if not item["changed"])
        out.append(f"## Cluster {index}: {len(cluster['files'])} files, {existing} outside the change")
        for item in cluster["files"]:
            out.append(f"- {item['path']}  [{'changed' if item['changed'] else 'EXISTING, outside the change'}]")
        out.append("  pairs:")
        for row in cluster["pairs"][:MAX_PAIRS_SHOWN]:
            out.append(f"  - {os.path.basename(row['a'])} ~ {os.path.basename(row['b'])}: {describe(row)}")
        if len(cluster["pairs"]) > MAX_PAIRS_SHOWN:
            out.append(f"  - ... {len(cluster['pairs']) - MAX_PAIRS_SHOWN} more pairs (use --json)")
        out.append("")
    if weak:
        out.append(f"## Partial overlaps ({len(weak)}): shared blocks, not whole-file twins")
        for row in weak[:MAX_PARTIAL_SHOWN]:
            out.append(f"- {row['a']} ~ {row['b']}: {describe(row)}")
        if len(weak) > MAX_PARTIAL_SHOWN:
            out.append(f"- ... {len(weak) - MAX_PARTIAL_SHOWN} more (use --json)")
    out.append("")
    out.append("Scores are leads, not verdicts: open every file in a cluster side by side before reporting it.")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", help="base ref to diff against (default: auto-detect)")
    parser.add_argument("--files", nargs="+", help="compare these files to the codebase instead of using the git diff")
    parser.add_argument("--root", nargs="+", help="directories to scan (default: the source root of each changed file's package)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()

    root = repo_root()
    if args.files:
        targets = [os.path.relpath(os.path.realpath(path), root) for path in args.files]
    else:
        targets = changed_files(root, args.base or default_base(root))
    targets = [path for path in targets if is_source(path) and os.path.exists(os.path.join(root, path))]
    if not targets:
        print("No changed source files to check.")
        return 0

    if args.root:
        scan_roots = sorted({os.path.realpath(path) for path in args.root})
    else:
        scan_roots = sorted({scan_root_for(root, path) for path in targets})

    pairs, target_abs = collect(root, targets, scan_roots)
    clusters, weak = analyse(root, pairs, target_abs)

    if args.json:
        print(json.dumps({"scan_roots": scan_roots, "targets": targets, "clusters": clusters, "partial": weak}, indent=2))
    else:
        print(render(clusters, weak, targets, scan_roots, root))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        print(f"find_clones: {error}", file=sys.stderr)
        sys.exit(2)
