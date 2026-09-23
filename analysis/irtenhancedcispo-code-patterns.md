# irtenhancedcispo: code-level failure patterns and good patterns (LLM/RL training)

Source: the irtenhancedcispo repository at HEAD `1f85cce` (172 commits, Jan–Sep 2026). Read-only study of the code (`irt_grpo/`, `scripts/train.py`, tests), cross-checked against `issues.md`, `code_review.md`, the installed transformers/TRL source, and the git history.

**Context caveat.** HEAD comes after a cleanup campaign (commits `5cc7df1`…`e80ec83`, June 2026: typed run/resume plans, `get_runtime()` DDP surface, decode-then-apply checkpoints, removal of cross-trainer field pokes). So HEAD shows the decay partly repaired. The failures are best evidenced by the ~60 "Fix …" commit messages, each of which records a bug that shipped. I cite those by hash next to the HEAD code that still carries the structure behind them.

---

## 1. Failure patterns

### F1. Shaping the learning signal in a hook the framework post-processes
- **Evidence.** TRL re-centers rewards unconditionally (`advantages = rewards - mean_grouped_rewards`). Up to commit `0cb9988` (2026-03-06), IRT baselines were returned from the reward function, and *"TRL would silently undo them"* (commit message). The workaround left today: `IRTRewardWrapper.__call__` returns raw rewards and caches state (`trainer.py:2092-2192`). Then `CurriculumGRPOTrainer._generate_and_score_completions` overwrites `output["advantages"]` after `super()` (`curriculum_trainer.py:617-637`).
- **Cost.** The headline mechanism (the M1 baseline) was a no-op for about 8 weeks of experiments (Jan 8 to Mar 6), and nothing failed. A second case: TRL resolved an unset `epsilon_high` to 0.2, which clamped every CISPO IS weight to ≤1. Commit `c4d3502`: *"the previous default was effectively a bug"*.
- **Rule (RL-TRAINING).** Inject advantages or loss terms at the last seam before the loss. Keep an end-to-end "loss-input probe" test that asserts the tensor the loss actually consumes equals the intended advantages. Set explicitly every loss hyperparameter whose framework default changes semantics (`scale_rewards`, `loss_type`, `epsilon_high`, `beta`). Log the *resolved* values at startup.

### F2. Framework shadowing: copied methods and re-derived loss normalisation
- **Evidence.**
  - `get_train_dataloader` is a verbatim copy of TRL 0.29.1 with one insertion point, marked *"must be revisited if TRL changes"* (`curriculum_trainer.py:429-480`).
  - `compute_gap_penalty` re-implements TRL's per-`loss_type` aggregation in six branches (grpo/sapo, bnpo, dr_grpo, cispo/dapo, luspo token/sequence) so an auxiliary loss scales like the base loss (`collapse_prevention.py:450-583`).
  - `forward_and_compute_*` re-implement TRL's logit slicing and temperature (`collapse_prevention.py:148-251`).
  - `_base_completion_logps` calls `GRPOTrainer._get_per_token_logps_and_entropies(self, …)` explicitly to get around the class's own override, because that override mutates `_cached_gaps` (`curriculum_trainer.py:688-704`).
  - Tests assert on TRL's *source text*: `inspect.getsource(GRPOTrainer._compute_loss)` must contain `"old_per_token_logps = inputs.get"` (`tests/test_off_policy_replay_plan_contracts.py:4121-4133`).
- **Cost.**
  - Stale dataset snapshot: TRL captured `train_dataset` before the sampler wrapped it (`a5116f0`).
  - Gap penalty mis-scaled under gradient accumulation: fixed twice (`40c5707`, `5a7969d`).
  - A manual logsumexp stayed in bf16 while TRL's path upcasts, and the gradients diverged (see the note in `compute_logps_and_gap_from_logits`).
- **Rule (LLM-TRAINING).** Pin the framework version. Override at most one documented seam per concern. Add auxiliary terms *inside* the framework's reduction (for example, add to `per_token_loss` before it aggregates) rather than re-deriving the normaliser. If you must mirror framework code, guard it with a numerical parity test against the framework's output, never a source-string test.

