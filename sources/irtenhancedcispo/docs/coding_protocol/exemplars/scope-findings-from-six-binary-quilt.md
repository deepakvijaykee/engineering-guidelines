# Transactional Online Refit + Fail-Closed EM Calibration

## Context

External review flagged two HIGH-severity issues that can poison IRT state during long training runs or calibration — silently on the success-looking path. Both are real (code-traced) and both fixes are local.

**Issue 1 (correctness).** `fit_item_parameters()` in `irt_grpo/estimation.py:1862-2060` detects non-finite loss *after* prior steps have already run `optimizer.step()`, returns `False` with partially-updated parameters, and the docstring (1887-1889) admits as much. The production caller `_update_items_rank0` (`irt_grpo/callbacks.py:879-900`) treats the `False` as a lifecycle-gating signal, but the surrounding DDP path runs `_sync_irt_state()` at `callbacks.py:554` **unconditionally** (the exception-flag branch at 538-540 only catches raised exceptions, not `False` returns). Consequence: rank 0's corrupted parameters get broadcast to every rank, silently poisoning reward baselines, curriculum probabilities, and collapse-prevention weights.

**Issue 2 (numerical stability).** `_m_step_1d` and `_m_step_vi` in `irt_grpo/calibration.py:1049-1054, 1105-1110` do `warnings.warn + break` on non-finite loss and return `float(total_loss.detach())` which is NaN. The outer `fit()` (line 566-622) does not check, iterates the remainder of `max_iterations` over corrupted state, and returns normal-looking `CalibrationStats`. `scripts/fit_irt.py:1088` then calls `save_outputs(...)` unconditionally. Consequence: a compromised checkpoint lands on disk with no error.

Both fixes preserve success-path behavior byte-identically; only failure behavior changes (failure becomes safe and visible).

## Design decisions

**Fix 1 — transactional snapshot+restore inside `fit_item_parameters`.**
- Scope: snapshot only `params_to_optimize`. That set is the complete mutation surface — Adam is created fresh each call (its state dies with the function), `eval_mode(irt_model)` holds so no module buffers update, `log_likelihood_stable` is pure in the params. Expanding scope to "the whole IRTModel" would pull in embedding-cache pointers and frozen MLPs that the refit never touches.
- Return contract unchanged: still returns `False` on non-finite. Callers (`_update_items_rank0`) and the DDP path keep working; the post-refit `_sync_irt_state()` now broadcasts restored (= pre-refit) state, which is bit-identical to what non-zero ranks already hold → provably a no-op on the failure path.
- `p.detach().clone()` cost: one leaf copy per refit-managed tensor; max ≈ `num_items × 4 bytes` per tensor. Negligible relative to the optimization loop.

