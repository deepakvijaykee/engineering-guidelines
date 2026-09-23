---
name: remedy-sweep
description: >
  Consent-gated batch application of [mechanical] remedies from a prior
  review/audit (discipline-review, debt-audit, test-suite-audit,
  architecture-audit, or a user-supplied findings list), under the coding
  protocol's atomic-verified-swept integration rules. Plans the batch, gets
  explicit consent, applies all-or-nothing edit batches with sentinel
  verification, runs the affected suites, classifies any failure to root
  cause (never auto-reverts to green), and reports a per-fix log with
  net-deletion accounting. [design] and [user] findings are listed and
  escalated, never touched.
  Triggers when: the user says "apply those findings/remedies", "fix the
  review findings", "sweep the mechanical fixes in".
  Do NOT trigger for: finding problems (use the review/audit skills),
  applying design-level restructurings (those get the normal plan/consult
  workflow), committing, or anything without an explicit findings list.
---

# Remedy Sweep

Read `../_shared/repo-review-core.md` FIRST (vocabulary, hard limits). This
is the ONE instrument that edits — and only inside the rails below. It
exists to make batch fix-application follow the protocol's integration rules
every time, not to add autonomy: brooks-lint's auto-fix pipeline was
REJECTED for this repo (fix-classification by tool instead of the discipline
gate; auto-revert-until-green; silent 3-retry retirement) — this skill is
the disciplined counterpart.

## Step 0 — Input and filter

Input: a findings list from a prior instrument run (or user-supplied), each
finding carrying its remedy-weight tag. Partition:
- `[mechanical]` → candidate batch.
- `[design]` → listed under "needs consult", untouched.
- `[user]` → listed under "needs the user", untouched.
A finding with no tag is triaged now (against the core's definitions); when
in doubt it is NOT mechanical. Every candidate's remedy is re-checked
through the discipline gate before queueing — a finding's validity does not
validate its proposed fix; a remedy that adds a guard/probe/sentinel where
restructuring is the principled form is re-tagged `[design]`.

## Step 1 — Batch plan and consent

Present the batch plan: per fix — file(s), the concrete edit, what it
DELETES, which tests cover it; plus the affected-suite set that will run
after application, and anything deliberately left out (with its tag). Then
WAIT for explicit consent. No consent, no edits. Consent covers exactly the
presented batch — new discoveries mid-sweep go to a new batch plan, never
silently appended.

## Step 2 — Apply, atomically and verified

Per the protocol's integration rule:
- Multi-site edits are all-or-nothing: re-grep every anchor from the CURRENT
  file before editing; a failed anchor aborts the WHOLE batch (report,
  re-plan); recovery re-runs the complete batch, never a follow-up carrying
  half the edits.
- After writing, sentinel-verify EVERY edit (re-read it present in the
  artifact, whitespace-tolerant). An edit is DONE only when re-read present
  — never when issued.
- Renames/deletes sweep with `rg --no-ignore` (the gitignored local test
  trees are exactly where sweeps miss).

## Step 3 — Verify behavior, classify failures

Run the affected suites (named in the batch plan; the complete gate when the
batch crossed subsystems). On ANY failure:
- CLASSIFY to root cause per the campaign's authority-and-discovery rule —
  the new edit, a stale test, a golden that encoded a bug, the plan, or the
  oracle's expected values. No artifact wins by default, and the fix goes to
  the artifact that is actually wrong — NEVER weaken a test, widen a
  tolerance, or auto-revert just to get green.
- A clear oracle/test defect: fix it, document the finding in the report
  (and progress log).
- An edit-caused failure: fix forward when the cause is understood; if the
  remedy itself was wrong, remove that fix from the batch result and re-tag
  the finding `[design]` with what was learned.
- Three failed attempts on the same fix: STOP that fix and escalate to the
  user with the evidence — never silently retire it.

## Step 4 — Report

Per-fix log: finding → edit applied (file:line) → verification (sentinel +
which suite passed) → outcome (`applied` / `re-tagged [design]` /
`escalated`). Then net-deletion accounting for the batch (added vs deleted —
an all-adding sweep is the accretion signature and says so), the suites run
with their counts, the untouched `[design]`/`[user]` lists, and the
trajectory line for the findings that remain open. A progress-log entry is
drafted when the batch was substantive. This skill never commits, never
starts runs, and leaves anything non-mechanical exactly where it found it.
