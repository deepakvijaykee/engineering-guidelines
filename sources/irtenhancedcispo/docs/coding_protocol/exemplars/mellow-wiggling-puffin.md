# Plan: Make IRT-GRPO stable for large DDP runs (filtered fixes from code review)

## Context

The prior code review surfaced 10 issues (B1–B10) and 6 suggestions. After re-verifying current code and applying the user's filter — *robust research code, principled, no band-aids, no over-engineering, must work in single & multi-GPU* — only three changes survive. Everything else is either intentional, latent without a caller, defensive, or premature optimization. The single sharp edge is **B1**: the curriculum + IPW path is broken under real DDP because `pop_propensity` does a strict equality between the **global** chunk it stored and the **per-rank** batch it receives. Confirmed reproduction: with `G=4, per_device_train_batch_size=4, world_size=2`, rank 0 sees prompts `(6,)`, rank 1 sees `(11,)`, but `record.item_ids=(6, 11)` — the equality at `irt_grpo/curriculum.py:2256` raises. The author's own caveat in `misc/tests/integration/test_propensity_alignment.py:17-23` flags this gap, and `test_curriculum_dataloader.py` only exercises single-GPU. The other two changes (B2, B7) are small principled cleanups in the same neighborhood.

---

## Scope decision (review of all 16 prior recommendations)

**KEEP — principled & necessary:**
- **B1** (critical, DDP correctness): `pop_propensity` strict equality fails under Accelerate's `BatchSamplerShard`. *Verified*: `BatchSamplerShard(split_batches=False)` is unconditionally injected (accelerate `data_loader.py:1234-1240`); each rank's per-rank batch is a strict subset of the global chunk; strict equality at `irt_grpo/curriculum.py:2256` raises.
- **B2** (medium, correctness): VI early-stopping records `best_mu` *after* `optimizer.step()` while `best_elbo` was the ELBO of the *pre-step* parameters (`irt_grpo/estimation.py:1078-1103`). The restored mu has never been scored. 4-line snapshot fix.
- **B7** (low, efficiency): `compute_posterior_averaged_p` runs twice per generation cycle on identical inputs (`irt_grpo/trainer.py:1584` and `:1855`). With embedding-mode MIRT and 50–100K items this is a real wall-time hit. Cache via the existing `_last_call_state` dict.

**SKIP — would be band-aid, defensive, or low-value:**
- B3 (embedding cache fragility), B4 (zero-variance amplification — author marked intentional), B5 (latent), B6 (contrived), B8 (author justified), B10 (premature). Suggestion 1 (TRL pin — user said skip dependencies). Suggestions 2–6 (defensive logging / EMA-of-self / doc-only).

**Subsumed:**
- B9 (DDP test gap) — folded into B1's verification step.

---

## Design

### B1 — Slot-indexed propensity lookup with immediate per-rank pop

**Root cause.** `IRTCurriculumDatasetSampler.__iter__` (`irt_grpo/curriculum.py:2167-2229`) stores one `_ChunkPropensity` per chunk with the *global* `item_ids` (length = `chunk_size = generation_batch_size // num_generations`). The store is rank-local (each rank has its own dict at line 2153) but the values are the global chunk. Accelerate's `BatchSamplerShard` then delivers a per-rank subset of the chunk's batches to each rank. The strict tuple equality at line 2256 raises.

**TRL flow note.** TRL calls `_generate_and_score_completions(generation_batch)` exactly **once per chunk per rank** — `generation_batch` already contains the rank's full per-rank slice, then is sliced across `steps_per_generation` optimization steps from a buffer. So per chunk, each rank does exactly one `pop_propensity` call. **Immediate pop after that single call is correct** — no "consume-counter" retention needed.

**Fix — carry the slot index alongside `_chunk_id`.** Slot index uniquely identifies which prompt slot in the chunk a row corresponds to, so propensity lookup becomes a deterministic array index. This handles the case where the same item_id appears in two slots with different routes (curriculum samples with replacement) — slot-indexed lookup keeps their distinct propensities straight.