### F3. Side-channel state carried between framework hooks ("stash on self, consume later")
- **Evidence.**
  - `_last_call_state` is cached in the reward call and consumed later by `compute_irt_advantages`, with a guard for when the order breaks (`trainer.py:1625, 2176, 2234-2239`).
  - The trainer pokes `wrapper._sample_time_propensities` before `super()` and clears it in `finally` (`curriculum_trainer.py:569, 585`).
  - `_cached_gaps` and `_cached_completion_mask` pass values from the forward override to the `_compute_loss` override (`curriculum_trainer.py:344, 911, 937-996`).
  - The reward wrapper calls `set_last_item_ids`, which precomputes weights that are then smuggled into the batch as `output["_irt_ability_weights"]` (`:405-427, 591`).
  - The comments carry the ordering contracts: *"timing … is contractually load-bearing"* (`trainer.py:2169`), *"Must run after _record_raw_reward_diagnostics, which (re)creates the dict"* (`:2081`).
- **Cost.**
  - A deque side channel for propensities desynced under prefetch and resume (`5d51c18`, then `a1cc198` replaced it).
  - Micro-batch weight-slicing bug (`121ad9a`).
  - Collapse-prevention re-entry bug (same commit).
- **Rule (GENERAL/LLM-TRAINING).** Per-sample data rides *in the batch*, keyed and validated. Per-step derived values are passed as arguments or as one typed per-step context object whose lifetime is a single step. Never write to an object in hook A so that hook B can read it.

### F4. Callbacks used as the training state machine
- **Evidence.**
  - `IRTUpdateCallback.on_step_end` drains per-rank buffers, runs collectives, runs rank-0 estimation, broadcasts, and invalidates caches (`callbacks.py:587-635, 726-749`).
  - `on_train_end` re-implements the update trigger with different semantics (*"Not a mirror of _build_decision"*, `:1135-1183`).
  - `on_save` is a checkpoint writer (`:1185-1211`).
  - `_push_step_to_clients` exists because *"TRL passes trainer_state to reward fns inconsistently"* (`:637-646`).
  - `IRTMetricsCallback.on_log` (161 lines) issues a collective (`gather_and_validate_calibration_data`, `:1431`). It reaches into six objects, including `irt_trainer._update_callback`, and calls `flush_*` methods whose reads reset state (`trainer.py:1663-1672`; `curriculum_trainer.py:382-389`).
- **Cost.**
  - The final saved artifact lagged the buffer by up to one update interval (`34d844d`).
  - The step clock was pushed to three consumers.
  - Correctness depends on HF's callback ordering relative to `_save_checkpoint`.
- **Rule (GENERAL/LLM-TRAINING).** Callbacks observe. They never mutate state that affects the loss and never issue collectives. Put post-step state transitions in one explicit method called from the trainer's step. Metric getters have no side effects: flush once per log interval in one place.

