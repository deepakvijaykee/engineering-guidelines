# IRT-GRPO Third Review Pass — Five Localized Fixes (2026-04-24)

## Context

A third external review pass flagged four "Highest Risk" items and six "Code
Smells". After verifying each claim against the code, five are real and
cheap; the rest are either not reachable, stylistic, or deeper design
questions that belong in the existing phase-state refactor rather than this
pass.

This is a *correctness + deployment-safety* pass. It is not a refactor.
Every fix is localized to one file, touches ≤ 10 lines, and does not change
any abstraction.

## Accepted fixes

| # | File | LOC | Concern |
|---|------|-----|---------|
| 1 | `irt_grpo/checkpointing.py` | –3 | `_serialize_buffer` drops pending-only responses on pre-commit checkpoint |
| 2 | `scripts/build_response_matrix.py` | +4 | Empty matrix after filtering → div-by-zero at sparsity compute |
| 3 | `irt_grpo/curriculum.py` | +4 | Bernoulli-path exploration propensity ignores seen-item exclusion (biased IPW) |
| 4 | `requirements.txt` | ±1 | `trl>=0.29.0` with no upper pin — curriculum_trainer overrides TRL-private methods |
| 5 | `scripts/fit_irt.py` | ±3 | `filter_response_matrix` swallows `ValueError` and returns unfiltered data (silent experiment contamination) |

