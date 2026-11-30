#!/usr/bin/env bash
# Usage: ./install.sh [--copy] [--target DIR] [--no-agents] [skill ...]
#        ./install.sh --pack NAME PROJECT_DIR
# Links (or copies) skills into ~/.claude/skills and the stakeholder agents into ~/.claude/agents.
# --pack copies a persona pack (personas/NAME) into PROJECT_DIR/.claude/agents, keeping existing files.
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.claude"
MODE=link
AGENTS=1
SKILLS=()
PACK=
PACK_MODE=
PROJECT=

while [ $# -gt 0 ]; do
  case "$1" in
    --copy) MODE=copy ;;
    --target) [ $# -ge 2 ] || { echo "error: --target needs a directory" >&2; exit 1; }; TARGET="$2"; shift ;;
    --target=*) TARGET="${1#--target=}" ;;
    --no-agents) AGENTS=0 ;;
    --pack) [ $# -ge 3 ] || { echo "error: --pack needs NAME and PROJECT_DIR" >&2; exit 1; }; PACK_MODE=1; PACK="${2%/}"; PROJECT="$3"; shift 2 ;;
    -h|--help) sed -n 2,5p "$0"; exit 0 ;;
    *) SKILLS+=("${1%/}") ;;
  esac
  shift
done

if [ -n "${PACK_MODE:-}" ]; then
  case "$PACK" in ""|*/*|.*) echo "error: invalid pack name '$PACK'" >&2; exit 1 ;; esac
  [ ${#SKILLS[@]} -eq 0 ] || { echo "error: --pack can't be combined with skill names" >&2; exit 1; }
  [ -d "$REPO/personas/$PACK" ] || { echo "error: no persona pack '$PACK' (have: $(ls "$REPO/personas" | tr '\n' ' '))" >&2; exit 1; }
  [ -d "$PROJECT" ] || { echo "error: no project directory '$PROJECT'" >&2; exit 1; }
  mkdir -p "$PROJECT/.claude/agents"
  for a in "$REPO/personas/$PACK"/*.md; do
    dest="$PROJECT/.claude/agents/$(basename "$a")"
    if [ -e "$dest" ]; then echo "skip  $dest (exists)" >&2; else cp "$a" "$dest"; echo "ok    $dest"; fi
  done
  exit 0
fi

[ -n "$TARGET" ] || { echo "error: --target needs a directory" >&2; exit 1; }

if [ ${#SKILLS[@]} -eq 0 ]; then
  for d in "$REPO"/*/SKILL.md; do SKILLS+=("$(basename "$(dirname "$d")")"); done
fi

place() {
  local src="$1" dest="$2"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "skip  $dest (exists and is not a link; move it away to install)" >&2
    return
  fi
  rm -f "$dest"
  if [ "$MODE" = copy ]; then cp -R "$src" "$dest"; else ln -s "$src" "$dest"; fi
  echo "ok    $dest"
}

for s in "${SKILLS[@]}"; do
  [ -f "$REPO/$s/SKILL.md" ] || { echo "error: no skill named '$s'" >&2; exit 1; }
done
if printf '%s\n' "${SKILLS[@]}" | grep -qx frontend-review && ! printf '%s\n' "${SKILLS[@]}" | grep -qx frontend-dev; then
  SKILLS+=(frontend-dev)
fi

mkdir -p "$TARGET/skills"
for s in "${SKILLS[@]}"; do
  place "$REPO/$s" "$TARGET/skills/$s"
done

if [ "$AGENTS" = 1 ] && printf '%s\n' "${SKILLS[@]}" | grep -qx stakeholder-review; then
  mkdir -p "$TARGET/agents"
  for a in "$REPO"/agents/*.md; do place "$a" "$TARGET/agents/$(basename "$a")"; done
fi
