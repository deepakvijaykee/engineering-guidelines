# Old-code anti-patterns — the catalogue the redesign must not reproduce

> Companion to `DESIGN.md` (the authoritative spec). This is the catalogue of what went wrong in the old
> `irt_grpo/`; `DESIGN.md` describes how the current design avoids each. Family G (the non-structural axis) is
> the addition that makes the checklist complete.

**Purpose.** This is not a fix-it backlog (we are starting from a clean slate). It is a catalogue of
the **recurring structural anti-patterns** in the predecessor repo's `irt_grpo/` so the redesign does not
reproduce them. Point-bugs are listed only as *evidence* of a pattern; the parenthetical evidence IDs
(`A7`, `B22`, `C10`, …) use the old audit's per-subsystem namespace: **A**=trainer/TRL, **B**=estimation,
**C**=curriculum, **D**=replay, **E**=checkpoint/DDP/config, **F**=library/scale. The pattern **families**
below are a different axis — the structural one named in each heading (A=architecture/ownership,
B=distributed/scale, C=state/persistence, D=contracts/correctness, E=fidelity/scope, plus **G**, the
non-structural validity/numerics axis).

**Headline.** 24 K LOC / 34 files / 96 classes / 99 config fields implement a method whose math is
~80 LOC. The bloat is **systematic, not local**: the same ~20 structural mistakes recur across every
subsystem. Each pattern below is tagged by root-cause owner:
- **[SELF]** — our architecture; the redesign fixes it regardless of framework. *(the large majority)*
- **[TRL]** — forced/encouraged by TRL's data model or lack of an extension contract; a different
  library would change the shape of the problem.
- **[SCALE]** — a single-device/DDP assumption that breaks at 32B/MoE under FSDP/ZeRO-3.

§7 answers the explicit question: **upgrade TRL, or switch libraries?**

---

## Family A — Architecture & ownership

### A1. Mechanisms built as stateful subsystems instead of pure reads of one object  · [SELF]
The paper's five mechanisms are pure functions of a single `p̃ᵢ(θ_t)`. The code makes each a stateful
class with its own caches, warmup, and lifecycle — which then *requires* a coordinator, a lifecycle
state machine, and a phase-policy just to keep them synchronized. This is the master pattern from
which half the others follow.
- `VariationalEstimator` 808 LOC (B1/B22); `CurriculumSampler`/`SkillTargetedSampler` 2252 LOC (C1);
  `weighting.ShrinkageState` carried as live object (B4); `update_coordinator` (430) + `phase.py` +
  `calibration_lifecycle` exist only to sequence stateful mechanisms (E25).
- **Redesign rule:** mechanisms are ~5-line pure kernels; state lives in *one* owner object.

### A2. Diffuse ownership — many writers per piece of state, no single owner  · [SELF]
CLAUDE.md's "one writer per side effect" is violated repeatedly.
- τ² is defined in `weighting.py`, instanced in `trainer.py`, persisted under a third key (B4).
- **Six** methods across **three** classes mutate the IRT-state graph (E7): `_update_ability_rank0`,
  `_update_items_rank0`, `_sync_irt_state`, `_apply_result`, `EmbeddingCallback.on_step_end`,
  `aggregate_responses`.
- `_current_theta` stored/re-assigned in **three** sampler objects (C "state fan-out").
- Step counter written by both `set_step` and `trainer_state.global_step` (A31).
- **Redesign rule:** every mutable book has exactly one owner that also serializes it.

### A3. Non-local cached state & temporal coupling ("method A must run before B or silent failure")  · [SELF]
State is stashed on `self` by one method and consumed by another, with ordering guaranteed only by
TRL's incidental call order.
- `_last_call_state` written in `__call__`, read in `compute_irt_advantages` *and*
  `_write_fresh_rollouts` (the latter with no `None` guard) (A7).
