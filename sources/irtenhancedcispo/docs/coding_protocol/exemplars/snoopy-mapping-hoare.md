# DDP Collective-Gating Fix in Collapse Prevention

## Context

An external audit flagged a DDP correctness issue: `compute_ceiling` early-returns on
empty local accumulator *before* the cross-rank all-gather, which can deadlock on
resume-at-warmup-boundary in DDP. I audited the adjacent subsystems (three parallel
Explore passes across DDP/checkpoint, curriculum/sampling, and estimation/rewards)
and verified each agent finding against the actual code. Most agent findings are
false positives — they disappear when you read the surrounding code. Two concrete
bugs remain, both the *same* anti-pattern: a DDP collective guarded by a rank-local
condition.

The agents' other claims that I checked and dismissed (documented here so we don't
re-audit them):

- "set_irt_trainer overwrites restored state" — order is correct
  (`scripts/train.py:949` runs before `restore_irt_from_checkpoint` at line 978; the
  fresh write gets overwritten by `load_checkpoint` before it matters).
- "Missing barrier after irt_state.pt write" — barrier exists at
  `curriculum_trainer.py:795`.
- "Kappa not validated on resume" — validated and migrated at `trainer.py:1096-1109`
  (`_verify_buffer_identity()` + `kappa_scale` migration).
- "Propensity store leak on iter restart" — `__iter__` clears store and resets
  `_next_chunk_id` at line `curriculum.py:2187-2188`; collisions are impossible.
- "Callback ordering ability→items uses stale ability" — both run inside a single
  `if is_main_rank:` block so item refit sees the rank-0 in-process update
  (`callbacks.py:568-574`); non-main ranks get everything via one broadcast at
  line 591. No race.
