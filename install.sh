#!/usr/bin/env bash
# Install skills, reviewer roles, and project wiring across coding harnesses
# (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, etc.).
set -euo pipefail
unset CDPATH
shopt -u patsub_replacement 2>/dev/null || true

GUIDELINES="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
_CLEANUP_PATHS=()
cleanup() {
  local _p
  for _p in "${_CLEANUP_PATHS[@]+"${_CLEANUP_PATHS[@]}"}"; do rm -rf "$_p"; done
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

usage() {
  cat <<'EOF'
Usage:
  ./install.sh user [--agents] [--claude] [--codex] [--all]
      Install skills into user agent directories (default: --agents):
        --agents  ~/.agents/skills (Codex, Pi, OpenCode, Antigravity CLI, etc.)
        --claude  ~/.claude/skills and ~/.claude/agents (adds Claude frontmatter)
        --codex   ~/.codex/skills
        --all     all of the above
      Existing entries with the same name are backed up first.

  ./install.sh project [--copy | --link] [--process] <repo-dir> [packs...]
      Render AGENTS.md (single source of truth) and a thin CLAUDE.md pointer.
        --copy     (default) copy selected files into <repo-dir>/.guidelines/
        --link     reference this checkout by absolute path (local machine only)
        --process  include the optional owner-led multi-role workflow (process/)
      Never overwrites existing AGENTS.md or CLAUDE.md (writes *.guidelines-template).
EOF
}

publish_path() {  # <staged-path> <dest-path> [backup-dir]
  local staged="$1" dest="$2" backup_dir="${3:-}" name displaced=""
  name="$(basename "$dest")"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ -n "$backup_dir" ]; then
      mkdir -p "$backup_dir"
      displaced="$backup_dir/$name"
    else
      displaced="$dest.old.$$"
    fi
    mv "$dest" "$displaced"
  fi
  if ! mv "$staged" "$dest"; then
    if [ -n "$displaced" ]; then mv "$displaced" "$dest"; fi
    exit 1
  fi
  if [ -n "$displaced" ]; then
    if [ -n "$backup_dir" ]; then
      echo "  backed up existing $dest -> $displaced"
    else
      rm -rf "$displaced"
    fi
  fi
}

install_skill_dir() {  # <src-dir> <dest-parent> <backup-dir>
  local src="$1" parent="$2" backup_dir="$3" name tmp
  name="$(basename "$src")"
  mkdir -p "$parent"
  tmp="$parent/$name.tmp.$$"
  _CLEANUP_PATHS+=("$tmp")
  cp -R "$src" "$tmp"
  publish_path "$tmp" "$parent/$name" "$backup_dir"
  echo "  installed $parent/$name"
}