- `_sample_time_propensities` stashed on the wrapper around `super()`, cleared in `finally` (A8, C10).
- `_full_batch_ability_weights` set in the reward wrapper, read in the generation override (A9).
- `_cached_gaps`/`_cached_completion_mask` bridge forward→loss across two TRL-private methods (A10).
- `_pending_replay` try/finally stash (D non-issue note); `_propensity_store` pop-on-consume (A8/C8).
- **Redesign rule:** data flows through explicit arguments/return values, not instance scratch state.

### A4. Reach-through across object boundaries (poking privates)  · [SELF]
- `SkillTargetedSampler` writes `self._curriculum_sampler._cached_sampled_difficulty_*` (C3).
- `_base_completion_logps` calls the **unbound** `GRPOTrainer._get_per_token_logps_and_entropies(self,…)`
  to deliberately bypass its own override (A26).
- Reward wrapper reads/writes trainer privates across the wrapper↔trainer boundary (A9).
- **Redesign rule:** objects expose intent-level methods; no cross-object private access.

### A5. Abstractions that redistribute complexity instead of removing it  · [SELF]
Wrappers/structs that would not reduce complexity if deleted — they just move it to callers.
- `AbilityEstimator` base whose `has_posterior_uncertainty` is unconditionally `True` (B28).
- `CandidateEvaluation` struct + 6 one-line accessors used once each (D16); `ReplaySchema` 2-field
  presence cross-check that cannot fail without a same-module bug (D17).
- `_RoutingMixture`/`_DistributionDensity`/`_UniformDensity`/`_RouteDraw` (~75 LOC) purely for
  propensity bookkeeping (C2/C31); `_CycleStats` with vestigial `total`/`sync_step` (C29).
- Two near-identical `get_*_statistics_with_trials` (pending vs committed) (B27).
- **Redesign rule:** apply the deletion test — if removing the abstraction removes complexity, it
  earns its place; otherwise inline it.

---

## Family B — Distributed & scale

### B1. Rank-0-compute-then-broadcast instead of reduce-sufficient-stats-and-fit-everywhere  · [SELF]
The pervasive DDP shape, and a fragility multiplier: ordered multi-broadcast lockstep, "constant
True" branches that deadlock if ever false, and no self-verification.
- `_sync_irt_state` does **5 ordered broadcasts** (model params → ability → uncertainty → fresh-flag
  → EMA), with the uncertainty branch gated by a comment-only "always True" (E1).
- RefitHistory accumulation is rank-0-only (E2); EMA written only on non-coordinator ranks (E5).
- The drain **already** `all_gather`s every rank's responses to every rank — yet only rank 0 fits
  (E1). Every rank holds the data to fit identically.
- **Redesign rule:** `all_reduce` **integer** sufficient stats `(kᵢ,nᵢ)` (bit-exact, order-independent),
  then run the *same deterministic fit on every rank*. No fitted-parameter broadcast. This deletes
  `_sync_irt_state`, the 5 broadcasts, the rank-0 split, and the single-process special-case (E23).

### B2. Collectives gated on rank-local or user-flag conditions (hang risk)  · [SELF/SCALE]
CLAUDE.md "never guard collectives with rank-local conditions" violated.
- Post-update sync gated on `self._ddp.enabled` (user flag), safe only because a startup check in a
  *different module* rejects the dangerous combination (E13).
- M4 admission's **model forward** runs only on ranks with candidates → under FSDP/ZeRO-3 the
  sharded-param all-gather **diverges and hangs** (D3, the most dangerous instance).
- **Redesign rule:** gate on the runtime predicate (`is_distributed`); every entered rank executes
  every collective with identical shapes (pad to a rank-consistent count).

### B3. Diagnostics computed on the hot path (host-syncs + collectives per generation)  · [SELF]
Monitoring is entangled with the training step instead of sampled at log cadence on-device.
- `compute_irt_advantages` calls `.item()` ~10× **per generation** (A23); `_aggregate_grouped_outcomes`
  3 more (A24).
- M4 `admit()` issues ~8 collectives/generation (band deciles, p99 gathers, ESS) mostly for logging
  (D15/A25).
- Curriculum recomputes a **full `num_items`-wide MLP pass per draw**, again in `compute_marginal_probs`
  ×2 for diagnostics, again for `sampled_difficulty` logging (C21/C23/C30).
