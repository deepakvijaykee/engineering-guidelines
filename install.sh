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
STAMP="$(date +%Y%m%d-%H%M%S)-$$"
_CLEANUP_PATHS=()
cleanup() {
  local _p
  for _p in "${_CLEANUP_PATHS[@]+"${_CLEANUP_PATHS[@]}"}"; do rm -rf "$_p"; done
}
trap cleanup EXIT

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
  _CLEANUP_PATHS+=("$tmp")
  printf -- '---\nname: %s\ndescription: "%s"\ntools: Read, Grep, Glob, Bash\n---\n\n' "$name" "$desc" > "$tmp"
  cat "$src" >> "$tmp"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    mkdir -p "$HOME/.claude/skill-backups/$STAMP/agents"
    mv "$dest" "$HOME/.claude/skill-backups/$STAMP/agents/"
    echo "  backed up existing $dest"
  fi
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
  _CLEANUP_PATHS+=("$tmp")
  {
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in
        "{{PACK_LIST}}")      if [ -n "$pack_list" ]; then printf '%s' "$pack_list"; fi ;;
        "{{PACK_IMPORTS}}")   if [ -n "$pack_imports" ]; then printf '%s' "$pack_imports"; fi ;;
        "{{PROCESS_IMPORT}}") if [ -n "$proc_import" ]; then printf '%s' "$proc_import"; fi ;;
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
    case "$p" in ""|*/*|*..*) echo "invalid pack name: $p" >&2; exit 2 ;; esac
    [ -f "$GUIDELINES/packs/$p.md" ] || { echo "unknown pack: $p (see packs/)" >&2; exit 2; }
    case "$seen" in *" $p "*) continue ;; esac
    seen+="$p "; packs+=("$p")
    [ "$p" = "general" ] && has_general=1
    [ "$p" = "llm-training" ] && has_llm=1
    [ "$p" = "rl-training" ] && has_rl=1
  done
  if [ $use_process -eq 1 ] && [ $has_general -eq 0 ]; then
    packs=("general" "${packs[@]+"${packs[@]}"}")
    has_general=1
    echo "  note: added 'general' pack (default code standard for --process)"
  fi
  if [ $has_rl -eq 1 ]; then
    local missing=()
    [ $has_general -eq 0 ] && missing+=("general")
    [ $has_llm -eq 0 ] && missing+=("llm-training")
    [ ${#missing[@]} -gt 0 ] && echo "  warning: 'rl-training' expects ${missing[*]} (consider adding)" >&2
  elif [ $has_llm -eq 1 ] && [ $has_general -eq 0 ]; then
    echo "  warning: 'llm-training' expects general (consider adding)" >&2
  fi

  repo="$(cd "$repo" && pwd)"
  local project ref="$GUIDELINES"
  project="$(basename "$repo")"
  if [ "$mode" = "copy" ]; then
    ref=".guidelines"
    local dst="$repo/.guidelines" stage="$repo/.guidelines.tmp.$$"
    _CLEANUP_PATHS+=("$stage")
    mkdir -p "$stage/packs"
    cp "$GUIDELINES/core.md" "$stage/core.md"
    for p in "${packs[@]+"${packs[@]}"}"; do cp "$GUIDELINES/packs/$p.md" "$stage/packs/$p.md"; done
    if [ $use_process -eq 1 ]; then
      mkdir -p "$stage/process/roles"
      cp "$GUIDELINES/process/README.md" "$GUIDELINES/process/principles.md" "$GUIDELINES/process/templates.md" "$stage/process/"
      cp "$GUIDELINES"/process/roles/*.md "$stage/process/roles/"
    else
      mkdir -p "$stage/procedures/agents"
      cp "$GUIDELINES/procedures/agents/independent-reviewer.md" "$stage/procedures/agents/independent-reviewer.md"
    fi
    local rev="unknown"
    if rev="$(git -C "$GUIDELINES" rev-parse --short HEAD 2>/dev/null)"; then :; else rev="unknown"; fi
    {
      printf 'source=%s\n' "$rev"
      printf 'process=%s\n' "$use_process"
      printf 'packs=%s\n' "${packs[*]+"${packs[*]}"}"
    } > "$stage/VERSION"
    if [ -e "$dst" ] || [ -L "$dst" ]; then
      local old="$repo/.guidelines.old.$$"
      mv "$dst" "$old"
      if mv "$stage" "$dst"; then
        rm -rf "$old"
      else
        mv "$old" "$dst"
        exit 1
      fi
    else
      mv "$stage" "$dst"
    fi
    echo "  copied selected guidelines into $dst"
  elif [ -d "$repo/.guidelines" ]; then
    echo "  note: existing $repo/.guidelines is not referenced in --link mode (remove it if unused)"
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
