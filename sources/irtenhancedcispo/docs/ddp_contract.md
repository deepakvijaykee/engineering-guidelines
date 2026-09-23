# The DDP contract

> **This contract governs the OLD `irt_grpo/` implementation, not the clean-slate redesign.** The redesign's
> DDP contract is `DECISIONS §8` + the `distributed.py` sole-collective surface (integer-stat reduce + an
> identical per-rank fit, no fitted-parameter broadcast) + `IRTOrchestrator`/`MeasurementState.apply_refit_boundary`;
> the `irt_grpo.ddp.get_runtime()` coordinator + broadcast timeline below does NOT apply to the redesign.

This is the single authoritative statement of how IRT-GRPO behaves under
distributed data parallel (DDP): what runs, when, on which ranks, what is reduced
vs. broadcast, and the invariants that make it correct. If you are changing
anything that touches a collective (`all_reduce`, `all_gather`, `broadcast`,
`barrier`) or a rank-gated branch, read this first and preserve the invariants.

## The one rule: `get_runtime()` is the sole distributed surface

Every rank/world-size query and every IRT-layer collective goes through
`irt_grpo.ddp.get_runtime()`. Do not call `torch.distributed` directly from
training, callbacks, weighting, replay, diagnostics, or evaluation code, and do
not route IRT collectives through Accelerate convenience wrappers.

Runtime resolution is live group-state based:

- `SingleProcessRuntime` is returned when no process group is initialized or the
  initialized group has `world_size == 1`.
- `TorchDistributedRuntime` is returned when `torch.distributed` is initialized
  and `world_size > 1`.

The only non-runtime helper kept in `ddp.py` is
`is_process_group_initialized()`, used by the trainer pre-init guard before a
runtime strategy can express the failure.

| runtime member | single-process behavior | DDP behavior |
|---|---|---|
| `rank` / `world_size` | `0` / `1` | `dist.get_rank()` / `dist.get_world_size()` |
| `is_coordinator` | `True` | `rank == 0` |
| `is_distributed` | `False` | `True` |
| `backend` | `"none"` | active process-group backend |
| `staging_device` | CPU | fresh each call: NCCL → `cuda:current_device`, otherwise CPU |
| `barrier()` | no-op | `dist.barrier()` |
| `all_reduce(*tensors, op)` | no-op — one rank already holds the reduction; op unused | in-place SUM/MIN/MAX reduce for each tensor |
| `all_gather_scalars(value, *, dtype, device)` | one-element tensor | one scalar per rank in rank order |
| `all_gather_variable_length(tensor, device)` | `[tensor]` | ragged dim-0 gather via count gather, pad gather, unpad |
| `all_gather_objects(obj)` | `[obj]` | object gather in rank order; failure-path/config-handshake use only |
| `broadcast_tensor(tensor, src, device)` | identity | backend-aware staged broadcast, returned on original device |
| `broadcast_model_parameters(model, src)` | no-op | broadcast every parameter and buffer from `src` |
| `broadcast_flag(value, src)` | returns `value` (identity) | broadcast a one-element flag from `src`; returns the bool |
| `cooperative_raise_on_error(local_error)` | raises `local_error` if present, else no-op | SUM `all_reduce` of an error flag; if any rank set it, every rank raises (its own `local_error`, else `"Peer rank failed during IRT update"`) |

## Two trainer objects (know which one you are in)

- **`IRTGRPOTrainer`** (`trainer.py`) — plain class; owns the IRT model,
  estimator, response buffer, callbacks, curriculum sampler, refit history, and
  calibration. It is not a TRL subclass and has no `accelerator`. This is why the
  IRT path uses `ddp.py` rather than Accelerate.
- **`CurriculumGRPOTrainer(CurriculumDataLoaderMixin, GRPOTrainer)`**
  (`curriculum_trainer.py`) — the TRL subclass; owns
  `_generate_and_score_completions`, the loss, `self.accelerator`, and
  `_save_checkpoint`.

## Per-step timeline (`IRTUpdateCallback.on_step_end` via `IRTUpdateCoordinator`)

Runs on every rank in this fixed order; collectives fire in lockstep (INV-2):