- **Redesign rule:** hot path is allocation/sync-free; diagnostics reduce once at `log_freq`, on-device.

### B4. Scale-incompatible by construction (single-device/DDP baked in)  · [SCALE]
- Embedding refresh **hard-`raise`s** under FSDP and ZeRO-3 (A22/E6) — an entire mechanism unusable
  at the 32B/MoE target. Its forward assumes an unsharded `get_input_embeddings()` (C24).
- Replay store capped by **rows (8192)** not tokens → `old_logps` alone ≈ 256 GB/rank at MoE
  completion lengths (D6).
- `broadcast_model_parameters` iterates params one `dist.broadcast` each — O(params) if ever pointed
  at a sharded model (E6); `next(model.parameters()).device` on the hot path assumes co-location (A27).
- Rank-0 full-state-dict OOM on save is **not mitigated** (TRL doesn't either) — depends entirely on
  the Accelerate `fsdp_state_dict_type` (E6, F5).
- **Redesign rule:** IRT state is `O(num_items)` fp32, replicated, decoupled from model sharding;
  token-budgeted CPU replay; mandate `SHARDED_STATE_DICT`/DCP for the policy; never gather a sharded
  model through the IRT surface.

---

## Family C — State & persistence

### C1. Persistence by presence-inference instead of verbatim named state  · [SELF]
CLAUDE.md "persist named state verbatim; do not re-infer from field presence" violated structurally.
- `trainer_state` keys written **only when non-None**; load infers "feature off" from a missing key,
  making "disabled-at-save" and "added-after-this-format" indistinguishable (E17).
- `_PRODUCER_OPTIONAL_NULLABLE_KEYS` infers schema drift from the *absence pattern* of optional keys
  (E16).
- The warmup gate is **re-derived every step** from three sources rather than persisted as one named
  field (E20/B19).
- Rank-0 diagnostic caches (`_last_b_refit_delta_norm`, `_last_diagnostic_result`) not checkpointed →
  silent gaps in the resumed §3.9 trajectory (E12).
- **Redesign rule:** one `schema_version`; persist every field with an explicit null; never branch on
  key presence.

### C2. No atomic checkpoint unit; resume validates almost nothing  · [SELF]
- Save is atomic per-file but **not across the multi-file set** ({irt_state, rollout_store_rank*,
  HF ckpt}); a mid-save crash yields a mixed-version dir the *next* good checkpoint must cover (E22).
- **Only `κ`** is diffed on resume; 98 other state-shaping fields (`tau_ema_decay`,
  `freeze_discrimination`, `recency_half_life`, buffer sizes…) can change silently and reinterpret
  restored tensors (E3).
- World-size change is detected by **one** M4 stamp; any future per-rank shard added without its own
  stamp silently corrupts (E11).
- **Redesign rule:** directory-level atomic checkpoint (write `…tmp/`, rename); persist
  `config.to_dict()` and diff load-bearing fields; `world_size` first-class; per-rank shards declare
  world-size dependence.

---

## Family D — Contracts & correctness

### D1. Hidden positional / row-identity contracts instead of explicit keys  · [TRL/SELF]
Row identity through TRL's generate→shuffle→grad-accum-split is maintained *positionally*, with the
contract living in comments and stride assumptions. (TRL's padded-dict model invites this; making
row identity first-class is ours to fix.)
- `_chunk_id`/`_slot_index` 3-tuple indices + `ChunkIdDataset` + a re-implemented
  `get_train_dataloader` exist solely to thread *diagnostic* propensities (A16/C7).
- "All G completions share one `item_id`" assumed via `[:,0]` in **both** the τ² scatter and `p̄`
  (B6/B9); the G-contiguous stride is independently re-encoded in `GenerationBatchContext` and
  `_aggregate_grouped_outcomes` (A16/C9).
- M2's union-normaliser correctness is a **comment-only** contract at a call site 1000 LOC away (D12).
- `split_tensor_dict` **silently drops** tail rows if the leading dim isn't divisible by
  `steps_per_generation`, and **silently mis-slices** if any per-row key has a different leading dim
  (F1/A12).
- **Redesign rule:** one immutable `RolloutPacket` keyed by a stable `row_uid`; alignment asserted by
  `row_uid` before the loss; a single guarded merge helper enforces divisibility + uniform leading dim.

### D2. Silent-inert / silent-wrong failure modes (no fail-loud)  · [SELF/TRL]
Misconfiguration produces wrong results, not errors.
- Collapse-prevention silently no-ops if `set_collapse_prevention_trainer` isn't wired (the docstring's
  own example omits it) (A9), and again under Liger (unguarded, unlike replay) (A21).
