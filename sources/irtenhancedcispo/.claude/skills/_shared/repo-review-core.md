# Repo review core — shared by all discipline instruments

Shared framework for the six repo-local review/audit skills
(`discipline-review`, `architecture-audit`, `debt-audit`, `test-suite-audit`,
`health-status`, `remedy-sweep`). This file is the ONE definition site for
what they share; each SKILL.md carries only its own walk. None of these
skills is a rule source — the canonical rules live in the authorities below,
and on any conflict the authorities win.

## Authorities and precedence

1. `docs/coding_protocol/coding_protocol.md` — THE rule authority
   (Code discipline, Anti-patterns, Rigor rules, the Generated-code
   self-review checklist, Principled-solution defaults, Complexity
   threshold).
2. The active task plan — the campaign/pass document the progress log
   (`docs/coding_protocol/refactor_progress_log.md`) names as current:
   fix-block contracts, adjudications, deliberate-changes list.
3. `docs/ddp_contract.md` — distributed timeline, rank gating, INV-1..9,
   frozen stack, long-run operations.
4. `CLAUDE.md` — repo principles (research code; correct, stable, readable;
   no enterprise ceremony).
5. Feedback memos (`docs/coding_protocol/feedback/`) — rule-by-rule history.

Method-bearing scope (M1–M5, baselines, curriculum, replay, calibration,
estimation): `docs/overview-off-policy.pdf` is the spec of record with
`docs/m1_m5_principled_formulation.md` as the implementation guide (carries
the errata). Method doubts are NEVER adjudicated by a review instrument —
they go to the user (method author) with evidence and options.

## Do-not-re-raise

The LIVE registers are binding on every instrument and are read — never
copied — from their owners: the active plan's cross-check / false-positive
register and adjudicated dispositions; the roadmap's refuted/closed items;
the progress log's watch-list and deviation records. Read them for the
touched area before reporting. Typical entry CLASSES (the registers carry
the current instances): functions adjudicated to stay inline despite size;
locked dispatch/serialization designs; documented byte-duplications with a
recorded why-no-extraction; sanctioned test seams; experiment-axis config
knobs legitimately at defaults; deliberately long oracles. Re-raising a
registered item is itself a review defect.

## Review posture

- A threshold crossing is a hint, not a verdict — check intent and blast
  radius before flagging.
- When two principles pull in different directions, state the tradeoff
  instead of pretending there is no tension.
- Weigh every finding by IMPLEMENTATION IMPACT on the mission: long, large
  single-GPU and DDP paper runs that must not crash, hang, or silently
  corrupt — numbers a paper can trust. Findings below that bar are residue;
  say so rather than padding the list.
- Anti-anchoring: complete the FULL scan and list every candidate finding
  BEFORE assigning severities or filtering — scoring while scanning anchors
  the review on early findings and starves the later checks.
- Apply the protocol's refinement filter to the instrument's own findings
  before reporting: REAL / HYPOTHETICAL (name the upstream invariant that
  already holds) / OVER-ENGINEERED (give the simpler form).
- Never primed: a clean verdict is arrived at naturally, stated only when
  true.

## Severity and remedy weight

Severity: CRIT / HIGH / MED / LOW / NIT — the Codex vocabulary; the clean
threshold everywhere is "nothing above residue" (no CRIT/HIGH/MED), never a
score. No instrument computes a composite score; exact counts only.

Remedy-weight tag per finding, driving escalation:
- `[mechanical]` — applies through the normal edit workflow (and is the only
  class `remedy-sweep` may touch).
- `[design]` — needs a design decision; consult before coding.
- `[user]` — method-bearing or contract-changing; goes to the user with
  evidence and options, never self-adjudicated.

## Finding format (Iron Law)

Every finding, in every instrument:

```
**[Check/Area] — short title (SEVERITY) [mechanical|design|user]**
Symptom: exactly what was observed, file:line.
Source: <protocol section / plan fix-block / ddp_contract invariant /
        feedback memo / method spec> (book citation optional, second).
Consequence: in mission terms — what corrupts, hangs, drifts, or stops
        being trustworthy on a long run or in a paper number.
Remedy: the concrete restructuring (not "refactor") — and what it DELETES.
```

A finding without a concrete consequence and remedy is noise — drop it.

## Scope ladder

Explicitly named files/areas > the working diff (`git status --porcelain` +
`git diff` + named new untracked files) > the campaign diff vs the campaign
base commit (checkpoint reviews) > the whole tree (audits). Always state the
resolved scope in one line at the top of the report. A caller may name
checks/areas to EMPHASIZE (extra depth); emphasis never skips the rest of an
instrument's fixed walk.

## Report close

End every report with the trajectory line for the progress log's
round-over-round record: `Counts: <n>C/<n>H/<n>M/<n>L/<n>NIT — scope:
<scope>`. Dispositions, deferrals, and suppressions are recorded in the
plan / progress log / roadmap — never in instrument-owned state files.

## Hard limits

Review and audit instruments never edit files (`remedy-sweep` alone applies
edits, only `[mechanical]` findings, only after explicit per-batch consent,
under the protocol's atomic-verified-swept rules). No instrument commits,
starts training runs, weakens a test to pass, or auto-reverts to green —
gate failures are classified to root cause (new code / plan / stale test /
golden / oracle) per the campaign's authority-and-discovery rule.