### F5. Split ownership, bidirectional wiring, Optional collaborators
- **Evidence.**
  - `IRTGRPOTrainer` is not a trainer. It is a state holder that owns the model, estimator, buffer, samplers, reward wrapper, callbacks, the replay store and checkpoint I/O (`trainer.py:166-1495`).
  - After construction, `run_training` wires the graph with a sequence of setters: `_reward_wrapper.set_collapse_prevention_trainer`, `set_curriculum_sampler`, `get_callbacks`, `set_curriculum_trainer`, `set_irt_trainer`, `apply_irt_restore`, `mark_reference_loaded`, `maybe_initialize_calibration_anchor` (`scripts/train.py` ≈1363-1425).
  - Back-references are patched in: `self._metrics_callback.reward_wrapper = …` (`trainer.py:395`), `metrics_callback._embedding_callback = embedding_cb` (`callbacks.py` in `create_irt_callbacks`).
  - Code reaches into private state across objects: `_update_callback._state.last_ability_update_step = 0` (`trainer.py:1493`), `_reward_wrapper._shrinkage_state` (`:1462`), `curriculum_sampler._cumulative_counts.clone()` (`checkpointing.py:261`), and `trainer._prepare_collapse_state_for_save()` from the script. There are 50+ cross-object `x._private` accesses in the package and `train.py`.
  - `irt_trainer is (not) None` appears 42 times.
  - `num_generations` had two owners and was silently overwritten (issues.md #26 triaged "acceptable"; fixed in `b0ed23f`).
- **Rule (GENERAL).**
  - Use one composition root that builds the object graph in dependency order, with no setter injection of collaborators.
  - Each piece of mutable state has exactly one owner that exposes `state_dict`/`load_state_dict`.
  - Required collaborators are required parameters, never `Optional[...] = None`.
  - Each configuration value has a single source of truth.

### F6. Optionality as a mode switch, and flag combinatorics
- **Evidence.**
  - `IRTConfig` has 100 fields. Eight `use_*` toggles (listed in `misc/tests/unit/test_structural_discipline.py`) give up to 256 run modes.
  - `TrainerStateSnapshot` has 13 `Optional` fields, each with its own `if … is not None` on save and load (`checkpointing.py:215-319`).
  - `None` encodes modes:
    - `num_generations=None` means "ungrouped" (`trainer.py:158`).
    - `shrinkage_state=None` means vanilla GRPO (`weighting.py:727+`).
    - `irt_predictions=None` means recompute.
  - Test-only branches live in production code: `else 16  # conservative default … (test-only path)` (`callbacks.py:466`); `self._config = config or IRTConfig()` (`trainer.py:1602`); *"standalone wrapper (unit test) treats items as reliable"* (`trainer.py:1765-1773`, duplicated in `curriculum_trainer.py:195-206`).
- **Rule (GENERAL).** Resolve modes once at construction into strategy objects or a frozen plan (as `PhasePolicy` does). `None` never means a mode. A disabled mechanism is a null object built once. Production code has no branches that exist for tests: tests build real collaborators through fixtures.

### F7. Replicated state kept consistent by hand-listed broadcasts
- **Evidence.** `_sync_irt_state` broadcasts, one by one: model params, ability, uncertainty, the freshness bit and the EMA, then pushes them to the curriculum (`update_coordinator.py:340-430`). Each new field needed a new broadcast, and missing ones became bugs:
  - Curriculum stats diverged because per-rank buffer ordering differed (`c79427d`).
  - The `item_refit_succeeded` bit was not broadcast (`2ad1b8f`).
  - `MAPEstimator.set_uncertainty` was a no-op, so non-zero ranks held different uncertainty. issues.md #4 triaged it "By Design"; the code now caches it (`estimation.py:1452`).
  - M2 normalised per rank, which erased the cross-rank contrast (`a86d9ea`).
  - Single-GPU and DDP sampled differently (`54c439d`).
  - issues.md #23 called a rank-local cache "Acceptable".
- **Rule (LLM-TRAINING).**
  - Mark every piece of state as *rank-replicated* or *rank-local* in its type.
  - Replicated state is either computed deterministically from identical all-gathered inputs in canonical rank order, or broadcast as one `state_dict`.
  - Add a debug-mode check that hashes all replicated state across ranks every N steps.
  - A known cross-rank divergence is never "acceptable".

### F8. Collectives under rank-local control flow, and the defensive machinery that follows
- **Evidence.** Collectives are spread through reward grouping (`trainer.py:1833-1840`), advantage and M2 weighting (`weighting.py:404-431, 548`), logging (`callbacks.py:1431`) and save paths. `_prepare_collapse_state_for_save` *"Must be called on ALL ranks"*, and it runs from both `_save_checkpoint` and the script's final save. The comments repeat the same warning: *"a rank that skipped the gather … would hang the ranks that did have data"* (`collapse_prevention.py:344-351, 404-408`; `update_coordinator.py:268-280`). Workarounds grew around it:
  - Rank-0 exceptions are captured and folded into a cooperative raise (`callbacks.py:691-724`).
  - A NaN sentinel is broadcast to signal a rank-0 embedding failure (`trainer.py:688-717`).
- **Cost.** Fixes such as "make fast curriculum sync collective-safe" (`40c5707`). Every new feature had to reason about deadlock.
- **Rule (LLM-TRAINING).** Confine collectives to a few named sync phases in the step. Their branch conditions come only from config or already-reduced values. Validation that can fail runs locally, then its result is all-reduced so every rank raises together (a good pattern, kept). Save and log hooks contain no collectives.

### F9. Fragmented checkpointing and resume
- **Evidence.**
  - Three writers of IRT state: `CurriculumGRPOTrainer._save_checkpoint` (`curriculum_trainer.py:1089-1146`), `IRTUpdateCallback.on_save` for plain `GRPOTrainer` (`callbacks.py:1185`), and the final save in `train.py` (`irt_checkpoint_final.pt`). Per-rank `rollout_store_rank{N}.pt` files are written separately.
  - Three resume routes (`ResumeRoute` in `train.py`).
  - Adding one piece of state means touching `from_runtime`, `to_dict`, `from_checkpoint`, the key sets, `load_checkpoint` (`trainer.py:1196-1335`), `reset_online_state` (`:1421-1495`) and `_sync_irt_state`. Missing one caused "standalone .pt resume stale-state mixing" (`e35fc12`) and the resume fixes in `7fb1b81`, `8d062ed` and `3caf804`.
  - In installed transformers, `Trainer._save_checkpoint` writes `trainer_state.json` and *rotates old checkpoints* inside `super()` (`transformers/trainer.py:3350-3370`). Both happen **before** `irt_state.pt` and the rollout stores are written. A crash in between leaves a directory HF treats as complete; with `save_total_limit` set it could already have deleted the last complete checkpoint. This is latent: `save_total_limit` is not set in configs.
  - HF's `ExportableState` for callback state is not used.
  - Some state is never persisted: TRL `_buffered_inputs` and the sampler's `_cache_samples_since_refresh`. `skip_first_batches` re-runs a stateful sampler and double-counts `CurriculumState`, so resume is exact only at generation or epoch boundaries, and only advisory warnings flag it (resume contract comment, `train.py` ≈1500-1560).
- **Rule (LLM-TRAINING).**
  - Keep one checkpoint registry. Each component registers `(name, state_dict, load_state_dict, scope=replicated|per-rank)`.
  - A single writer saves everything into a temp directory, atomically renames it, and writes a COMPLETE marker last, before any rotation.
  - Resume means "construct fresh, then load everything"; reset is just "construct fresh".
  - Allow saves only at generation-cycle boundaries.
  - Stateful samplers resume from saved state, never by replaying draws.

### F10. Host syncs on the hot path, and metrics with mixed reductions
- **Evidence.**
  - `compute_irt_advantages` calls `.item()` 7 times per generation (`trainer.py:2293-2331`).
  - `_aggregate_grouped_outcomes` does 3 `.item()` calls plus an all_reduce.
  - `compute_discrimination_weights(return_stats=True)` runs on every call and adds 3 all_reduces and 6 `.item()` calls (`weighting.py:404-435`).
  - `_compute_loss` calls `.item()` twice per micro-batch (`curriculum_trainer.py:989-992`).
  - `record_prediction` does `.cpu().tolist()` per batch.
  - Two small all_gathers run on every step (overflow check and fast curriculum stats).
  - Reductions are inconsistent: `reward/raw_*` and the MCQ rate are rank-local (rank 0's slice), M4 metrics are global, and learnability counts exist only on rank 0 (*"non-rank-0 sees None"*, `callbacks.py:1390-1393`).
- **Rule (LLM-TRAINING).** Accumulate metrics as device tensors and reduce and sync once per log interval. Every metric declares its reduction (`global_mean`, `sum`, `rank0`). Log only globally reduced values, or suffix the name with `/rank0`.

### F11. Silent fallbacks in reward and numerics
- **Evidence.**
  - `math_reward_func`: when the `answer` column is absent, `expected = ""` for every row, so every reward is 0 and nothing raises (`rewards.py:131-141`). The length check runs only when `answer is not None`.
  - `verify_math` returns `False` for an unparseable gold answer, which makes that item permanently unlearnable with no counter (`math_utils.py:145-147`).
  - The earlier Minerva normalisation produced false negatives that biased calibrated difficulty (`54c439d`).
  - `compute_blended_advantage` silently switches to a batch-mean baseline when `batch_size % G != 0` (`weighting.py:700-705, 800-806`).
  - `compute_ability_match_weights` falls back to uniform weights with only a warning (`collapse_prevention.py:600-610`).
  - Meanwhile the same divisibility is validated in four other places: `validate_irt_grouping` (`train.py:175`), `validate_irt_grpo_geometry`, the runtime cooperative check, and the weighting guards.
- **Rule (RL-TRAINING).** The verifier returns a typed outcome (`correct / incorrect / gold_unparseable / pred_unparseable / timeout`) and logs the rate of each. Missing required columns raise. A geometry mismatch raises once, at the boundary; estimator mode never changes because of a batch's shape.

### F12. Advantage-normalisation hazards (RL-specific)
- **Evidence.**
  - Per-group std normalisation applied to a non-centered advantage turns a unanimous group's 0.9 offset into about 1e6 (`weighting.py:684-698`). It is now gated by `std_norm_applicable`.
  - Double normalisation with TRL's `scale_rewards` is guarded (`trainer.py:477-485`).
  - Per-rank batch-mean normalisation of M2 erased cross-rank contrast (`a86d9ea`).
  - Leave-one-out (LOO) versus whole-group mean differ by a factor of G/(G-1) (`weighting.py:608-660`).
- **Rule (RL-TRAINING).** Write the advantage as one pure function `(rewards, group_ids, baseline, cfg) → advantages`, with property tests:
  - zero-variance groups give 0;
  - std-normalisation is applied only when the advantage is centered;
  - normalisation happens exactly once;
  - results are invariant to DDP sharding (reduce numerators and denominators separately, or compute on the gathered batch).

### F13. Off-policy replay resting on implicit framework invariants
- **Evidence.**
  - Eight startup guards (`trainer.py:561-615`): `disable_dropout` is required so behaviour log-probs match loss-time log-probs; `num_iterations==1`; `grad_accum % steps_per_generation == 0`; no `sync_ref_model`, Liger or OPSM.
  - Multimodal and tool keys are rejected at run time (`curriculum_trainer.py:652-661`).
  - `merge_fresh_and_replay` builds a whitelist dict and *silently drops* any other per-row key TRL may add (`replay.py:494-520`).
  - K is rounded to a multiple of `steps_per_generation` so `split_tensor_dict` drops no rows (`replay.py:253-266`).
- **Rule (RL-TRAINING).** Store behaviour log-probs at generation time. Compute ratios in log space in fp32/fp64 with an explicit clip. Make the batch schema a typed dataclass that lists its per-row fields. A merge or split fails on any unknown per-row key.

### F14. Prose standing in for structure
- **Evidence.** Code is about 47–56% of lines in the largest files (`trainer.py`: 1,116 code lines out of 2,376; `callbacks.py`: 1,281 out of 2,284). Long functions: `run_training` 376 lines, `CurriculumSampler.sample` 200, `on_log` 161, `create_irt_callbacks` 136. `setup_training` returns intermediate results as string-keyed dicts (`irt_load["irt_model"]`, `model_load["precision"]`).
- **issues.md is stale and mis-triaged:**
  - Its line references no longer match the code.
  - #24's "fix" (check that embeddings are not all zero) has since been replaced by a NaN sentinel.
  - #4, #23 and #26, all dismissed as by-design or acceptable, later became real fixes.
- **Rule (GENERAL).** When a comment says "must be called on all ranks", "must run after X" or "load-bearing timing", turn it into structure (a single call site, a type) or an assertion. An issue entry links a failing test; "acceptable" DDP divergence is not a triage outcome.

### F15. Test architecture
- **Evidence.**
  - The 28k-line suite in `misc/tests/` is **git-ignored** (`.gitignore:212 misc/`, `git ls-files misc` → 0).
  - `tests/` is untracked: one 4,668-line file.
  - Commits cite tests that are not in the repository (e.g., `test_per_response_ability_in_item_refit`).
  - Test files are named after refactor campaigns, not behaviour: `test_pass2a_run_stability.py`, `test_stage7_replay.py`, `test_stageA_r4slice.py`, `test_m2_rename_migration.py`.
  - Tests string-match source (`inspect.getsource`, 6 uses) and mock `dist.*` (`patch("irt_grpo.ddp.dist.all_gather", side_effect=fake_all_gather)`).
  - 70+ ad-hoc `scripts/verify_*`, `validate_*` and `test_*` scripts sit outside the suite; `scripts/simulate_all_paths.py` alone is 11,567 lines.
- **Rule (GENERAL).** Version tests with the code and run them in CI. Organise them by invariant or behaviour. Test numerics for parity against framework outputs. Run DDP tests as real multi-process gloo on CPU with `world_size=2`. Promote verification scripts into tests or delete them.

---

## 2. Good patterns worth keeping (with evidence)

1. **Single distributed surface.** `get_runtime()` returns `SingleProcessRuntime` or `TorchDistributedRuntime` (`ddp.py`), so the single-GPU and DDP code paths are identical and the collective order is visible in one place. NCCL device validation happens at the call.
2. **Fail together, never hang.**
   - Validity flags are all-reduced (MIN) before raising (`trainer.py:1817-1863`).
   - `cooperative_raise_on_error` (`ddp.py`).
   - Per-rank restore errors are gathered with `all_gather_objects` and the diagnostics raised on every rank (`curriculum_trainer.py:1184-1207`).
3. **Cross-rank config fingerprint.** A sha256 of the *full* config plus framework geometry, gathered as one int64. Configs are exchanged only on mismatch, to build a key-level diff, and the check runs before any rank-local validation (`callbacks.py:101-154, 414-535`).
4. **Checkpoint discipline.**
   - Decode and validate *everything* before any mutation (`TrainerStateSnapshot.from_checkpoint`, `RestoreContext`, `checkpointing.py:199-447`).
   - Unknown keys are rejected; groups are all-or-none; a key present with `None` counts as schema drift.
   - Atomic temp-file + fsync + `os.replace` (`utils.py:23-39`).
   - Identity stamps: a row-ordered sha256 dataset fingerprint, the item-id authority list, and `world_size` for per-rank files.
5. **Strict config.**
   - Unknown-key rejection and hard failure on retired fields with migration hints (`config.py:850-945`).
   - Validation at each sub-config boundary.
   - Cross-checks against the framework config that resolve framework defaults the way the framework does (`epsilon_high` → `epsilon`, `trainer.py:542-554`).
6. **Metadata travels with the batch.** `ChunkIdDataset` injects `_chunk_id` and `_slot_index`. `pop_propensity` looks up by slot and validates finiteness and positivity on the full tuple so failures are rank-symmetric (`curriculum.py:225-262, 2182-2235`). It also closes the `__getitems__` bypass.
7. **Pure gate object.** `PhasePolicy.for_step(config, step, flags)` is a frozen snapshot of every warmup and activation gate (`phase.py`).
8. **DDP-correct numerics.** Numerators and denominators are reduced separately and divided afterwards; reductions run in float64 so results do not depend on summation order (`weighting.py:404-412, 548-555`). IS ratios are cast to float64 before squaring (`replay.py:274-276`). The replay admission count K is the global MIN, so every rank admits the same number of rows (`replay.py:258-266`).
9. **Transactional estimator updates.** Non-finite loss, gradients or parameters trigger a rollback, and a failure never advances lifecycle counters (`estimation.py:966-990, 1073`; `callbacks.py:1009-1022`).
10. **RNG hygiene.** Diagnostics draw from a dedicated seeded `torch.Generator`, so they never consume the global RNG (`callbacks.py:1042-1047`). The sampler has its own RNGs, reseeded only by `set_epoch`.
11. **Reward-input validation and shared grading.** Non-finite rewards and count mismatches raise (`trainer.py:2004-2037`). One `check_answer_correctness` serves both training and eval (`rewards.py`).
12. **Observability of no-ops.** Replay diagnostics are always emitted, including when nothing is admitted and when M4 is off (zeros). Startup warnings name the cost of stacked checkpointing (`curriculum_trainer.py:374-380`).
13. **Typed plans resolved before side effects.** `IrtRunPlan` and `ResumePlan` (`train.py:971-1109`).
14. **Real multi-process DDP tests.** `misc/tests/integration/test_*_ddp*.py`, `test_sg_ddp_parity.py`, `test_shrinkage_ddp_parity.py`. They are worth keeping, provided they are version-controlled.

---

## 3. Quantitative snapshot

**Package size over time** (lines in `irt_grpo/*.py`):

| Date | Commit | Lines |
|---|---|---|
| 2026-02 | `aa6e43f^` | 16.3k |
| 2026-04 | `a5116f0^` | 18.5k |
| 2026-05 | `a86d9ea` | 22.7k |
| 2026-06 | `c69def1` | 23.4k |
| 2026-09 | HEAD | 24.1k |

The package kept growing through repeated "simplify" and "clean up" passes. `scripts/` holds 40.4k lines across 72 files. Tests hold 28.3k lines (`misc/tests`, ignored) plus 4.7k (`tests/`, untracked).

**Package totals at HEAD:**

| Measure | Count |
|---|---|
| `is None` / `is not None` | 533 |
| `Optional[` | 398 |
| `try:` | 15 |
| `hasattr` | 0 |
| cross-object private attribute accesses | ≈50+ |

`hasattr` and `try` are nearly absent: the defensiveness shows up as None-checks instead.

**Per largest file at HEAD** (with the pre-cleanup value at `c69def1`, 2026-06-04, in parentheses). The rank column counts `get_rank`, `is_main_process` and `rank==0`; since the runtime refactor, `get_runtime().is_coordinator` is not counted there. The collective column counts `all_reduce`, `all_gather`, `broadcast` and `dist.`.

| File | Lines | Code lines | None checks | Lines per None check | Optional | try | Rank checks | Collectives | `.item()`/`.tolist()`/`.cpu()` |
|---|---|---|---|---|---|---|---|---|---|
| `irt_grpo/trainer.py` | 2376 (2460) | 1116 | 86 (83) | 1 / 13 code lines | 40 | 3 | 2 | 26 (41) | 17 |
| `irt_grpo/callbacks.py` | 2284 (2701) | 1281 | 80 (91) | 1 / 16 | 27 | 2 | 0 (14) | 8 (61) | 21 (35) |
| `irt_grpo/curriculum.py` | 2252 (2079) | 1077 | 55 | 1 / 20 | 57 | 0 | 0 | 0 | 31 |
| `irt_grpo/estimation.py` | 1894 | — | 44 | — | 49 | 3 | 0 | 10 | 8 |
| `scripts/train.py` | 1803 (1768) | 988 | 20 | 1 / 49 | 5 | 1 | 9 (13) | 2 | 0 |
| `irt_grpo/calibration.py` | 1579 | — | 21 | — | 13 | 0 | 0 | 0 | 18 |
| `irt_grpo/checkpointing.py` | 1402 (959) | 957 | 49 (31) | 1 / 20 | 34 | 0 | 0 | 1 | 1 |
| `irt_grpo/curriculum_trainer.py` | 1222 (1148) | 606 | 56 | 1 / 11 | 25 | 1 | 1 (7) | 4 | 2 |
| `irt_grpo/update_coordinator.py` | 430 (new) | 216 | 8 | — | 0 | 0 | — | 30 | 11 |

Over raw lines (comments included), `trainer.py`, `callbacks.py`, `checkpointing.py` and `curriculum_trainer.py` have one None check every 22–29 lines, about double the "one per 50" estimate (`curriculum.py` is 1 per 41). Over code lines it is one every 11–20.

**Reading.** The June cleanup moved DDP code out of `callbacks.py` (collectives 61 → 8) into `update_coordinator.py` (30) and `ddp.py`, and grew `checkpointing.py` (959 → 1402) with strict decoding. None-check density in the core files did not fall. The optionality comes from the flag-driven object graph (F5, F6), not from local style, so a local cleanup cannot remove it.

**Why the largest files grew:**
- `trainer.py` holds two god-objects: a state holder that owns ten collaborators plus checkpoint I/O and embedding broadcast, and a reward wrapper that also computes advantages, runs M2 weighting, collects diagnostics and stages buffer writes.
- `callbacks.py` holds five callbacks, including the update engine and a metrics aggregator that reaches into every object.
- `curriculum.py` holds three samplers, a dataset wrapper and their state.
- In each, every new mechanism added a flag, an Optional attribute, a broadcast, a checkpoint field, a reset line and a log block across several of these files at once. That is the signature of state with no single owner.