**Fix 2 — `raise RuntimeError` from the M-step.**
- The intent of the existing `warnings.warn + break` was "stop early to protect parameters"; the bug is that stopping the *inner* loop while the outer EM loop continues is the silent-corruption path. Raising makes "stop" actually mean "abort the calibration run."
- `RuntimeError` matches existing precedent (`callbacks.py:551` `raise RuntimeError("Peer rank failed...")`, `calibration.py:629-634` `raise RuntimeError` for embedding setup). `ValueError` is wrong (inputs weren't invalid — numerics blew up mid-optimization). A new `CalibrationError` class is not worth the API surface in a research repo.
- Exception propagation is clean: M-step → `_m_step` dispatcher (line 984) → `fit()` → `calibrate_from_response_matrix` → `main()` in `fit_irt.py`. No `try/except` on the path catches it; `save_outputs` is never reached. Acknowledged limitation (documented in the error message): after the raise, the estimator instance is mutated mid-M-step and should not be reused — the process should exit and calibration should be rerun with adjusted hyperparameters.

## Critical files

- `irt_grpo/estimation.py` — `fit_item_parameters` (snapshot+restore)
- `irt_grpo/calibration.py` — `_m_step_1d` and `_m_step_vi` (warn+break → raise)
- `misc/tests/unit/test_estimation.py` — Issue 1 regression test
- `misc/tests/unit/test_calibration.py` — Issue 2 regression test

No changes to callbacks, the DDP sync path, `save_outputs`, or any public API.

## Changes

### `irt_grpo/estimation.py` — `fit_item_parameters`

Before the optimizer loop (insert ~line 1986, just before `optimizer = optim.Adam(...)`):
```python
# Transactional refit: if any step produces non-finite loss we must roll
# back to the pre-refit parameter state. partial mutations from prior
# optimizer.step() calls would otherwise get broadcast via _sync_irt_state().
pre_refit_state = [p.detach().clone() for p in params_to_optimize]
```

Replace the non-finite branch at line 2048-2053:
```python
if not torch.isfinite(loss):
    with torch.no_grad():
        for p, saved in zip(params_to_optimize, pre_refit_state):
            p.copy_(saved)
            p.grad = None  # discard any stale gradient from the failed step
    warnings.warn(
        f"Non-finite loss in item refit at step {step + 1}/{num_steps}; "
        "restored pre-refit parameters and returning False."
    )
    return False
```

Total: ~7 added lines. Success-path behavior is byte-identical (the snapshot is read-only, the restore branch is unreachable on success).

### `irt_grpo/calibration.py` — both M-steps

Replace `_m_step_1d` non-finite branch at line 1049-1054 (and the analogous block in `_m_step_vi` at 1105-1110):
```python
if not torch.isfinite(total_loss):
    raise RuntimeError(
        "Non-finite loss in calibration M-step (1D). Calibration aborted to "
        "prevent a compromised checkpoint. The estimator instance is now "
        "mid-M-step — do not reuse it; restart calibration with a lower "
        "learning rate or more responses per item."
    )
```
(Substitute "VI" for "1D" in the VI variant. Wording is "lower learning rate" — these methods are library entry points, not just CLI-driven, so we avoid naming the `--learning-rate` flag. Iteration index is intentionally omitted from the message because the inner loop variable is `_` and leaking it adds no diagnostic value.)

Total: ~8 added lines across both M-steps; 6 removed.

### Tests

Both tests use **deterministic fault injection** — no reliance on optimizer numerical blow-up (brittle across PyTorch / Adam / hardware versions) and no step-1 failures (which would not exercise rollback-after-prior-mutation, the actual bug).

**`misc/tests/unit/test_estimation.py`** — add `test_fit_item_parameters_rolls_back_after_successful_steps`:
- Record `difficulty_before = model_2pl.get_difficulty_param().detach().clone()`.
- Replace `model_2pl.log_likelihood` with a stub that counts forward calls and returns the real log-likelihood for the first K calls, then returns `torch.full((len(items),), float('nan'))` thereafter. Choose K ≥ 2 so at least two `optimizer.step()` calls have mutated the params before the failure is detected.
- Call `fit_item_parameters(..., num_steps=10, batch_size=len(item_ids), freeze_discrimination=True)`.
- Assert three invariants:
  - `result is False` (contract preserved)
  - `call_count >= K + 1` (we really did run through K successful forwards before the injected NaN)
  - `torch.equal(difficulty_before, difficulty_after)` — **bit-identical** rollback, not `allclose`
- This directly exercises the bug the fix addresses: partial-mutation rollback after one or more successful `optimizer.step()` calls.

**`misc/tests/unit/test_calibration.py`** — add `test_em_raises_on_nonfinite_m_step_loss`:
- Create `JointEstimator(..., model_type="2pl")`.
- Monkeypatch `estimator._add_m_step_regularization = lambda loss: torch.tensor(float('nan'))`. This is the one-line hook immediately before the finiteness check (calibration.py:1048 for `_m_step_1d`, :1104 for `_m_step_vi`); it guarantees we hit the raise path without depending on optimizer / Adam behavior.
- Assert `pytest.raises(RuntimeError, match="Non-finite loss in calibration M-step")` when calling `estimator.fit(response_matrix, max_iterations=2, verbose=False)`.
- Parameterize over **both dispatch branches explicitly**, not just `model_type`. The `_m_step` dispatcher at `calibration.py:984` routes to `_m_step_vi` when `model_type == "mirt" OR use_vi is True`, else to `_m_step_1d`. So `model_type` alone does not determine which M-step runs. Required coverage:
  - `(model_type="2pl", use_vi=False)` → hits `_m_step_1d`
  - `(model_type="2pl", use_vi=True)` or `(model_type="mirt", ...)` → hits `_m_step_vi`
  - Pick the two-case parameterization that controls `use_vi` explicitly so each branch is demonstrably covered and the test does not silently skip one raise site after a future dispatcher change.

Both tests lean on existing `conftest.py` fixtures (`response_matrix_data`, `response_matrix`, `model_2pl`). No new fixtures needed. Runtime for each: < 1 second.

## Verification

```bash
# Syntax
python3 -c "import ast; ast.parse(open('irt_grpo/estimation.py').read()); ast.parse(open('irt_grpo/calibration.py').read()); print('ok')"

# New regression tests
PYTHONPATH=misc/tests:. pytest misc/tests/unit/test_estimation.py misc/tests/unit/test_calibration.py -x -q

# Full unit suite — confirm no regression
PYTHONPATH=misc/tests:. pytest misc/tests/unit/ -x -q

# Pipeline integration — confirm end-to-end calibration + training still works on the success path
PYTHONPATH=misc/tests:. pytest misc/tests/integration/test_pipeline.py -x -q

# Smoke — success-path equivalence check on real calibration data
python scripts/smoke_test_cmirt.py
```

## Staff-engineer sanity check

- **Minimal code touch.** ~15 LOC net add across 2 production files + 2 small tests. No API changes, no new classes, no new config fields, no new public symbols.
- **No band-aids.** Both fixes attack the root cause: partial mutation without rollback (Fix 1), silent skip-ahead on numerical failure (Fix 2). Neither fix papers over a symptom.
- **DDP-safe.** Fix 1's restore runs before the existing `_sync_irt_state()` broadcast — all ranks converge to pre-refit state, which equals what non-zero ranks already held. No cross-rank divergence possible. Fix 2 is offline single-process; no DDP interaction.
- **Research-grade stability.** Failed refits no longer silently corrupt the model; failed calibration runs no longer silently produce compromised checkpoints. These are the stability guarantees the long A100 runs need.
- **Alignment with feedback memos.**
  - `feedback_no_assert_for_invariants.md` — we raise explicit `RuntimeError`, not `assert`.
  - `feedback_close_the_loop.md` — we close the loop on a known partial-update docstring caveat, not "brush aside."
  - `feedback_refactor_goal_refinement.md` — refinement (fixing a real failure mode), not accretion. No speculative guards, no defensive shims, no new abstractions.
  - `feedback_collapse_redundant_guards.md` — the restore branch is one gate on one distinct axis (numerical validity); no stacking.
  - `feedback_persisted_state_verbatim.md` — Fix 2 ensures we never persist a state we couldn't produce from a clean calibration run.

## Post-implementation: memory to save

After the fixes land, save a new feedback memory `feedback_deterministic_fault_injection.md` capturing the test-design lesson from this round:

> When writing tests for failure paths (rollback, fail-closed, etc.), use **deterministic fault injection** that hits the exact failure line. Two anti-patterns this replaces:
> - **Step-1 failures** to test rollback-after-mutation — if the injected failure fires before any successful `optimizer.step()`, the test does not exercise the bug.
> - **Numerical blow-up via extreme hyperparameters** (LR=1e20, etc.) — brittle across PyTorch / optimizer / hardware versions; the test can silently stop failing after a library upgrade.
>
> Prefer: monkeypatched forward functions with call counters (trigger NaN on call ≥ K); direct attribute overrides at the finiteness-check boundary (`estimator._add_m_step_regularization = lambda _: torch.tensor(float('nan'))`). These hit the intended line deterministically and don't depend on library numerics.