- Compatibility checks are **skipped entirely if `grpo_config is None`** (A18); non-CISPO loss only
  *warns* (A19).
- Replay rows become **silently on-policy** if `old_per_token_logps` is ever absent (TRL's
  `detach()` fallback) — averted today by one unasserted line (D non-issue/A11).
- `age<0` replay rows silently dropped; no count (D10).
- **Redesign rule:** every load-bearing precondition is an assertion; features fail loudly when
  mis-wired.

### D3. Duplicated definitions / shadow-copies of one invariant  · [SELF/TRL]
- `_compute_loss` override **shadow-copies TRL's per-loss-type normalizer logic** that must track TRL
  in lockstep (A5).
- Two propensity computations: `compute_curriculum_probs` (diagnostic) vs `_curriculum_probs_for_batch`
  (live) (A29).
- `refit_history` re-implements `reject_unknown_keys` instead of the shared `_schema` validator (E15).
- vLLM token-vs-sequence mode encoded in **three** places (D8).
- **Redesign rule:** one definition site per invariant; never reimplement the inner optimiser's logic.

### D4. Unguarded dtype boundaries — correctness fp32-by-accident  · [SELF]
- No `.float()` at the policy→IRT boundary; α's small-denominator division runs in `irt_pred.dtype`,
  correct *only because* the IRT model happens to be fp32 (B8/B10). KL `log_prior_var` in `mu.dtype`
  (B13).
- **Redesign rule:** explicit fp32 IRT island; cast at the boundary; do α/Laplace/τ² in fp64 where the
  denominator is small.

### D5. Magic numbers / un-named thresholds gating behaviour  · [SELF]
- Buffer-sufficiency `>= 100` hard-coded in **three** places, unrelated to `item_refit_min_trials`,
  silently disabling refits at low throughput (E4/B18).
- `THETA_INVALIDATE_THRESHOLD = 0.1`, `_CACHE_STEPS = 100` (counted in *draws*, not steps) (C "cadence").
- **Redesign rule:** named, validated config; statistical gates measured in the statistical unit
  (effective trials), not row counts.

---

## Family E — Fidelity & scope

