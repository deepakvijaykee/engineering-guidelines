#!/usr/bin/env bash
# Install the engineering guidelines' procedures and wire them into projects.
#
#   ./install.sh user [--claude] [--codex]
#       Copy skills (and, for Claude Code, the independent-reviewer subagent)
#       into the user's agent directories. Default: --claude. Existing entries
#       with the same name are moved to a timestamped backup first.
#
#   ./install.sh project <repo-dir> [general] [llm-training] [rl-training] [research-evidence]
#       Render templates/CLAUDE.md.tmpl and templates/AGENTS.md.tmpl into the
#       repository with the chosen packs. Never overwrites: if a file exists,
#       writes <file>.guidelines-template next to it for manual merging.
#
#   ./install.sh hook
#       Print the Claude Code settings snippet that runs the structure-metrics
#       hook after edits. Settings are not modified automatically.
set -euo pipefail

GUIDELINES="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"

backup_then_copy() {  # <src-dir> <dest-parent> <backup-root>
  local src="$1" parent="$2" backup="$3" name
  name="$(basename "$src")"
  mkdir -p "$parent"
  if [ -e "$parent/$name" ] || [ -L "$parent/$name" ]; then
    mkdir -p "$backup"
    mv "$parent/$name" "$backup/$name"
    echo "  backed up existing $parent/$name -> $backup/$name"
  fi
  cp -R "$src" "$parent/$name"
  echo "  installed $parent/$name"
}

cmd_user() {
  local claude=0 codex=0
  [ $# -eq 0 ] && claude=1
  for a in "$@"; do
    case "$a" in
      --claude) claude=1 ;;
      --codex) codex=1 ;;
      *) echo "unknown option: $a" >&2; exit 2 ;;
    esac
  done
  if [ $claude -eq 1 ]; then
    echo "Claude Code (~/.claude):"
    for s in "$GUIDELINES"/procedures/skills/*/; do
      backup_then_copy "${s%/}" "$HOME/.claude/skills" "$HOME/.claude/skill-backups/$STAMP"
    done
    mkdir -p "$HOME/.claude/agents"
    for a in "$GUIDELINES"/procedures/agents/*.md; do
      local dest="$HOME/.claude/agents/$(basename "$a")"
      if [ -e "$dest" ]; then
        mkdir -p "$HOME/.claude/skill-backups/$STAMP/agents"
        mv "$dest" "$HOME/.claude/skill-backups/$STAMP/agents/"
        echo "  backed up existing $dest"
      fi
      cp "$a" "$dest"; echo "  installed $dest"
    done
  fi
  if [ $codex -eq 1 ]; then
    echo "Codex (~/.codex/skills):"
    for s in "$GUIDELINES"/procedures/skills/*/; do
      backup_then_copy "${s%/}" "$HOME/.codex/skills" "$HOME/.codex/skill-backups/$STAMP"
    done
  fi
}

cmd_project() {
  local repo="${1:?usage: install.sh project <repo-dir> [packs...]}"; shift
  [ -d "$repo" ] || { echo "not a directory: $repo" >&2; exit 2; }
  local project imports="" list="" p
  project="$(basename "$(cd "$repo" && pwd)")"
  for p in "$@"; do
    [ -f "$GUIDELINES/packs/$p.md" ] || { echo "unknown pack: $p (see packs/)" >&2; exit 2; }
    imports+="@$GUIDELINES/packs/$p.md"$'\n'
    list+="- \`$GUIDELINES/packs/$p.md\`"$'\n'
  done
  render() {  # <template> <target>
    local out="$2"
    [ -e "$out" ] && out="$out.guidelines-template"
    python3 - "$1" "$out" "$project" "$GUIDELINES" "$imports" "$list" <<'PY'
import sys
tmpl, out, project, guidelines, imports, plist = sys.argv[1:7]
text = open(tmpl).read()
text = (text.replace("{{PROJECT}}", project).replace("{{GUIDELINES}}", guidelines)
            .replace("{{PACK_IMPORTS}}\n", imports).replace("{{PACK_LIST}}\n", plist))
open(out, "w").write(text)
PY
    echo "  wrote $out"
  }
  render "$GUIDELINES/templates/CLAUDE.md.tmpl" "$repo/CLAUDE.md"
  render "$GUIDELINES/templates/AGENTS.md.tmpl" "$repo/AGENTS.md"
  echo "Fill in the TODO sections, then commit the files you keep."
}

cmd_hook() {
  cat <<EOF
Add to the "hooks" section of ~/.claude/settings.json (all projects) or a
project's .claude/settings.json:

  "PostToolUse": [
    {
      "matcher": "Edit|Write|MultiEdit",
      "hooks": [
        { "type": "command",
          "command": "python3 $GUIDELINES/tools/structure_metrics.py hook" }
      ]
    }
  ]

The hook reports to the agent when an edit increases None-comparisons,
optionals, private reach-throughs, duck typing, broad excepts, asserts, or host
syncs relative to HEAD. It never blocks the edit.
EOF
}

case "${1:-}" in
  user) shift; cmd_user "$@" ;;
  project) shift; cmd_project "$@" ;;
  hook) shift; cmd_hook ;;
  *) sed -n '2,18p' "$0"; exit 2 ;;
esac
