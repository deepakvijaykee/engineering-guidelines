#!/usr/bin/env bash
# PreToolUse gate for Codex launches (Bash matcher). ONE governance point for
# EVERY `codex exec`, so a launch either MEETS the checklist or is BLOCKED — no
# per-launch human approval needed (auto-ALLOW on pass, auto-DENY+reason on fail).
# This is how "ensure the protocol is followed" and "don't ask me every time"
# coexist: the hook enforces every mechanically-checkable rule, for all modes.
#
#   Shared (all modes): the prompt must come from a FILE (.txt/.md), never a
#     condensed inline string; and no network-full-access (least privilege).
#   EXECUTE  (--sandbox workspace-write): the prompt must be the durable
#     implementation template FAITHFULLY — every FIXED segment of
#     codex_implementation_prompt.md (the text between its ⟨FILL-IN⟩ markers)
#     present VERBATIM (fills/additions between segments are fine); an edited,
#     dropped, or condensed fixed segment is a DEVIATION that is DENIED unless the
#     prompt carries a `DEVIATIONS:` block naming it. PLUS a FRESH base snapshot.
#   READ-ONLY (-s / --sandbox read-only): prompt is the full consult/review
#     skeleton — a no-edit instruction + an independent-re-derivation instruction
#     + a severity-ranked-findings ask — so a condensed/primed prompt is rejected.
#   On pass the prompt PATH (and any declared deviations) are surfaced.
payload="$(cat)"
cmd="$(printf '%s' "$payload" | jq -r '.tool_input.command // ""' 2>/dev/null || true)"

# Fire only when `codex exec` is actually INVOKED (command position: start of a
# line, after a separator &&/;/|, or as a path) — not when it merely appears
# inside a quoted argument (echo/grep/jq test harnesses, log greps).
if ! printf '%s\n' "$cmd" | grep -Eq '(^[[:space:]]*|(&&|[;|])[[:space:]]*|/)codex exec([[:space:]]|$)'; then
  exit 0
fi

emit_context() { jq -n --arg c "$1" '{hookSpecificOutput:{hookEventName:"PreToolUse",additionalContext:$c}}' 2>/dev/null || true; }
deny()         { jq -n --arg r "$1" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"deny",permissionDecisionReason:$r}}' 2>/dev/null || true; }

fails=""
deviation_note=""

# ---- Shared: prompt loaded from a FILE (.txt/.md), never a condensed inline --
pf="$(printf '%s' "$cmd" | grep -oE '<[[:space:]]*[^ ]+\.(txt|md)' | head -1 | sed -E 's/^<[[:space:]]*//')"
if [ -z "$pf" ] || [ ! -f "$pf" ]; then
  fails="$fails"$'\n'"- prompt not loaded from a file (expected '< /path/to/prompt.{txt,md}') — a condensed inline prompt is never allowed"
fi

# ---- Shared: least-privilege sandbox ----------------------------------------
if printf '%s\n' "$cmd" | grep -q 'network-full-access'; then
  fails="$fails"$'\n'"- command requests network-full-access (drop it unless the task truly needs network)"
fi

# ---- Mode-specific ----------------------------------------------------------
if printf '%s\n' "$cmd" | grep -q 'workspace-write'; then
  mode="EXECUTE"
  tmpl="docs/coding_protocol/codex_implementation_prompt.md"
  if [ -n "$pf" ] && [ -f "$pf" ]; then
    if [ ! -f "$tmpl" ]; then
      fails="$fails"$'\n'"- cannot verify template fidelity: $tmpl not found (the durable implementation template must exist)"
    else
      # FIDELITY: every fixed segment of the template's PROMPT body must appear
      # verbatim (whitespace-normalized) in the prompt; else it must be DECLARED.
      fid="$(python3 .claude/hooks/_template_fidelity.py "$pf" "$tmpl" 2>/dev/null || echo ERROR)"
      tag="$(printf '%s\n' "$fid" | head -1)"
      sigs="$(printf '%s\n' "$fid" | sed '1d')"
      case "$tag" in
        VERBATIM) : ;;
        MISSING_DECLARED)
          deviation_note=" · ⚠ template DEVIATIONS declared — VERIFY the DEVIATIONS: block honestly names every change; altered fixed segment(s):"$'\n'"$sigs" ;;
        MISSING_UNDECLARED)
          fails="$fails"$'\n'"- prompt DEVIATES from the durable template (edited / dropped / condensed FIXED text) with NO 'DEVIATIONS:' block. Restore the segment(s) verbatim, OR add a 'DEVIATIONS:' block naming each change + why. Altered/missing fixed segment(s):"$'\n'"$sigs" ;;
        *)
          fails="$fails"$'\n'"- template-fidelity check could not run (python/parse error); cannot verify the prompt is the durable template" ;;
      esac
    fi
  fi
  stamp=".git/codex_base_snapshot.stamp"
  if [ ! -f "$stamp" ]; then
    fails="$fails"$'\n'"- no base snapshot (run .claude/hooks/codex_snapshot_base.sh before launching)"
  elif [ -n "$(find irt_grpo scripts misc/tests -name '*.py' -newer "$stamp" 2>/dev/null | head -1)" ]; then
    fails="$fails"$'\n'"- base snapshot is STALE: source changed after the snapshot (re-run .claude/hooks/codex_snapshot_base.sh)"
  fi
  note="After it returns, the acceptance gate runs HERE: verify every line + discipline-review 8-walk + host simulate 154/154 + Codex #2."
elif printf '%s\n' "$cmd" | grep -qE '(^|[[:space:]])(-s|--sandbox)[[:space:]]+read-only|read-only'; then
  mode="READ-ONLY"
  if [ -n "$pf" ] && [ -f "$pf" ]; then
    grep -qiE 'do NOT modify|read-only|static review' "$pf" || fails="$fails"$'\n'"- read-only prompt missing the no-edit instruction (consult/review skeleton opens with 'do NOT modify any tracked files')"
    grep -qiE 'independent|re-derive' "$pf" || fails="$fails"$'\n'"- read-only prompt missing the independent-re-derivation instruction (must ask Codex to re-derive callers/byte-identity itself, never primed to agree)"
    grep -qiE 'CRIT|CRITICAL|severity' "$pf" || fails="$fails"$'\n'"- read-only prompt missing the severity-ranked-findings ask (condensed? extract codex1_neutral_prompt.md or the review skeleton verbatim)"
  fi
  note="NEUTRAL (consult) or ADVERSARIAL (review), never primed to agree. After it returns: I VERIFY its findings myself — Codex validates, it does not get the final say."
else
  mode="codex exec (mode not detected from --sandbox flags)"
  note="Confirm the intended mode — EXECUTE (workspace-write) or READ-ONLY (read-only) — and that the shared checks above fit it."
fi

if [ -n "$fails" ]; then
  deny "Codex $mode pre-launch checklist FAILED — fix these, then re-launch:$fails"
else
  emit_context "Codex $mode pre-launch checklist PASSED — launching prompt: ${pf:-<none>}. $note$deviation_note"
fi
exit 0