install_skills_into() {  # <label> <dest-dir> <backup-dir>
  local label="$1" dest="$2" backup_dir="$3" s
  echo "$label ($dest):"
  for s in "$GUIDELINES"/procedures/skills/*/; do
    install_skill_dir "${s%/}" "$dest" "$backup_dir"
  done
}

install_claude_agent() {  # <src-md> <backup-root>
  local src="$1" backup_root="$2" name desc dest tmp
  name="$(basename "$src" .md)"
  desc="$(awk 'NR>1 && NF {p=1; printf "%s%s", (s?" ":""), $0; s=1; next} p {exit} END {print ""}' "$src" | tr '"\\' "'/")"
  dest="$HOME/.claude/agents/$name.md"
  tmp="$dest.tmp.$$"
  mkdir -p "$HOME/.claude/agents"
  _CLEANUP_PATHS+=("$tmp")
  printf -- '---\nname: %s\ndescription: "%s"\ntools: Read, Grep, Glob, Bash\n---\n\n' "$name" "$desc" > "$tmp"
  cat "$src" >> "$tmp"
  publish_path "$tmp" "$dest" "$backup_root/agents"
  echo "  installed $dest"
}

cmd_user() {
  local agents=0 claude=0 codex=0 stamp a r
  [ $# -eq 0 ] && agents=1
  for a in "$@"; do
    case "$a" in
      -h|--help) usage; exit 0 ;;
      --agents) agents=1 ;;
      --claude) claude=1 ;;
      --codex) codex=1 ;;
      --all) agents=1; claude=1; codex=1 ;;
      *) echo "unknown option: $a" >&2; usage >&2; exit 2 ;;
    esac
  done
  stamp="$(date +%Y%m%d-%H%M%S)-$$"
  [ $agents -eq 1 ] && install_skills_into "Shared agent skills" "$HOME/.agents/skills" "$HOME/.agents/skill-backups/$stamp"
  if [ $claude -eq 1 ]; then
    install_skills_into "Claude Code" "$HOME/.claude/skills" "$HOME/.claude/skill-backups/$stamp"
    install_claude_agent "$GUIDELINES/procedures/agents/independent-reviewer.md" "$HOME/.claude/skill-backups/$stamp"
    for r in "$GUIDELINES"/process/roles/*.md; do
      install_claude_agent "$r" "$HOME/.claude/skill-backups/$stamp"
    done
  fi
  [ $codex -eq 1 ] && install_skills_into "Codex" "$HOME/.codex/skills" "$HOME/.codex/skill-backups/$stamp"
  if [ $agents -eq 1 ] && [ $claude -eq 0 ] && [ $codex -eq 0 ]; then
    echo "Tip: pass --claude for ~/.claude (skills + subagents), --codex for ~/.codex, or --all."
  fi
}

target_path_for() {  # <desired-path>
  if [ -e "$1" ] || [ -L "$1" ]; then
    printf '%s.guidelines-template\n' "$1"
  else
    printf '%s\n' "$1"
  fi
}

render_template() {  # <template> <out-path> <project> <ref> <pack_list> <pack_imports> <proc_import>
  local tmpl="$1" out="$2" project="$3" ref="$4" pack_list="$5" pack_imports="$6" proc_import="$7" tmp line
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

copy_guidelines_tree() {  # <repo-dir> <use-process> [packs...]
  local repo="$1" use_process="$2"
  shift 2
  local dst="$repo/.guidelines" stage="$repo/.guidelines.tmp.$$" rev p
  _CLEANUP_PATHS+=("$stage")
  mkdir -p "$stage"
  cp "$GUIDELINES/core.md" "$stage/core.md"
  if [ $# -gt 0 ]; then
    mkdir -p "$stage/packs"
    for p in "$@"; do cp "$GUIDELINES/packs/$p.md" "$stage/packs/$p.md"; done
  fi
  if [ "$use_process" -eq 1 ]; then
    mkdir -p "$stage/process/roles"
    cp "$GUIDELINES/process/README.md" "$GUIDELINES/process/principles.md" "$GUIDELINES/process/templates.md" "$stage/process/"
    cp "$GUIDELINES"/process/roles/*.md "$stage/process/roles/"
  else
    mkdir -p "$stage/procedures/agents"
    cp "$GUIDELINES/procedures/agents/independent-reviewer.md" "$stage/procedures/agents/independent-reviewer.md"
  fi
  rev="$(git -C "$GUIDELINES" rev-parse --short HEAD 2>/dev/null || echo unknown)"
  if [ "$rev" != "unknown" ] && [ -n "$(git -C "$GUIDELINES" status --porcelain 2>/dev/null || true)" ]; then
    rev="${rev}-dirty"
  fi
  {
    printf 'source=%s\n' "$rev"
    printf 'process=%s\n' "$use_process"
    printf 'packs=%s\n' "$*"
  } > "$stage/VERSION"
  publish_path "$stage" "$dst"
  echo "  copied selected guidelines into $dst"
}

cmd_project() {
  local mode="" use_process=0 seen_repo=0 repo="" raw_packs=()
  while [ $# -gt 0 ]; do
    case "$1" in
      -h|--help) usage; exit 0 ;;
      --copy) [ -n "$mode" ] && [ "$mode" != "copy" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="copy"; shift ;;
      --link) [ -n "$mode" ] && [ "$mode" != "link" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="link"; shift ;;
      --process) use_process=1; shift ;;
      -*) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
      *)
        if [ $seen_repo -eq 0 ]; then
          repo="$1"; seen_repo=1
        else
          raw_packs+=("$1")
        fi
        shift ;;
    esac
  done
  [ -n "$mode" ] || mode="copy"
  [ $seen_repo -eq 1 ] && [ -n "$repo" ] || { usage >&2; exit 2; }
  [ -d "$repo" ] || { echo "not a directory: $repo" >&2; exit 2; }

  local packs=() seen=" " has_general=0 has_llm=0 has_rl=0 p
  for p in "${raw_packs[@]+"${raw_packs[@]}"}"; do
    case "$p" in ""|*[!a-zA-Z0-9_-]*) echo "invalid pack name: $p" >&2; exit 2 ;; esac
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
    copy_guidelines_tree "$repo" "$use_process" "${packs[@]+"${packs[@]}"}"
  elif [ -e "$repo/.guidelines" ] || [ -L "$repo/.guidelines" ]; then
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
  local agents_out claude_out
  agents_out="$(target_path_for "$repo/AGENTS.md")"
  claude_out="$(target_path_for "$repo/CLAUDE.md")"
  render_template "$agents_tmpl" "$agents_out" "$project" "$ref" "$list" "$imports" "$proc_import"
  render_template "$GUIDELINES/templates/CLAUDE.md.tmpl" "$claude_out" "$project" "$ref" "$list" "$imports" "$proc_import"
  if [ "$agents_out" != "$repo/AGENTS.md" ] || [ "$claude_out" != "$repo/CLAUDE.md" ]; then
    echo "Existing AGENTS.md or CLAUDE.md kept intact; merge the written *.guidelines-template file(s) as needed."
  else
    echo "Fill in the TODO sections in AGENTS.md (CLAUDE.md imports it automatically), then commit the files you keep."
  fi
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  user) shift; cmd_user "$@" ;;
  project) shift; cmd_project "$@" ;;
  *) usage >&2; exit 2 ;;
esac