**Concrete changes (3 files):**

1. **`irt_grpo/curriculum.py`** — sampler + ChunkIdDataset
   - In `IRTCurriculumDatasetSampler.__iter__` (line 2226-2229), change yield from `(chunk_id, idx)` to `(chunk_id, slot_index, idx)`. Same `slot_index` (0..chunk_size-1) for all G generations of one prompt.
   - Update `ChunkIdDataset.__getitem__` decoder (existing wrapper) to inject both `_chunk_id` and `_slot_index` into the row.
   - Replace `pop_propensity(chunk_id, batch_item_ids)` (line 2235) with `pop_propensity(chunk_id, batch_slot_indices)`. Implementation: `record = self._propensity_store.pop(chunk_id, None)` (immediate pop — per-rank, single call per chunk per rank), then `return tuple(record.propensities[s] for s in batch_slot_indices)`. Validation: chunk_id present + slot indices in range.
   - Drop the strict `record.item_ids != batch_item_ids` equality.

2. **`irt_grpo/curriculum_trainer.py`** — `_generate_and_score_completions` (~line 415)
   - Replace `prompt_item_ids = tuple(row["item_id"] for row in inputs[::self.num_generations])` with `prompt_slot_indices = tuple(row["_slot_index"] for row in inputs[::self.num_generations])`.
   - Strip `_slot_index` along with `_chunk_id` (line 408 area) before passing inputs downstream.

3. **`misc/tests/integration/test_curriculum_dataloader.py`** — update for the new field; add a real DDP test.

**Comment to add at `pop_propensity`:** one short line — slot_index (not item_id) is the lookup key because (a) curriculum sampling with replacement allows duplicate item_ids in one chunk with different route propensities, and (b) DDP per-rank sharding means batch_item_ids is a subset of stored item_ids.

### B2 — VI early-stopping snapshot fix

**Location:** `irt_grpo/estimation.py:1067-1109`

**Fix:** snapshot `mu, log_sigma` *before* `optimizer.step()`; the existing `elbo` was already computed pre-step, so compare `elbo_val` against `best_elbo` and store the snapshotted params, not the post-step ones.

```python
# Pseudocode for the changed block
elbo = self._compute_elbo(...)            # ELBO of (mu, log_sigma) — pre-step
loss = -elbo
loss.backward()
prev_mu = mu.detach().clone()             # snapshot BEFORE step
prev_log_sigma = log_sigma.detach().clone()
optimizer.step()
if self.early_stopping:
    elbo_val = elbo.item()
    if best_elbo == float('-inf'):
        best_elbo, best_mu, best_log_sigma = elbo_val, prev_mu, prev_log_sigma
    else:
        improvement = elbo_val - best_elbo
        threshold = max(abs(best_elbo) * self.convergence_threshold, 1e-6)
        if improvement > threshold:
            best_elbo, best_mu, best_log_sigma = elbo_val, prev_mu, prev_log_sigma
            steps_without_improvement = 0
        else:
            steps_without_improvement += 1
    if steps_without_improvement >= self.patience:
        break
```

**Comment to add:** one short line — "snapshot before step so best_mu corresponds to the ELBO it was scored against (pre-step)."

### B7 — Cache `irt_predictions` in `_last_call_state`

**Location:** `irt_grpo/trainer.py:1788` (cache extension) and `:1851-1857` (consumer).

Both call sites compute `predictions = compute_posterior_averaged_p(self.irt_model, theta, item_ids_device, ability_sigma, embeddings)` with identical arguments under identical conditions (`past_warmup and has_posterior_uncertainty` for `ability_sigma`). The `_last_call_state` dict already holds `theta, item_ids_device, embeddings`. Add `predictions` to it; in `compute_irt_advantages`, reuse the cached value directly. **No conditional guards** — both call sites operate at the same step boundary on the same generation cycle, so the cached value is always valid. Recompute path is fine to remove entirely.

---

## Critical files

