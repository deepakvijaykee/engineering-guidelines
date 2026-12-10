#!/usr/bin/env bash
# Install skills, reviewer roles, and project wiring across coding harnesses
# (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, etc.).
#
#   ./install.sh user [--agents] [--claude] [--codex] [--all]
#       Install skills into user agent directories (default: --agents):
#         --agents  ~/.agents/skills (Codex, Pi, OpenCode, Antigravity CLI, etc.)
#         --claude  ~/.claude/skills and ~/.claude/agents (adds Claude frontmatter)
#         --codex   ~/.codex/skills
#         --all     all of the above
#       Existing entries with the same name are backed up first.
#
#   ./install.sh project [--copy | --link] [--process] <repo-dir> [packs...]
#       Render AGENTS.md (single source of truth) and a thin CLAUDE.md pointer.
#         --copy     (default) copy selected files into <repo-dir>/.guidelines/
#         --link     reference this checkout by absolute path (local machine only)
#         --process  include the optional owner-led multi-role workflow (process/)
#       Never overwrites existing AGENTS.md or CLAUDE.md (writes *.guidelines-template).
set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true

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

install_skills_into() {  # <label> <dest-dir> <backup-root>
  local label="$1" dest="$2" backup="$3" s
  echo "$label ($dest):"
  for s in "$GUIDELINES"/procedures/skills/*/; do
    backup_then_copy "${s%/}" "$dest" "$backup"
  done
}

install_claude_agent() {  # <src-md>
  local src="$1" name desc dest tmp
  name="$(basename "$src" .md)"
  desc="$(awk 'NR>1 && NF {p=1; printf "%s%s", (s?" ":""), $0; s=1; next} p {exit} END {print ""}' "$src" | tr '"\\' "'/")"
  dest="$HOME/.claude/agents/$name.md"
  tmp="$dest.tmp.$$"
  mkdir -p "$HOME/.claude/agents"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    mkdir -p "$HOME/.claude/skill-backups/$STAMP/agents"
    mv "$dest" "$HOME/.claude/skill-backups/$STAMP/agents/"
    echo "  backed up existing $dest"
  fi
  printf -- '---\nname: %s\ndescription: "%s"\ntools: Read, Grep, Glob, Bash\n---\n\n' "$name" "$desc" > "$tmp"
  cat "$src" >> "$tmp"
  mv "$tmp" "$dest"
  echo "  installed $dest"
}

cmd_user() {
  local agents=0 claude=0 codex=0 a r
  [ $# -eq 0 ] && agents=1
  for a in "$@"; do
    case "$a" in
      --agents) agents=1 ;;
      --claude) claude=1 ;;
      --codex) codex=1 ;;
      --all) agents=1; claude=1; codex=1 ;;
      *) echo "unknown option: $a" >&2; exit 2 ;;
    esac
  done
  [ $agents -eq 1 ] && install_skills_into "Shared agent skills" "$HOME/.agents/skills" "$HOME/.agents/skill-backups/$STAMP"
  if [ $claude -eq 1 ]; then
    install_skills_into "Claude Code" "$HOME/.claude/skills" "$HOME/.claude/skill-backups/$STAMP"
    install_claude_agent "$GUIDELINES/procedures/agents/independent-reviewer.md"
    for r in "$GUIDELINES"/process/roles/*.md; do
      install_claude_agent "$r"
    done
  fi
  [ $codex -eq 1 ] && install_skills_into "Codex" "$HOME/.codex/skills" "$HOME/.codex/skill-backups/$STAMP"
  if [ $agents -eq 1 ] && [ $claude -eq 0 ] && [ $codex -eq 0 ]; then
    echo "Tip: pass --claude for ~/.claude (skills + subagents), --codex for ~/.codex, or --all."
  fi
}

render_template() {  # <template> <target> <project> <ref> <pack_list> <pack_imports> <proc_import>
  local tmpl="$1" out="$2" project="$3" ref="$4" pack_list="$5" pack_imports="$6" proc_import="$7" tmp line
  if [ -e "$out" ] || [ -L "$out" ]; then out="$out.guidelines-template"; fi
  tmp="$out.tmp.$$"
  {
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in
        "{{PACK_LIST}}")      [ -n "$pack_list" ] && printf '%s' "$pack_list" ;;
        "{{PACK_IMPORTS}}")   [ -n "$pack_imports" ] && printf '%s' "$pack_imports" ;;
        "{{PROCESS_IMPORT}}") [ -n "$proc_import" ] && printf '%s' "$proc_import" ;;
        *)
          line="${line//\{\{PROJECT\}\}/$project}"
          line="${line//\{\{GUIDELINES_REF\}\}/$ref}"
          printf '%s\n' "$line" ;;
      esac
    done < "$tmpl"
  } > "$tmp"
  mv "$tmp" "$out"
  echo "  wrote $out"
}

cmd_project() {
  local mode="" use_process=0 repo="" raw_packs=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --copy) [ -n "$mode" ] && [ "$mode" != "copy" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="copy"; shift ;;
      --link) [ -n "$mode" ] && [ "$mode" != "link" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="link"; shift ;;
      --process) use_process=1; shift ;;
      -*) echo "unknown option: $1" >&2; exit 2 ;;
      *) if [ -z "$repo" ]; then repo="$1"; else raw_packs+=("$1"); fi; shift ;;
    esac
  done
  [ -n "$mode" ] || mode="copy"
  [ -n "$repo" ] || { echo "usage: install.sh project [--copy|--link] [--process] <repo-dir> [packs...]" >&2; exit 2; }
  [ -d "$repo" ] || { echo "not a directory: $repo" >&2; exit 2; }

  local packs=() seen=" " has_general=0 has_llm=0 has_rl=0 p
  for p in "${raw_packs[@]+"${raw_packs[@]}"}"; do
    [ -f "$GUIDELINES/packs/$p.md" ] || { echo "unknown pack: $p (see packs/)" >&2; exit 2; }
    case "$seen" in *" $p "*) continue ;; esac
    seen+="$p "; packs+=("$p")
    [ "$p" = "general" ] && has_general=1
    [ "$p" = "llm-training" ] && has_llm=1
    [ "$p" = "rl-training" ] && has_rl=1
  done
  if [ $use_process -eq 1 ] && [ $has_general -eq 0 ]; then
    packs=("general" "${packs[@]+"${packs[@]}"}")
    echo "  note: added 'general' pack (default code standard for --process)"
  fi
  if [ $has_rl -eq 1 ] && [ $has_llm -eq 0 ]; then
    echo "  warning: 'rl-training' expects 'llm-training' and 'general' (consider adding them)" >&2
  fi

  repo="$(cd "$repo" && pwd)"
  local project ref="$GUIDELINES"
  project="$(basename "$repo")"
  if [ "$mode" = "copy" ]; then
    ref=".guidelines"
    local dst="$repo/.guidelines"
    _INSTALL_STAGE="$repo/.guidelines.tmp.$$"
    trap 'rm -rf "${_INSTALL_STAGE:-}"' EXIT
    mkdir -p "$_INSTALL_STAGE/packs" "$_INSTALL_STAGE/procedures/agents"
    cp "$GUIDELINES/core.md" "$_INSTALL_STAGE/core.md"
    cp "$GUIDELINES/procedures/agents/independent-reviewer.md" "$_INSTALL_STAGE/procedures/agents/independent-reviewer.md"
    for p in "${packs[@]+"${packs[@]}"}"; do cp "$GUIDELINES/packs/$p.md" "$_INSTALL_STAGE/packs/$p.md"; done
    if [ $use_process -eq 1 ]; then
      mkdir -p "$_INSTALL_STAGE/process/roles"
      cp "$GUIDELINES/process/README.md" "$GUIDELINES/process/principles.md" "$GUIDELINES/process/templates.md" "$_INSTALL_STAGE/process/"
      cp "$GUIDELINES"/process/roles/*.md "$_INSTALL_STAGE/process/roles/"
    fi
    rm -rf "$dst" && mv "$_INSTALL_STAGE" "$dst" && _INSTALL_STAGE="" && trap - EXIT
    echo "  copied selected guidelines into $dst"
  fi

  local imports="" list="" proc_import="" agents_tmpl="$GUIDELINES/templates/AGENTS.md.tmpl"
  for p in "${packs[@]+"${packs[@]}"}"; do
    imports+="@$ref/packs/$p.md"$'\n'
    list+="- \`$ref/packs/$p.md\`"$'\n'
  done
  if [ $use_process -eq 1 ]; then
    proc_import="@$ref/process/principles.md"$'\n'
    agents_tmpl="$GUIDELINES/templates/AGENTS.process.md.tmpl"
  fi
  render_template "$agents_tmpl" "$repo/AGENTS.md" "$project" "$ref" "$list" "$imports" "$proc_import"
  render_template "$GUIDELINES/templates/CLAUDE.md.tmpl" "$repo/CLAUDE.md" "$project" "$ref" "$list" "$imports" "$proc_import"
  echo "Fill in the TODO sections in AGENTS.md (CLAUDE.md imports it automatically), then commit the files you keep."
}

case "${1:-}" in
  user) shift; cmd_user "$@" ;;
  project) shift; cmd_project "$@" ;;
  *) sed -n '2,18p' "$0"; exit 2 ;;
esac
