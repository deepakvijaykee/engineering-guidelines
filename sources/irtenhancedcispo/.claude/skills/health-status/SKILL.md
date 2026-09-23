---
name: health-status
description: >
  One-pass repo status dashboard with EXACT counts, no scores: gate states
  vs expected baselines (unit / integration+math / tests / simulate checks /
  smoke), campaign stage + mid-batch flags, uncommitted-work inventory,
  roadmap open items, register sizes, and doc-drift quick checks. The
  "where do we stand?" instrument — it reads and reports; it runs nothing
  heavy without asking.
  Triggers when: the user asks "where are we" / "what's the state of the
  repo" / "are we ready to start the next stage" / "status before
  experiments"; at session starts after long gaps; before/after Codex
  checkpoints.
  Do NOT trigger for: finding bugs (reviews/audits), running the gates
  (ask first), or method/results questions.
---

# Health Status

Read `../_shared/repo-review-core.md` for vocabulary and hard limits.
Justifying precedent: the gate-coverage failure — a partial test subset ran
for weeks as "the gate" while hundreds of tests sat uncollected and files
rotted (the progress log carries the record). A health pass exists so every
dimension gets LOOKED AT, with exact numbers; no dimension is averaged into
a feel-good composite. NO 0–100 score, ever.

## Dimensions (all reported, exact cells, one top item each)

1. **Gates vs baseline** — the latest RECORDED run of each gate (progress
   log / session evidence) vs the expected set: unit, integration+math,
   `tests/`, simulate (scenarios AND numerical checks), smoke. Cells carry
   counts + the date/commit of the run. A gate not run since the last
   code-touching change is reported as STALE, not assumed green. Offer
   (don't start) the runs that would refresh stale cells.
2. **Campaign / pass state** — active plan, current stage, mid-batch flags
   (e.g. a written module whose companion edit hasn't landed → tree does not
   import cleanly), next named step, pending review checkpoints.
3. **Working-tree inventory** — tracked modifications (count + files),
   relevant untracked additions, branch vs base commit; anything
   uncommitted that the user would regret losing is named.
4. **Roadmap & registers** — open roadmap items by pass; do-not-re-raise
   register size; deferred items whose re-open trigger may have fired
   (evidence-gated entries name their evidence — report when it exists).
5. **Doc drift quick checks** — cheap greps for known staleness classes:
   contract sentences the active plan supersedes (e.g. a stance the plan
   overrules that must be rewritten in its named stage), counts in docs that
   no longer match (test totals, scenario counts), TODO/FIXME clusters in
   touched areas.
6. **Artifacts** — calibration artifacts' generation provenance vs what the
   current code requires of them (fields/format the loaders demand;
   regeneration caveats the progress log records), goldens' manifest
   commits.

## Output

A table: Dimension | State (exact cells) | Top item (one line or "clean").
Then at most THREE recommended next actions, ordered by mission impact, each
naming its owner instrument (a gate run, a review skill, a stage step, a
user decision). Close with the trajectory line ONLY if findings above NIT
were surfaced (this instrument usually reports state, not findings).
It reads; it does not edit, run heavy gates unprompted, or start anything.
