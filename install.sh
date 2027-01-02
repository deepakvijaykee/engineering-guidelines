#!/usr/bin/env bash
# Install skills, the independent reviewer, and project wiring across coding
# tools (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, Cursor, etc.).
set -euo pipefail
unset CDPATH
shopt -u patsub_replacement 2>/dev/null || true

GUIDELINES="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RETIRED_SKILLS=(blast-radius interrogate)
_CLEANUP_PATHS=()
cleanup() {
  local _p
  for _p in "${_CLEANUP_PATHS[@]+"${_CLEANUP_PATHS[@]}"}"; do rm -rf "$_p"; done
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

available_packs() {
  local p out=""
  for p in "$GUIDELINES"/packs/*.md; do
    out+="${out:+, }$(basename "$p" .md)"
  done
  printf '%s\n' "$out"
}

usage() {
  cat <<EOF
Usage:
  ./install.sh user [--core] [--agents] [--claude] [--codex] [--opencode] [--pi] [--all]
      Install skills into user tool directories (default: --agents, installs core + auxiliary):
        --core      install only core workflow skills (skip auxiliary specialists)
        --agents    ~/.agents/skills (shared skills folder: Pi, OpenCode, Antigravity CLI, etc.)
        --claude    ~/.claude/skills and ~/.claude/agents/independent-reviewer.md
        --codex     ~/.codex/skills (Codex-specific skills folder)
        --opencode  ~/.agents/skills and ~/.config/opencode/agents/independent-reviewer.md
        --pi        ~/.agents/skills and ~/.pi/agent/agents/independent-reviewer.md
        --all       all of the above
      Existing entries with the same name and retired skills from earlier versions are backed up
      before being replaced or removed; unrelated user skills are left untouched.

  ./install.sh project [--copy | --link] <repo-dir> [packs...]
      Create AGENTS.md (shared agent instructions) and a small CLAUDE.md that imports it.
        --copy  (default) copy selected files into <repo-dir>/.guidelines/
        --link  reference this checkout by absolute path (local machine only)
      Available packs: $(available_packs)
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

is_owned_retired_skill() {  # <skill-name> <skill-dir>
  local name="$1" dir="$2" md="$2/SKILL.md"
  [ -d "$dir" ] && [ ! -L "$dir" ] && [ -f "$md" ] || return 1
  grep -Fxq "name: $name" "$md" || return 1
  case "$name" in
    blast-radius) grep -Fxq "## Proof ladder" "$md" ;;
    interrogate)  grep -Fq "cursor/plugins" "$md" && grep -Fq "blast-radius" "$md" ;;
    *) return 1 ;;
  esac
}

retire_old_skills() {  # <dest-dir> <backup-dir>
  local dest="$1" backup_dir="$2" old target
  for old in "${RETIRED_SKILLS[@]+"${RETIRED_SKILLS[@]}"}"; do
    target="$dest/$old"
    if [ -e "$target" ] || [ -L "$target" ]; then
      if is_owned_retired_skill "$old" "$target"; then
        mkdir -p "$backup_dir"
        mv "$target" "$backup_dir/$old"
        echo "  retired $target -> $backup_dir/$old"
      else
        echo "  kept $target (does not match retired engineering-guidelines skill; remove manually if obsolete)"
      fi
    fi
  done
}

install_skills_into() {  # <label> <dest-dir> <backup-dir> <core-only:0|1>
  local label="$1" dest="$2" backup_dir="$3" core_only="$4" s
  echo "$label ($dest):"
  echo "  [core]"
  for s in "$GUIDELINES"/procedures/skills/core/*/; do
    install_skill_dir "${s%/}" "$dest" "$backup_dir"
  done
  if [ "$core_only" -eq 0 ]; then
    echo "  [auxiliary]"
    for s in "$GUIDELINES"/procedures/skills/auxiliary/*/; do
      install_skill_dir "${s%/}" "$dest" "$backup_dir"
    done
    retire_old_skills "$dest" "$backup_dir"
  fi
}

install_agent_file() {  # <src-md> <dest-dir> <backup-dir> <extra-frontmatter>
  local src="$1" dest_dir="$2" backup_dir="$3" extra="$4" name desc dest tmp
  name="$(basename "$src" .md)"
  desc="$(awk 'NR>1 && NF {p=1; printf "%s%s", (s?" ":""), $0; s=1; next} p {exit} END {print ""}' "$src" | tr '"\\' "'/")"
  dest="$dest_dir/$name.md"
  tmp="$dest.tmp.$$"
  mkdir -p "$dest_dir"
  _CLEANUP_PATHS+=("$tmp")
  printf -- '---\nname: %s\ndescription: "%s"\n%s\n---\n\n' "$name" "$desc" "$extra" > "$tmp"
  cat "$src" >> "$tmp"
  publish_path "$tmp" "$dest" "$backup_dir"
  echo "  installed $dest"
}

cmd_user() {
  local core_only=0 agents=0 claude=0 codex=0 opencode=0 pi=0 stamp a
  for a in "$@"; do
    case "$a" in
      -h|--help) usage; exit 0 ;;
      --core) core_only=1 ;;
      --agents) agents=1 ;;
      --claude) claude=1 ;;
      --codex) codex=1 ;;
      --opencode) opencode=1 ;;
      --pi) pi=1 ;;
      --all) agents=1; claude=1; codex=1; opencode=1; pi=1 ;;
      *) echo "unknown option: $a" >&2; usage >&2; exit 2 ;;
    esac
  done
  if [ $agents -eq 0 ] && [ $claude -eq 0 ] && [ $codex -eq 0 ] && [ $opencode -eq 0 ] && [ $pi -eq 0 ]; then
    agents=1
  fi
  stamp="$(date +%Y%m%d-%H%M%S)-$$"
  if [ $agents -eq 1 ] || [ $opencode -eq 1 ] || [ $pi -eq 1 ]; then
    install_skills_into "Shared agent skills" "$HOME/.agents/skills" "$HOME/.agents/skill-backups/$stamp" "$core_only"
  fi
  if [ $claude -eq 1 ]; then
    install_skills_into "Claude Code skills" "$HOME/.claude/skills" "$HOME/.claude/skill-backups/$stamp" "$core_only"
    echo "Claude Code agents ($HOME/.claude/agents):"
    install_agent_file "$GUIDELINES/procedures/agents/independent-reviewer.md" \
      "$HOME/.claude/agents" "$HOME/.claude/skill-backups/$stamp/agents" \
      "tools: Read, Grep, Glob, Bash"
  fi
  [ $codex -eq 1 ] && install_skills_into "Codex skills" "$HOME/.codex/skills" "$HOME/.codex/skill-backups/$stamp" "$core_only"
  if [ $opencode -eq 1 ]; then
    echo "OpenCode agents ($HOME/.config/opencode/agents):"
    install_agent_file "$GUIDELINES/procedures/agents/independent-reviewer.md" \
      "$HOME/.config/opencode/agents" "$HOME/.config/opencode/skill-backups/$stamp/agents" \
      $'mode: subagent\npermissions:\n  - action: edit\n    resource: "*"\n    effect: deny\n  - action: subagent\n    resource: "*"\n    effect: deny'
  fi
  if [ $pi -eq 1 ]; then
    echo "Pi agents ($HOME/.pi/agent/agents):"
    install_agent_file "$GUIDELINES/procedures/agents/independent-reviewer.md" \
      "$HOME/.pi/agent/agents" "$HOME/.pi/agent/skill-backups/$stamp/agents" \
      $'tools: read, grep, find, ls, bash\nacceptanceRole: read-only'
  fi
  if [ $agents -eq 1 ] && [ $claude -eq 0 ] && [ $codex -eq 0 ] && [ $opencode -eq 0 ] && [ $pi -eq 0 ]; then
    echo "Tip: pass --claude for ~/.claude (skills + reviewer agent), --codex for ~/.codex, --opencode for OpenCode, --pi for Pi, or --all."
  fi
}

target_path_for() {  # <desired-path>
  if [ -e "$1" ] || [ -L "$1" ]; then
    printf '%s.guidelines-template\n' "$1"
  else
    printf '%s\n' "$1"
  fi
}

render_template() {  # <template> <out-path> <project> <ref> <pack_list> <pack_imports>
  local tmpl="$1" out="$2" project="$3" ref="$4" pack_list="$5" pack_imports="$6" tmp line
  tmp="$out.tmp.$$"
  _CLEANUP_PATHS+=("$tmp")
  {
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in
        "{{PACK_LIST}}")    if [ -n "$pack_list" ]; then printf '%s' "$pack_list"; fi ;;
        "{{PACK_IMPORTS}}") if [ -n "$pack_imports" ]; then printf '%s' "$pack_imports"; fi ;;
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

copy_guidelines_tree() {  # <repo-dir> [packs...]
  local repo="$1"
  shift
  local dst="$repo/.guidelines" stage="$repo/.guidelines.tmp.$$" rev p
  if [ -e "$dst" ]; then
    if [ -L "$dst" ] || [ ! -d "$dst" ] || [ ! -f "$dst/VERSION" ] || ! grep -q '^source=' "$dst/VERSION"; then
      echo "error: existing $dst is not managed by engineering-guidelines (expected a directory with $dst/VERSION containing source=...); move or remove it before running install.sh project" >&2
      exit 1
    fi
  fi
  if [ -d "$dst/packs" ]; then
    local selected=" $* " old_file old_pack ref_file stranded=""
    for old_file in "$dst"/packs/*.md; do
      [ -e "$old_file" ] || continue
      old_pack="$(basename "$old_file" .md)"
      case "$selected" in *" $old_pack "*) continue ;; esac
      for ref_file in "$repo/AGENTS.md" "$repo/CLAUDE.md"; do
        if [ -f "$ref_file" ] && grep -Fq ".guidelines/packs/${old_pack}.md" "$ref_file"; then
          stranded+="  - $(basename "$ref_file") references .guidelines/packs/${old_pack}.md"$'\n'
        fi
      done
    done
    if [ -n "$stranded" ]; then
      printf 'error: removing pack(s) would break active references:\n%sRemove those references first or re-run including those pack(s).\n' "$stranded" >&2
      exit 1
    fi
  fi
  _CLEANUP_PATHS+=("$stage")
  mkdir -p "$stage/procedures/agents"
  cp "$GUIDELINES/core.md" "$stage/core.md"
  cp "$GUIDELINES/procedures/agents/independent-reviewer.md" "$stage/procedures/agents/independent-reviewer.md"
  if [ $# -gt 0 ]; then
    mkdir -p "$stage/packs"
    for p in "$@"; do cp "$GUIDELINES/packs/$p.md" "$stage/packs/$p.md"; done
  fi
  rev="$(git -C "$GUIDELINES" rev-parse --short HEAD 2>/dev/null || echo unknown)"
  if [ "$rev" != "unknown" ] && [ -n "$(git -C "$GUIDELINES" status --porcelain 2>/dev/null || true)" ]; then
    rev="${rev}-dirty"
  fi
  {
    printf 'source=%s\n' "$rev"
    printf 'packs=%s\n' "$*"
  } > "$stage/VERSION"
  publish_path "$stage" "$dst"
  echo "  copied selected guidelines into $dst"
}

cmd_project() {
  local mode="" seen_repo=0 repo="" raw_packs=()
  while [ $# -gt 0 ]; do
    case "$1" in
      -h|--help) usage; exit 0 ;;
      --copy) [ -n "$mode" ] && [ "$mode" != "copy" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="copy"; shift ;;
      --link) [ -n "$mode" ] && [ "$mode" != "link" ] && { echo "conflicting options: --copy and --link" >&2; exit 2; }; mode="link"; shift ;;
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
    [ -f "$GUIDELINES/packs/$p.md" ] || { echo "unknown pack: $p (available: $(available_packs))" >&2; exit 2; }
    case "$seen" in *" $p "*) continue ;; esac
    seen+="$p "; packs+=("$p")
    [ "$p" = "general" ] && has_general=1
    [ "$p" = "llm-training" ] && has_llm=1
    [ "$p" = "rl-training" ] && has_rl=1
  done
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
    copy_guidelines_tree "$repo" "${packs[@]+"${packs[@]}"}"
  elif [ -e "$repo/.guidelines" ] || [ -L "$repo/.guidelines" ]; then
    echo "  note: existing $repo/.guidelines is not referenced in --link mode (remove it if unused)"
  fi

  local imports="" list=""
  for p in "${packs[@]+"${packs[@]}"}"; do
    imports+="@$ref/packs/$p.md"$'\n'
    list+="- \`$ref/packs/$p.md\`"$'\n'
  done
  local agents_out claude_out
  agents_out="$(target_path_for "$repo/AGENTS.md")"
  claude_out="$(target_path_for "$repo/CLAUDE.md")"
  render_template "$GUIDELINES/templates/AGENTS.md.tmpl" "$agents_out" "$project" "$ref" "$list" "$imports"
  render_template "$GUIDELINES/templates/CLAUDE.md.tmpl" "$claude_out" "$project" "$ref" "$list" "$imports"
  if [ "$agents_out" != "$repo/AGENTS.md" ] || [ "$claude_out" != "$repo/CLAUDE.md" ]; then
    echo "Existing AGENTS.md or CLAUDE.md kept intact; merge the written *.guidelines-template file(s) as needed."
  else
    echo "Fill in the TODO sections in AGENTS.md (CLAUDE.md imports it automatically)."
  fi
  if [ "$mode" = "link" ]; then
    echo "Note: --link wrote local-machine paths; keep them local or re-run with --copy before committing."
  else
    echo "Commit the files you keep once ready."
  fi
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  user) shift; cmd_user "$@" ;;
  project) shift; cmd_project "$@" ;;
  *) usage >&2; exit 2 ;;
esac