### E1. Paper-drift: silent semantic substitution of the specified math  · [SELF]
The code trains a *different* objective than the paper, silently.
- Curriculum `q = softmax(zscore(cᵢ)/temp)` instead of the linear Eq-9 `q=(1−ε)cᵢ/Σc+ε·D(i)` (the paper's floor is `εD(i)`, not the `ε/N` shorthand) — discards
  `cᵢ`'s scale (C13); plus uncertainty-adaptive temperature not in the paper (C14).
- Ability via MC-stochastic **VI** instead of closed-form **Laplace** (= ELBO solution; the code's own
  `_laplace_init_log_sigma` computes it) (B1).
- Warmup = `step ≥ reward_warmup_steps`, **no σ_θ term** at all (B19/E20).
- Online MIRT posterior uses the **diagonal** SEM, dropping the off-diagonal `aaᵀ` skill coupling the
  paper's `Σ_θ` requires (B14/B15).
- `unfreeze_discrimination` refits `aᵢ` on-policy → rotates the MIRT basis (paper-forbidden,
  unidentifiable for one learner) (C18).
- CISPO support test applied as symmetric `|log ρ|≤ε_high` when `ε_high` is a **one-sided raw ratio
  cap** (D2). IPW applied to the **training gradient** when the paper uses it diagnostic-only (C16).
- **Redesign rule:** kernels match the equations exactly; any deviation is a declared, defaulted-off
  ablation.

### E2. Not-in-paper mechanisms carried as first-class (accretion without payback)  · [SELF]
- `collapse_prevention` (620 LOC); `surprise_reweighting`; `exposure_cap`; `exclude_seen`;
  `diversity_penalty` (**default ON**, ~250 LOC + a collective/cycle, C11); `skill_targeting_decay`;
  `m5_geometry_aware` (extra bank pass, C20); online-discrimination-unfreezing.
- **Redesign rule:** core = the paper; experiments are opt-in leaves, default off, isolated from the
  hot path. *(collapse-prevention → opt-in leaf, per your steer.)*

### E3. Config god-object: toggle explosion + implicit cross-coupling + dead guards  · [SELF]
- **99 fields, 24 bools, ~240 validate-lines, ~15 cross-field constraints** (E8). Knobs gate multiple
  mechanisms: `curriculum_warmup` also defaults `collapse_prevention_warmup`; `reward_warmup_steps`
  flips M1/M2/surprise/σ together; `recency_half_life` gates ELBO *and* refit; `bayesian_effective_kappa`
  gates effective-trials *and* the resume check *and* a diagnostic.
- **~75 LOC** reject retired keys — pure migration scaffolding, dead on a clean slate (E9).
- **Redesign rule:** a small flat field set (the redesign lands 46, per DESIGN §17 — vs the old 99); one knob = one effect; no migration cruft.

### E4. TRL coupling: many private-method overrides + shadow-copied internals (framework-fragility)  · [TRL]
- **Six** TRL-private methods overridden (`_generate_and_score_completions`, `get_train_dataloader`,
  `_get_train_sampler`, `_get_per_token_logps_and_entropies`, `_compute_loss`, `_save_checkpoint`),
  **two already drifting** from the installed TRL, each a hard version dependency (A1-6).
- The pinned TRL **preserves** the override seams we touch (verified against the wheel source; the claim that
  "1.x rejects base classes / offers no extension contract" is false). It relocates vLLM sync and flips the
  vLLM default, but *adds* keys rather than removing the contract; the two-override surface is unchanged (with
  the `use_liger_kernel=False` and colocate-IS caveats).
- **Redesign rule:** exactly **two** overrides — `_generate_and_score_completions` on the stable output-key
  contract and `_get_train_sampler` on a pinned internal `RepeatSampler` contract; never override the loss; pin
  TRL hard; add source-signature tests so a bump fails in CI, not at runtime.

---

## 6. Verified-correct — preserve in the rebuild (do not regress)

The audits also found genuinely sound logic worth re-deriving rather than re-discovering:
- τ² **read-before-/update-after** ordering, binomial correction, and `max(0,·)` (B4); LOO mean truly
  within-group with correct `(G−1)` (B17); M2 `clip₅₋₉₅(|a|)/batch_mean` linear in `|a|`, reduced as
  sums (B "non-issue").
- `A^replay = r − p̃ᵢ(θ̂_t)` at **current** ability, pure IRT (no M1/group) (D non-issue).
- **Disjoint stores:** ability/τ² (fresh `ResponseBuffer`) vs replay (`RolloutStore`) — no leakage,
  architecturally separated (D non-issue/B16).
- All-or-nothing `old_logps` union write averts the on-policy trap; shuffle/split alignment is correct
  *given* the packet rides the same permutation (D non-issue).
- Per-rank store + world-size resume hard-fail guard; K==0 collective uniformity (D non-issue);
  `all_gather_variable_length` count-exchange is deadlock-safe (E/D).
- `confirmatory.py` bifactor mask: fail-closed, validated, **no rotation** — matches the paper (C19).
- Item refit: `b`-only, frozen `a`, anchored-L2 prior, transactional rollback (B25).
- `CalibrationLifecycle` 3-state status earns its place (cold-start ablation); `RefitHistory`'s
  verbatim-persist discipline (explicit flags, clone-on-ingest) is the *model* for the net-new
  live+vintage δ̂ ledger (E24/E26).

---

## 7. Can a TRL upgrade or a different library remove these issues?

Mapping the families to root-cause ownership answers this directly.

**~16 of the ~20 patterns are [SELF]** — our architecture. No library change touches them; the
redesign fixes them once. (A1–A5, B1, B3, C1, C2, D2–D5, E1–E3, and the embedding-FSDP break in B4.)

**Upgrade TRL 0.29.1 → 1.x? — YES.** The override seams (`_generate_and_score_completions` →
`output["advantages"]`/`["num_items_in_batch"]`/`["old_per_token_logps"]`, consumed by `_compute_loss`;
`_get_train_sampler`) are preserved across the upgrade; 1.x only *adds* vLLM-colocate keys
(`sampling_per_token_logps`, `importance_sampling_ratio`), it removes nothing. 0.29.1 is EOL and buys zero
stability while giving up the newer vLLM-colocate default and the FSDP/DeepSpeed consolidation.
MoE/expert-parallel remains future work in 1.x — that is the verl trigger, not a reason to avoid the upgrade.
Caveats: the two-level vLLM IS contract for replay, and `use_liger_kernel=False`.

**Switch to verl? — Fixes a few [TRL]/[SCALE] patterns structurally; not the [SELF] majority.**
- Fixes **E4** outright: `@register_adv_est` makes the advantage a *registered free function*
  (`compute_irt_advantage(token_level_rewards, response_mask, index, config)`) — **zero private-method
  overrides** (F3).
- Fixes the **rank-0 checkpoint OOM + MoE-EP checkpointing** (DCP sharded checkpoints with explicit
  expert-parallel dim) and **weight-sync at scale** (3D-HybridEngine reshards in-place, no full state
  dict) — the hard parts of B4/C2 at 30B+/MoE (F3/F5).
- Does **not** fix the [SELF] patterns (they'd recur in verl if rebuilt carelessly), and **weakens**
  curriculum (experimental sampler hook) and replay (no first-class buffer — DIY, as in TRL) (F3).
- Cost: Ray/HybridFlow infrastructure — a large step up in operational complexity for a research repo.

**OpenRLHF / NeMo?** OpenRLHF has good ZeRO-3 ergonomics but **weaker advantage extensibility** (edit
the experience maker, no clean hook) — worse than verl for this adapter seam. NeMo is the most proven
MoE-at-scale path but heaviest to extend with a bespoke psychometric advantage (Megatron internals) —
overkill for now.

**MoE landmines no framework owns (F5):** train/inference **router mismatch** biasing the importance
ratio, and the **load-balancing aux-loss fighting the RL gradient** (+ router z-loss for bf16). These
are framework-independent and must be addressed in the model/training config regardless of TRL vs verl.

### Verdict — the decision that makes the framework cheap

**Keep the IRT core framework-agnostic.** Everything in `catalog/measurement_state/prediction/
ability/mechanisms/rollouts` is pure and has *no* TRL import; only the thin `adapters/trl.py`
adapter touches TRL. The advantage kernels are pure and framework-free and are the part expected to carry over to
verl; replay admission, sampler semantics, loss-batch schema, normalization, and checkpoint integration are not
claimed portable until the verl adapter is actually built. Then:
- **Build on TRL + 2 overrides** (correct and minimal for the paper-scale dense runs), mandating
  `fsdp_state_dict_type=SHARDED_STATE_DICT` and owning the IRT-state checkpoint separately.
- **Re-evaluate verl the moment MoE-30B+ becomes a committed experiment** — porting is then a thin
  re-adapter (register the same kernel), because none of the [SELF] fixes depend on the framework.

This is the one structural decision that prevents the "stuck with unmaintainable, framework-welded
code" outcome: the method lives in pure, testable, portable modules; the framework is a replaceable
edge.

---

## Family G — the non-structural axis (validity / numerics / calibration / IS-bias / observability)

Families A–F are **structural** (ownership, DDP shape, persistence, contracts, TRL coupling). That scoping
misses four axes that matter for an experiments codebase — psychometric validity, IRT-estimation numerics,
offline-calibration correctness, off-policy IS-bias — plus silent-fallback observability. The redesign
dissolves **most** of this axis structurally (Laplace fixed-iters, point-estimate p̃ + σθ gate,
prior-regularized Σθ, DEMOTED-on-high-SE(a), bank clip, binary reward, fail-loud NaN, dense reduces,
`in_support` raw-ρ-vs-log-ρ, projected uᵀa, single-q propensity, full-state checkpoint). The residue below is
what the structure does not catch on its own; `TEST_PLAN.md` Gate 10 is the gate for it.

### G1. Scientific / psychometric validity  · [SELF]
- **Held-out leakage:** the §6.3 per-skill generalization gap and cross-dataset transfer need a held-out item
  set **excluded from the training curriculum**; a mask read by evals only, with no training exclusion, leaks
  the headline claim. → `catalog.held_out`, excluded from BOTH build_q bands.
- **MCQ / guessing floor** on 2PL (c=0) biases a/b/p̂; hard-gate or exclude MCQ (the domain is math-only, low
  risk, but the verifier handles MC — keep it a hard gate, not warn-only).
- **Self-bootstrapping** (using the run's own checkpoints as the calibration panel) violates panel
  independence and creates a curriculum→improvement→recalibration feedback loop — keep the panel independent.

### G2. IRT-estimation numerics  · [SELF]
- **Link parametrization** σ(aθ−b) vs σ(a(θ−b)): the intercept and difficulty forms differ for K>1 — pin ONE
  convention across calibration/prediction/ability.
- **Overdispersion:** the binomial τ² correction under-subtracts under extra-binomial noise → τ̂² inflated → α
  over-trusts the empirical mean; the variance-optimal α is optimal only at κ=1.
- **Capitalization on chance:** a posterior-SD filter on |a| (the DEMOTED state) is required, not optional;
  never square noisy â (linear |a| kernels).
- **Fisher/MIRT degeneracy:** near-singular I(θ) at unobserved skill dims — the prior in Σθ regularizes it
  (keep the prior; never invert raw I(θ)).
- **Two binomial divisors:** τ̂² uses /G (full group), α uses /(G−1) (LOO) — never unify; keep p̂(1−p̂) (model),
  not r̄(1−r̄), in the α denominator.
- **Discrimination sign folded by |a|** hides a mis-fit negative a_i (inverts M1/M3 for that item) — surface
  negative a_i (QUARANTINE), do not silently abs() it into "informative".

### G3. Offline calibration-pipeline correctness  · [SELF]
- **EM convergence:** gate on GLOBAL convergence, not just per-item — an oscillating global fit ships
  unconverged a/b silently.
- **Data lineage:** group panel records by `(model_id, item_uid)` across shards (don't drop sharded eval
  files); join by `item_uid`, never a natural-sort that coincides with cold-start-sort only for numeric ids.
- **Calibration artifact fingerprint:** hash content+gold+verifier AND pin the dataset version / item-set.

### G4. Off-policy IS-bias correctness  · [SELF / paper-accepted]
- The replay gradient is a **biased surrogate** (admission selection discards the highest-signal rejected rows;
  prompt-distribution staleness; b-drift eroding the current-ability advantage). The paper accepts this
  (inner-clip-only correction) and **diagnoses** rather than corrects — so `replay_drift` + the coupling
  diagnostic are load-bearing, not optional. Estimator-IPW (distinct from gradient-IPW) is a paper-omitted
  correction with a large measured θ̂ benefit at small n — surface the D/q divergence rather than silently drop it.

### G5. Silent-fallback observability  · [SELF]
- **Config values that silently defeat a mechanism:** `ability_update_freq=0`, cadence non-multiples,
  `cap<steps_per_generation`, a zero replay budget under use_replay — fail-loud in `validate`.
- **Un-counted soft rollbacks:** the per-item b-refit "keep previous b" path and any warn-and-continue emit a
  counter/metric (the redesign is otherwise fail-loud-fatal on NaN, which is correct).