- "Shrinkage state DDP divergence" — each rank maintains a local EMA; within a
  prompt-group (which lives on one rank under TRL's `BatchSamplerShard`) alpha is
  consistent. Cross-rank drift is bounded and does not affect within-group
  advantages. Adding an all-reduce would be over-engineering for research code.
- "Buffer ordering bias" — `_verify_buffer_identity` at `trainer.py:1094` already
  enforces the invariant and there's a regression test at
  `scripts/test_buffer_ordering_bias.py`.
- "Curriculum resume is approximate" — by design, documented at
  `scripts/train.py:1087-1101`. Exact-replay would require sampler RNG + cursor
  checkpointing; out of scope for research resume.

## Confirmed Issues

### 1. `compute_ceiling` early-return gates a collective on local state (HIGH, DDP hang)

**Location:** `irt_grpo/collapse_prevention.py:297-349`

**Trace:** DDP resume. `_restore_collapse_prevention_state` at
`curriculum_trainer.py:734-735` clears non-main ranks' `gap_accumulator = []` by
design (only rank 0 keeps the aggregated prefix). If resume lands at or past the
warmup boundary with no intervening local accumulation, the next `_compute_loss`
takes the `else` branch at `curriculum_trainer.py:650` and calls `compute_ceiling`.
Non-main ranks hit `if len(state.gap_accumulator) == 0: return` at line 312 and
skip the subsequent `accelerator.gather` at line 324/330. Rank 0 holds the full
restored prefix and enters the collective alone → NCCL blocks indefinitely.

### 2. `gather_gap_accumulator` has the identical anti-pattern (HIGH, save-time hang)

**Location:** `irt_grpo/collapse_prevention.py:352-386`

**Trace:** Save-time helper. Line 370-371: `if len(state.gap_accumulator) == 0:
return state.gap_accumulator`. If one rank's local accumulator happens to be
empty while others are not (e.g., a step where its micro-batch produced no valid
completion-mask tokens), that rank returns early while the others call gather.
Same NCCL blocking behavior as #1.

### 3. Save-time aggregation block is duplicated (MEDIUM, drift risk)

**Locations:** `irt_grpo/curriculum_trainer.py:764-782` and
`scripts/train.py:1114-1133`.

Two nearly-identical blocks wrap `gather_gap_accumulator` + write back the
aggregated list + set the `accumulator_aggregated` flag. Any fix to the first
site silently leaves the second stale. This is not a correctness bug today but
is fragile enough to merit extraction — especially since we're touching the
collapse-prevention collectives in this change.

## Design Principle

**DDP collectives must not be gated by rank-local conditions.** The fix applies
consistently to both call sites:

- *Every rank* participates in the collective unconditionally when running under
  DDP (`accelerator.num_processes > 1`).
- Empty-input handling is derived from the *gathered* counts (consensus), not
  from local length.
- A rank with zero local samples participates by sending a zero-count (or an
  all-NaN padding row) and reading the global result. Disabling only happens when
  the global total is zero — a state all ranks agree on by construction.

This is the principled fix: not a workaround, not a band-aid, just removing the
incorrect local guard and pushing the empty check to after the consensus gather.

## Plan

### File 1: `irt_grpo/collapse_prevention.py`

**`compute_ceiling` (lines 297-349):** Move the `state._ceiling_attempted = True`
statement to the top (it's still correct — attempted always, independent of
outcome). Delete the local-empty early return at lines 312-316. In the DDP
branch, all ranks gather the count tensor first; if `max_count == 0` all ranks
uniformly disable and return; otherwise all ranks participate in the NaN-padded
value gather, with empty-local ranks sending all-NaN padding. Preserve the
single-GPU fast path (unchanged behavior). Add a short comment citing the
restore-time accumulator clearing at `curriculum_trainer.py:734` as the reason
the collective must tolerate empty-local ranks.

**`gather_gap_accumulator` (lines 352-386):** Delete the local-empty early return
at lines 370-371. All ranks gather counts; if `max_count == 0` return empty
without further collectives (safe — all ranks agree). Otherwise all ranks
participate in the NaN-padded value gather, empty-local ranks sending all-NaN.

### File 2: `irt_grpo/curriculum_trainer.py`

Replace the `gather_gap_accumulator(...)` call-site guard at lines 767-772 with
an unconditional call (the helper now handles the empty case internally). The
existing outer guards (`use_collapse_prevention`, `not active`,
`not _ceiling_attempted`) stay — they are rank-consistent configuration, not
rank-local data state, so they do not gate a collective on local data.

Extract the save-time aggregation block (lines 764-781 in `_save_checkpoint`)
into a small private method `_prepare_collapse_state_for_save(self)` on
`CurriculumGRPOTrainer` that: (a) runs the unconditional gather on all ranks
when in DDP, (b) returns the aggregated list (or None if not applicable), (c)
lets the caller write it into `cp_state` + set the `accumulator_aggregated`
flag. This is a pure refactor — same behavior post-fix-1 — but removes the
duplicated block at `scripts/train.py:1114-1132`.

### File 3: `scripts/train.py`

Replace the duplicated aggregation block at lines 1114-1132 with a call to the
new `trainer._prepare_collapse_state_for_save()` helper. Same behavior, one
source of truth.

### File 4: regression test

Add a new test to `scripts/simulate_all_paths.py` (the existing DDP harness — 2
procs over Gloo per `MEMORY.md`): drive `compute_ceiling` with one rank's
accumulator pre-populated and the other's emptied, then call `compute_ceiling`
on both ranks concurrently. Assert: both ranks return with the same
`gap_ceiling`, both set `active = True`, neither hangs. Drive the same scenario
through `gather_gap_accumulator`. Also add a scenario where *both* ranks have
empty accumulators (global empty) to exercise the consensus-disable path.

## Critical Files

- `irt_grpo/collapse_prevention.py:297-386` — the two functions
- `irt_grpo/curriculum_trainer.py:764-782` — save-site caller
- `scripts/train.py:1114-1133` — duplicate save-site caller
- `scripts/simulate_all_paths.py` — DDP harness for the new test

## Verification

1. `pytest misc/tests/` — existing suite (491 tests per MEMORY.md) must still pass.
2. Run new DDP test in `simulate_all_paths.py` (2 procs over Gloo, 1 GPU ok).
3. Manual smoke: one rank with samples + one rank empty → both agree on ceiling.
4. Manual smoke: both ranks empty → both disable uniformly, no hang.
5. Manual smoke: save-time one-rank-empty scenario exercising
   `gather_gap_accumulator` → no hang.

## Out of Scope

- Agent-suggested "improvements" that are actually over-engineering: shrinkage
  all-reduce, embedding refresh locks, callback broadcast insertion, buffer
  reordering, curriculum RNG checkpointing, asserts for invariants (user has an
  explicit memory: no asserts).
- Paper-level improvements the external audit raised (testlet response theory,
  A/D-optimal MIRT selection, CAT-style exposure control). These reshape the
  paper's claims; they are not stability fixes.
- Private-attribute coupling across modules. Real code smell but touching it
  cascades across the codebase and is not load-bearing for stability.

## Implementation Notes (from user review)

- Keep `state._ceiling_attempted = True` at the top of `compute_ceiling` —
  global-empty should be a uniform one-time disable, not repeated retries.
- Keep the *outer* guards in the save path (`use_collapse_prevention`,
  `not active`, `not _ceiling_attempted`) — those are rank-consistent config/
  state guards. Only the *inner* `len(gap_accumulator) > 0` guard is the bug.
- Update the docstring in `gather_gap_accumulator` — after the fix, "empty
  accumulator returns local list unchanged" no longer applies to the DDP path;
  empty-local ranks still participate.

## Estimated Impact

~30 lines changed across 3 source files + 1 new test (~40 lines). No config
changes, no API changes, no behavior changes in the happy path. Only the DDP
edge cases change — from hang to correct operation.
