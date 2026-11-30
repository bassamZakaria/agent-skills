#!/usr/bin/env bash
# check-skills.sh — verify the skills this one depends on are installed, and fail
# with actionable install instructions if any are missing.
#
# Usage: check-skills.sh <skill-name> [<skill-name> ...]
# Exit 0 = all present. Exit 1 = one or more missing (names + install commands on stderr).
#
# A skill is "installed" if a SKILL.md for it exists in any known skills location,
# or a directory named for it exists under a Claude Code plugin cache.

set -uo pipefail

SEARCH_DIRS=(
  "$HOME/.claude/skills"
  "$HOME/.agents/skills"
  "$HOME/.codex/skills"
  "${CLAUDE_PROJECT_DIR:-.}/.claude/skills"
  ".claude/skills"
)

is_installed() {
  local skill="$1" d
  for d in "${SEARCH_DIRS[@]}"; do
    [ -e "$d/$skill/SKILL.md" ] && return 0
  done
  # plugin marketplaces (skills nested under a plugin)
  find "$HOME/.claude/plugins" -maxdepth 8 -type d -name "$skill" 2>/dev/null | grep -q . && return 0
  return 1
}

# Best-guess install command for a given skill name.
install_hint() {
  case "$1" in
    vercel-*|web-design-guidelines|writing-guidelines)
      echo "  npx skills add https://github.com/vercel-labs/agent-skills --skill $1" ;;
    *)
      echo "  ./install.sh $1   # from https://github.com/bassamZakaria/agent-skills" ;;
  esac
}

missing=()
for skill in "$@"; do
  is_installed "$skill" || missing+=("$skill")
done

if [ "${#missing[@]}" -gt 0 ]; then
  {
    echo ""
    echo "✗ Missing required skill(s): ${missing[*]}"
    echo ""
    echo "This skill orchestrates them — install the missing ones, then retry:"
    for s in "${missing[@]}"; do install_hint "$s"; done
    echo ""
    echo "Vercel skills source: https://github.com/vercel-labs/agent-skills"
  } >&2
  exit 1
fi

echo "✓ all required skills present: $*"