```
EVERY STEP:
  1. _build_decision                    PURE (no collective): need_ability / need_item from identical config +
                                        counters (rank-invariant); during warmup both are false. Computed before
                                        run_update, so it precedes the first collective and cannot affect lockstep.
  2. coordinator._sync_fast_curriculum_stats   (first collective)
                                        rt.all_gather_scalars(new count) gate
                                         → rt.all_reduce(SUM,[num_items])
                                         fresh per-item counts; MUST precede any drain (INV-6)
  3. should_drain = need_ability or need_item; if not should_drain:
        should_drain = coordinator._check_pending_overflow_distributed()
                                        (overflow census only when NOT already draining)
  4. if should_drain: coordinator.aggregate_responses
                                          P1 rt.all_gather_scalars(counts) + overflow-raise (non-destructive);
                                             this all_gather synchronizes the ranks, so no barrier precedes it
                                          P2 drain_pending + 6× rt.all_gather_variable_length
                                          P3 commit each rank's payload in canonical rank order (INV-3)
                                             + rank-0 RefitHistory.accumulate_observations(union)
  5. _rank0_update_body                  RANK 0 ONLY: ability/item update; errors captured, not raised (INV-8)
  6. coordinator.run_update_after_drain  rt.all_reduce(SUM, error_flag) cooperative-fail (INV-5)
                                          → coordinator._sync_irt_state {rt.broadcast_model_parameters
                                            + rt.broadcast_tensor ability
                                            + optional uncertainty
                                            + rt.broadcast_flag fresh_flag
                                            + optional EMA ability} → rt.broadcast_flag(refit_flag)
                                          → _apply_result advances counters on all ranks (INV-7);
                                             the broadcasts synchronize, so no trailing barrier
  7. _sync_cursor_to_pending             cursor := pending_count (INV-1)
```

## Lifecycle collective sites

- `IRTUpdateCallback.on_train_end` — final drain +
  `IRTUpdateCoordinator.run_update_after_drain` (same post-drain collective
  sequence as the cadence path, fired once).
- `IRTUpdateCallback.on_save` — coordinator drain + rank-0 save +
  `get_runtime().barrier()`.
  **Plain-GRPOTrainer path only** (returns early when curriculum is active).
- `CurriculumGRPOTrainer._save_checkpoint` — ordered: `gather_gap_accumulator`
  (collapse) → `IRTUpdateCoordinator.aggregate_responses` (drain) → rank-0 write →
  `get_runtime().barrier()` → all-ranks per-rank rollout-store write
  (rank-local files, no collective).
- Warmup boundary — `collapse_prevention.compute_ceiling` gathers gaps across
  ranks via `rt.all_gather_variable_length`.
- Resume — `IRTGRPOTrainer.load_checkpoint` first restores IRT state in place
  and re-derives the fast-curriculum cursor via `_sync_cursor_to_pending()`
  (INV-1 makes this faithful). When M4 replay is active, each rank decodes its
  rank-local rollout-store file, then participates in `rt.all_gather_scalars`
  over local restore success and, only on failure, `rt.all_gather_objects` for
  rank/path/error diagnostics before any store is applied. Collapse-prevention
  state is restored after that gather (`_restore_collapse_prevention_state`;
  non-main clears its accumulator, no collective). There is no resume barrier
  before the M4 gather.

## Computation-local collectives (intrinsic — do not move)

Inside `CurriculumGRPOTrainer._generate_and_score_completions`, on the
per-generation clock. These are part of the math at that point, not
orchestration:

- **M1 tau² EMA** (`weighting.py`) — `rt.all_reduce(SUM, [signal_var, touched])`.
  Must fire after the advantage is computed from the current tau² snapshot
  (LOO action-independence).
- **M2 normalizer** (`weighting.py`) — `rt.all_reduce(SUM, [sum, count])` for the
  global batch-mean of clipped `|a|`, plus MIN/MAX for diagnostics.
- **M4 admission** (`replay.py`) — MIN/MAX/SUM + variable-length gather; produces
  the rank-consistent admitted count K (the MIN) plus diagnostics.

## Setup collectives

- Item-embedding broadcast (chunked when large) — `trainer.py`, rank 0 computes,
  `rt.broadcast_tensor` distributes.
- Grouping-invariant check — `trainer.py` `rt.all_reduce(MIN)` at train end.
- ECE gather — `evaluation.py` `rt.all_gather_variable_length`.
- Config handshake — `callbacks.py` `_assert_identical_contract_across_ranks`
  uses `rt.all_gather_scalars` for the common-case digest and
  `rt.all_gather_objects` only to format a mismatch.

## Invariants

- **INV-1 — cursor == `pending_count` at end of every `on_step_end`.** Single
  writer `_sync_cursor_to_pending()`; this is what lets resume re-derive the
  fast-curriculum cursor from the restored buffer rather than persisting it.
- **INV-2 — lockstep.** Every rank fires the same collectives in the same order.
  Enforced by keeping collectives on the straight-line `on_step_end` path (no
  rank-local branch around a collective).