**Out of scope** (stated so we don't silently drop them):

- `SkillTargetedSampler.sample(n=0)` div-by-zero — not reachable under current
  call graph (`n = generation_batch_size / world_size` is structurally ≥1).
  Low-priority API invariant; belongs in config validation, not a defensive
  guard at the division site.
- `diagnostics.compute_model_hash` hashing only first 100 values per param —
  real concern, but the principled fix is a different primitive (full-parameter
  scalar fingerprint + allreduce), not "hash more". Defer until we have
  evidence of rank divergence slipping past the current check.
- Broad `except Exception` wrappers in `fit_irt.py` diagnostics — deliberate
  for optional diagnostics on partially-supported datasets; no demonstrated
  mis-fire.
- `_sample_hard_targeted` all-exclude `-inf` softmax — not reachable under
  the current `sample()` gate at curriculum.py:1628. Adding a guard is
  hypothetical.
- Plain `GRPOTrainer` silent inactivity of IRT shaping — documentation
  concern, addressed at `trainer.py:73`. A runtime guard would require
  probing TRL internals (same coupling Fix 4 addresses).
- "Maintainability hotspots" (large state machines in CurriculumSampler,
  IRTUpdateCallback, etc.) — already in flight under the phase-state
  ownership refactor; tracked in `project_phase_state_refactor_plan.md`.

---

## Fix 1 — `_serialize_buffer` must not drop pending-only buffers

**File:** `irt_grpo/checkpointing.py` (line 72–82)

**Problem.** `_serialize_buffer` returns `None` when the committed buffer is
empty:

```python
def _serialize_buffer(buffer: ResponseBuffer) -> Optional[Dict]:
    if buffer.size == 0:
        return None
    return buffer.state_dict()
```

But `ResponseBuffer.state_dict()` (estimation.py:522) serializes *both*
committed and pending, using `pending_count` as the authoritative presence
signal (per `feedback_persisted_state_verbatim.md`). When a checkpoint is
saved after `stage_responses()` but before the first `update_ability()`
commit, `buffer.size == 0` but `_pending_count > 0`. `_serialize_buffer`
drops the whole thing, and pending responses are silently lost on resume.

**Fix.** Delegate to `state_dict()` unconditionally:

```python
def _serialize_buffer(buffer: ResponseBuffer) -> Dict:
    """Serialize response buffer contents (committed + pending) for checkpointing.

    Delegates to ResponseBuffer.state_dict(). The load side treats
    pending_count as the authoritative presence signal, so an empty
    committed buffer with empty pending round-trips as a valid
    schema-only state dict.
    """
    return buffer.state_dict()
```

**Backward compatibility** (all four load-side cases verified):
1. OLD ckpt, buffer saved as `None` → `checkpointing.py:643` / `:785` already
   handle `buf_data is None` (skip restore or `clear()`). Unchanged.
2. OLD ckpt, non-empty buffer → `load_state_dict_` runs normal-path. Unchanged.
3. NEW ckpt, empty committed + empty pending → `{"size": 0, "pending_count": 0, ...}`;
   `load_state_dict_` (estimation.py:578) hits the `n == 0` branch and calls
   `clear()` + `_restore_pending` (no-op). Semantically equivalent to
   legacy `None`.
4. NEW ckpt, empty committed + non-empty pending → same `n == 0` branch;
   `_restore_pending` restores pending tensors from the state dict. This is
   the bug the fix targets.

The return type tightens from `Optional[Dict]` to `Dict` (always a dict).
Update the annotation to match.

**Risk.** None observable. The load side already handles the new "schema-only"
state shape via the existing `n == 0` branch.

---

## Fix 2 — Fail closed when filtering drops all respondents

**File:** `scripts/build_response_matrix.py` (after line 377, before line 379)

**Problem.** After `min_completeness` filtering (line 360–377), `matrix` can
become `(0, num_items)` if the threshold is too strict. Execution continues
to line 398–400:

```python
valid_responses = np.sum(~np.isnan(matrix))     # 0
total_cells = matrix.size                        # 0 (empty)
sparsity = 1.0 - (valid_responses / total_cells) # 0/0 → RuntimeWarning + nan
```

Downstream logging then reports `sparsity=nan` and `Valid responses: 0`,
which is a confusing way for an offline calibration script to tell the user
their filter is too strict.

**Fix.** Add an explicit post-filter guard that matches the style of the
existing guards at lines 333–337:

```python
    # Filter incomplete respondents
    if min_completeness > 0:
        ...
        if n_dropped > 0:
            ...
            matrix = matrix[keep_mask]
            respondent_ids = [rid for rid, keep in zip(respondent_ids, keep_mask) if keep]
            num_respondents = len(respondent_ids)

    if num_respondents == 0:
        raise ValueError(
            f"All respondents dropped after completeness filtering "
            f"(threshold={min_completeness}). Lower min_completeness or supply more data."
        )
```

**Risk.** Calibration scripts fail fast instead of silently producing garbage.
The error is actionable (names the relevant parameter).

---

## Fix 3 — Bernoulli exploration propensity must match actual support

**File:** `irt_grpo/curriculum.py` — `_sample_with_bernoulli_exploration`
(around line 1096–1137)

**Problem.** The small-batch Bernoulli path computes

```python
uniform_prob = 1.0 / num_items   # line 1097
```

once, before the per-draw loop. Inside the loop (lines 1106–1124), an
"explore" draw samples uniformly from `valid_items` (non-excluded) when
`exclude_mask is not None` and `len(valid_items) > 0`. But `slot_probs`
still records `eps * uniform_prob + ...`, using `1/num_items` for a sample
that was actually drawn with probability `1/len(valid_items)`. The mixture
propensity is then off by `len(valid_items) / num_items`, biasing IPW
corrections downstream.

The three-way-split path (the main codepath for larger `n`) already handles
this correctly via `_uniform_over_valid` (curriculum.py:1985). Only the
Bernoulli small-batch fallback has the bug.

**Fix.** Compute the exploration uniform probability from the actual
support used for that draw:

```python
    # inside the for _ in range(n): loop, explore branch
    if rand_val < self.exploration_ratio:
        if exclude_mask is not None:
            valid_items = torch.where(~exclude_mask)[0]
            if len(valid_items) > 0:
                ...
                sample = valid_items[rand_idx]
                explore_prob = 1.0 / len(valid_items)
            else:
                sample = torch.randint(0, num_items, (1,), ...)
                explore_prob = 1.0 / num_items
        else:
            sample = torch.randint(0, num_items, (1,), ...)
            explore_prob = 1.0 / num_items
        samples.append(sample)
        slot_probs.append(eps * explore_prob + (1 - eps) * probs[sample.item()].item())
        ...
```

The curriculum branch (`else:` at line 1126) keeps `uniform_prob` as the
mixture's exploration component — that is still `1/num_items` because the
curriculum draw is over all items via `probs_for_sampling` (which carries
its own exclusion semantics upstream of this function via `get_sampling_probs`).

Remove the pre-loop `uniform_prob = 1.0 / num_items` if it becomes unused;
otherwise keep it for the curriculum branch with a one-line comment that it
applies to the curriculum-path component only.

**Risk.** Changes numerical output of `slot_probs` on a narrow code path
(exclusion + Bernoulli fallback). IPW weights downstream become more
accurate; mean IPW shift is `len(valid_items) / num_items` which is ≤ 1, so
no explosion. Check any `test_*` covering this path; if none exists, the
change is covered by the three-way-split parity test that already runs on
the main path.

---

## Fix 4 — Pin TRL to a tested range

**File:** `requirements.txt` (line 4)

**Problem.** `trl>=0.29.0` has no upper bound. `curriculum_trainer.py:431`
overrides `_generate_and_score_completions`, which is a TRL-internal method
whose signature/semantics can shift across minors. A `pip install` tomorrow
could grab `trl==0.30.0` and silently break the advantage override (or,
worse, keep the override callable but compute advantages against a changed
base-class contract).

**Fix.** Pin to the tested line. Installed version is 0.29.1; the comment
at line 4 already records the 0.29 break from 0.28.

```
trl>=0.29.0,<0.30.0    # curriculum_trainer overrides TRL-private _generate_and_score_completions; pin to tested minor
```

**Risk.** Users on 0.30+ will see a clean version-resolution error instead
of a silent semantic break. The pin is lifted by the same mechanism that
introduced it — next time someone validates against 0.30.x, they bump
the ceiling.

---

## Fix 5 — `filter_response_matrix` must not swallow filter errors

**File:** `scripts/fit_irt.py` (line 164–186)

**Problem.** The helper wraps `response_matrix.filter_items(...)` in
`try/except ValueError`, logs a warning, and returns the *unfiltered*
response matrix:

```python
    try:
        filtered = response_matrix.filter_items(...)
        ...
        return filtered
    except ValueError as e:
        logger.warning(f"Item filtering failed: {e}")
        logger.warning("Using unfiltered response matrix")
        return response_matrix
```

For a calibration pipeline, this is fail-open: a bad `min_pass_rate` or
`min_responses` that causes `filter_items` to error silently produces a
calibration run against *different data* than the user parameterized.
Experiment contamination risk outweighs "keep going" robustness.

**Fix.** Let the `ValueError` propagate. The caller at
`fit_irt.py:*` (search and confirm) expects a filtered matrix; if filtering
is impossible, calibration is undefined.

```python
def filter_response_matrix(
    response_matrix: ResponseMatrix,
    min_responses: int = 3,
    min_pass_rate: float = 0.02,
    max_pass_rate: float = 0.98,
) -> ResponseMatrix:
    """Filter items based on quality criteria."""
    original_items = response_matrix.num_items

    filtered = response_matrix.filter_items(
        min_responses=min_responses,
        min_pass_rate=min_pass_rate,
        max_pass_rate=max_pass_rate,
    )

    removed = original_items - filtered.num_items
    if removed > 0:
        logger.info(
            f"Filtered {removed} items "
            f"({removed/original_items:.1%}): "
            f"{filtered.num_items} remaining"
        )

    return filtered
```

**Risk.** Users with a too-strict filter see the error instead of silently
continuing. Matches the calibration-pipeline ethos (Fix 2 does the same for
completeness).

---

## Verification

1. **Unit tests** (gate): `PYTHONPATH=misc/tests:. pytest misc/tests/unit/ -x -q`.
   Expect 377 passing. Fix 3 and Fix 5 may touch coverage; review failing
   tests for whether they encoded the buggy behavior and update them to
   encode the corrected behavior.
2. **Integration + mathematical**: `PYTHONPATH=misc/tests:. pytest misc/tests/integration/ misc/tests/mathematical/ -x -q`. Expect 195 passing.
3. **DDP invariants**: `python scripts/simulate_all_paths.py`. Expect 118
   scenarios, ~34,982 numerical checks. None of the five fixes touch DDP
   numerical paths.
4. **Round-trip check for Fix 1**: add or extend a test that
   (a) stages responses without committing, (b) saves a checkpoint,
   (c) loads into a fresh estimator, (d) asserts pending responses survive.
   Low-cost; lives in `misc/tests/unit/test_checkpointing.py` or adjacent.
5. **Smoke install for Fix 4**: `pip install -e .` against the updated
   requirements — confirms pin doesn't conflict with peer deps.

## Files to modify

- `irt_grpo/checkpointing.py` — Fix 1
- `scripts/build_response_matrix.py` — Fix 2
- `irt_grpo/curriculum.py` — Fix 3
- `requirements.txt` — Fix 4
- `scripts/fit_irt.py` — Fix 5
- Possibly one unit test file for Fix 1's round-trip assertion.

No changes to trainer.py, callbacks.py, config.py, estimation.py, or
irt_models.py.

## Memory updates post-implementation

- Append to `refactor_progress_log.md`:
  "Third-review cleanup pass (2026-04-24): buffer serialization drops no
  longer strand pending; empty-matrix fail-closed in build_response_matrix;
  Bernoulli exploration IPW uses actual support; TRL pinned to tested
  minor; fit_irt filter raises instead of masking."
- No new feedback memories — these are instances of patterns already
  captured (`feedback_persisted_state_verbatim.md`, `feedback_close_the_loop.md`,
  `feedback_no_overclaim_comments_must_cite_invariant.md`).