- `irt_grpo/curriculum.py` — sampler yield format (line ~2226), `ChunkIdDataset` decoder, `pop_propensity` (line ~2235)
- `irt_grpo/curriculum_trainer.py` — `_generate_and_score_completions` (line ~408–418)
- `irt_grpo/estimation.py` — VI early-stopping block (lines 1067–1109)
- `irt_grpo/trainer.py` — `_last_call_state` cache extension (lines 1788, 1851–1857)
- `misc/tests/integration/test_curriculum_dataloader.py` — update for slot-index field
- `misc/tests/integration/test_propensity_alignment_ddp.py` (new) — multi-rank end-to-end DDP test

## Reused utilities (already in repo)

- `_ChunkPropensity` namedtuple (curriculum.py) — keep unchanged (item_ids retained for diagnostic/debug logs only)
- `ChunkIdDataset` decoder pattern — extended, not replaced
- `_handle_spawn_error` and DDP worker helpers in `scripts/simulate_all_paths.py:2901–3206` — reuse for the new DDP test's gloo bootstrap

## Verification

1. **Existing tests still pass**
   - `pytest misc/tests/unit/`
   - `pytest misc/tests/integration/test_curriculum_dataloader.py -q`
   - `pytest misc/tests/integration/test_propensity_alignment.py -q`

2. **B1 regression test (new, lightweight — no large model download)**
   - `gloo` backend, `torch.multiprocessing.spawn`, 2 ranks, **CPU-only, no Qwen**.
   - Build `IRTCurriculumDatasetSampler` directly + a thin DataLoader wrapper that mimics what `accelerator.prepare()` does (i.e., wrap with `BatchSamplerShard(num_processes=2, process_index=rank, split_batches=False)` from `accelerate.data_loader`). Iterate, extract `_chunk_id` + `_slot_index` per batch, call `pop_propensity`. Assert: lookup succeeds on each rank, returned propensity tuple length matches per-rank prompt count, and rank 0's slot indices are disjoint from rank 1's for the same `chunk_id` (proves sharding works).
   - This isolates the bug surface and runs in seconds — no model load.

3. **B2 regression test** (extend an existing VI test in `misc/tests/unit/test_estimation.py`)
   - **Don't** rely on ELBO re-equality (the per-iteration `_compute_elbo` is stochastic via the local generator at line 1046-1047).
   - Instead: monkey-patch `_compute_elbo` to return a deterministic increasing-then-decreasing sequence (e.g., `[1.0, 3.0, 2.0, 1.5, 1.0]` — peak at iter 1). Run `update_ability` with `patience=2`. Assert: after the call, `self.ability_mu` equals the snapshot taken **before** iter-1's `optimizer.step()` (capture this snapshot via a hook on `optimizer.step`). Pre-fix code would store the snapshot taken **after** iter-1's step.

4. **B7 — call-count assertion**
   - Wrap `compute_posterior_averaged_p` with `unittest.mock.patch.object(target_module, "compute_posterior_averaged_p", wraps=compute_posterior_averaged_p)` over one generation cycle of `IRTRewardWrapper`. Assert `call_count == 1` (was 2 before the fix).

5. **End-to-end smoke (single GPU)**
   - `bash scripts/validate_training_paths.sh` — should be unchanged; slot-index plumbing is invariant under world_size=1.

## Out of scope (explicitly skipped, with rationale)

- B3, B4, B5, B6, B8, B10 and Suggestions 1–6. Each is fragile-not-buggy, intentional-by-design, latent without a caller, contrived, or premature. None blocks a stable large run.

## Assumptions

- Supported configs keep per-rank local batch aligned to prompt groups: `per_device_train_batch_size * steps_per_generation` is divisible by `num_generations`. Multiple parts of the trainer already rely on this; B1 fixes the DDP key mismatch, not arbitrary local batch fragmentation.
- TRL 0.29.x semantics (one `_generate_and_score_completions` call per chunk per rank, with the rank's full per-rank slice). Confirmed by reading `trl.GRPOTrainer` source and the existing `test_curriculum_dataloader.py` expectations.