- **INV-3 — canonical commit order.** `IRTUpdateCoordinator.aggregate_responses` commits
  rank 0's payload, then rank 1's, ..., so every rank's committed buffer is
  byte-identical; ability and item estimates cannot diverge across ranks.
- **INV-4 — collective-entry decisions are rank-invariant or collective-derived.**
  Cadence gates come from identical config + step counters; data-dependent gates
  (fast-sync, overflow) come from a prior `rt.all_gather_scalars`. Never gate a
  collective on unshared rank-local data.
- **INV-5 — cooperative error before any post-update collective.** Rank 0 captures
  update errors (never raises mid-update); the coordinator all-reduces an error
  flag so every rank raises together, then proceeds to `_sync_irt_state`.
- **INV-6 — fast-sync precedes drain.** The curriculum sampler reads staged
  pending before the drain zeroes it.
- **INV-7 — rank-identical counter advances.** Update-step counters advance from
  identical config + step on every rank, so checkpoint/resume stays in parity.
- **INV-8 — rank-0-only methods are collective-free.** `_update_ability_rank0`,
  `_update_items_rank0`, `_log_overdispersion_diagnostic` (scatter_add + log
  only). A collective there would deadlock (only rank 0 enters).
- **INV-9 — collective payloads agree on dtype and trailing shape.**
  `rt.all_gather_variable_length` varies only dim-0 (count); trailing dims and
  dtype must match on every rank. Enforced by uniform construction (same dtype,
  same-shaped tensors built the same way on every rank).

**Testing the invariants.** The lockstep invariants (INV-2/4/7) fail as a *hang*,
not a wrong number: if the per-step counters diverge across ranks, the cadence
decision differs across ranks and the next collective entry deadlocks. The cause
(counters advance uniformly this step) and the effect (collective entry is safe
next due step) live in different methods a full step apart, so review cannot catch
divergence by eye. The load-bearing distributed test is therefore a multi-rank
counter-lockstep check — drive N steps on ≥2 ranks and assert the update-step
counters are byte-identical across ranks at the end. A single-rank correctness
test cannot catch this class.

## Why no Accelerate / why a dedicated coordinator

We do not route IRT collectives through `accelerator` because the IRT state-owner
is not a TRL subclass and has no accelerator; the callback would reach across
two objects. The small runtime strategy is still the only DDP primitive surface:
rank/world-size queries and raw collectives live there.

The per-step IRT update sequence is owned by `IRTUpdateCoordinator` because its
correctness is the fixed collective order: fast curriculum sync → overflow
census when needed → drain/commit gather → rank-0 compute → cooperative error
fold → state broadcast → refit-flag broadcast. The callback owns local cadence
decisions, checkpointed counters, and post-sync side effects; the coordinator
owns the collectives that must remain in lockstep. Lifecycle save paths call the
same coordinator drain directly so they do not add fast-sync/census collectives.

## Long-run operations & reliability (2026-06-05)

Grounded in public LLM-training practice (PyTorch DDP guides; SDC literature:
arXiv:2604.00726, arXiv:2502.12340 — Meta: 6 SDC interruptions in a 54-day
run; Google: biweekly during Gemini training) and scoped to this repo's frozen
stack:

- **Data-order determinism is a named invariant, not an HF assumption.**
  HF/Accelerate own `set_epoch` + `skip_first_batches` for the base loader; the
  curriculum sampler is ours: its draws come from a seeded CPU generator
  (rank-identical by construction), and any future sampler change must preserve
  rank-identical draw streams and resume-stable ordering. Silent data-order
  divergence corrupts convergence without crashing. Held-out split exclusion is
  a static IRT-model buffer applied inside those sampler distributions; it must
  stay rank-identical and must not add or gate any collective.
- **NCCL runbook:** a collective timeout names the op and rank — check the
  victim rank's log tail for the true fault (OOM, raise) before the timeout; a
  communicator abort means a peer died — find the first-failing rank. Triage
  envs: `NCCL_DEBUG=INFO`, `TORCH_NCCL_BLOCKING_WAIT=1` (debug only — it
  serializes), `TORCH_DISTRIBUTED_DEBUG=DETAIL` for shape/order mismatch
  suspicion. A symmetric raise on all ranks is a caught failure; an asymmetric
  hang is a protocol violation.
- **Silent data corruption (SDC) playbook:** long runs on real fleets hit
  hardware bit-flips that bypass detection. Our byte-determinism is the
  recovery tool: on an unexplained loss spike / NaN / divergence, first replay
  the segment from the last checkpoint. Identical replay indicates code or data;
  diverging replay indicates SDC, so re-run the segment and consider cordoning
  the node. The finite guards are the in-run tripwires; checkpoint cadence is
  the recovery granularity.
