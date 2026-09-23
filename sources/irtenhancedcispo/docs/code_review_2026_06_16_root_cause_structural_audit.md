# Root-Cause Structural Audit — 2026-06-16

**What this is.** A root-cause re-framing of the structural campaign. The 2026-06-15 "exhaustive" audit
(a) under-counted the surface symptoms and (b) cataloged *symptoms*, not the *diseases* that produce them.
This doc reasons about the ROOT structural decisions, takes the **union** with an independent Codex
root-cause critique, and grounds the result in an exhaustive file-by-file scan. It supersedes the
"exhaustive/tree-wide/no-class-un-swept" completeness claims of the earlier
2026-06-15 structural audits (since removed), which were proven
unreliable as a checklist (a confirmed false-negative — rewards.py truthiness inside a "DONE" class — and a
confirmed false-positive — the build_response_matrix MCQ "live bug").

---

## 0. Prognosis — why the 2026-06-15 audit missed many issues (recall failure, evidence-backed)

From the session transcript (`756d934b-…jsonl`), the audit failed at RECALL in four compounding ways:

1. **Wrong bar.** Agents filtered by *"does this mis-branch TODAY?"* The campaign is future-edit-safety;
   almost everything is re-guarded today (that is *why* it is a refactor), so the target class was
   dismissed as "clean." The tree-wide truthiness agent's verbatim bottom line: *"every REAL is either
   re-guarded downstream or has no reachable falsy input today."*
2. **Self-contradicting carve-outs.** Each prompt said "NO blanket exclusion," then supplied one
   (*"a local list/set whose emptiness is unambiguous and intended"*, *"a single clean Optional is fine"*)
   — the exact template that waves through `if pred_letters:`.
3. **File-level bucketing.** The agent declared whole files clean by category: *"the numerical/tensor core
   … rewards.py … is clean — every truthiness site there is a genuine bool flag, an explicit comparison, or
   an unambiguous local"* (factually false: `if pred_letters` is `set|None`, `if question and` is
   `Optional[str]`, `if correct_value and` is `str`).
4. **No recall check; the synthesis trusted the verdicts.** Caller-tracing fixed false *positives*, never
   false *negatives*; the "completeness-critic" used the same bar; then the synthesis stamped "exhaustive"
   on top of agents that had skimmed.

**Harvest scale (what the session actually surfaced vs. what was documented):** Codex estimation deep
critique = 9 findings + 6 tree-wide pattern-classes; 5 deep-critique agents = the deep structural findings;
21 class-scan agents = **455 distinct file:line sites**. Documented in the master plan: ~26. The deep
classes are *mostly* captured but never verified for completeness; the mechanical classes are badly
under-counted.

**Method correction (exhaustive by construction).** Locate the complete candidate set by syntax (every
boolean context, every `=None` param, every `isinstance/hasattr`); adjudicate EVERY one by reading +
type-tracing (operand type stated, verdict stated); prove coverage by count-match (located == adjudicated
per file); campaign bar (a non-bool under truthiness is a finding regardless of today's mis-branch —
"re-guarded today" sets SEVERITY, never dismissal); no carve-outs; no file-level "clean."

---

## 1. The diseases behind the symptoms (Claude's independent root-cause pass)

The 455 sites and the named pattern-classes are SYMPTOMS. Underneath them is a small number of root
structural decisions that keep regenerating them. Ranked by leverage (symptoms dissolved).

### ROOT 0 (meta) — Accretion without re-drawing boundaries
M1–M5 + DDP + checkpointing + replay + calibration were each bolted onto whichever object was nearest,
adding a field / pointer / branch / `Optional`. Every symptom below is a fossil of that growth. The
campaign IS the belated re-architecting — but organized around symptom-classes (DIS-TRUTH, DIS-OPT), which
treats the rash, not the infection. *Consequence:* fixing symptoms without fixing roots ⇒ the symptoms
regrow with the next mechanism added.

### ROOT 1 — No single owner of the run's IRT state; it is a peer-mesh
The run state (model, estimator, buffer, abilities, replay clock, collapse state, calibration, refit
history) is scattered across `IRTGRPOTrainer`, `CurriculumGRPOTrainer`, the estimator, the coordinator, and
the callbacks, wired by mutual back-pointers.
- Evidence: six back-refs resolving to two roots (`trainer.py:1549,1723,1006-1007,926`,
  `curriculum_trainer.py:1012,327-328`, `callbacks.py:349-350`, `update_coordinator.py:37-38`); four setter
  families; `_replay_generation_step` owned on A (`trainer.py:407`) but written only by B
  (`curriculum_trainer.py:652`); `_collapse_prevention_state` owned on A (`trainer.py:394`) but produced /
  restored on B; estimator "owns" the buffer (`estimation.py:260,1144`) but item-refit reads it
  (`callbacks.py:910`), the coordinator commits it (`update_coordinator.py:94`), checkpointing serializes it
  separately (`checkpointing.py:1099`), and the trainer verifies external identity (`trainer.py:1378`).
- **Produces:** back-reference mesh, split-brain trainer, ownership inversion, split checkpoint
  orchestration, parallel-record protocols (no owner ⇒ no row object).
- **Re-architecture:** one owner — `CurriculumGRPOTrainer` *holds* an `IRTState` component
  (`self.irt = IRTState(...)`); estimators/coordinator/callbacks are pure functions/fitters over it;
  collaborators receive the one root they need as a constructor arg. `[deliberate]` (touches construction
  API); `[byte-identical]` subset = move the two inverted-ownership fields to their sole writer.
- **Leverage: highest.** Dissolves the mesh, the split-brain, ownership inversions, and most parallel-records.

### ROOT 2 — Framework-forced split construction leaks as runtime optionality
TRL needs `reward_funcs` at `__init__`, so the wrapper/callbacks/coordinator are built lazily via
`get_reward_function()` / `get_callbacks()` / `set_*()` *after* the trainer, leaving objects half-built and
wired later.
- Evidence: `_pending_shrinkage_state` deferred-construction (`trainer.py:387,1207-1216,931-933`); buffer
  constructed without `ability_dim` ⇒ `abilities: Optional` ⇒ coordinator manufactures empty tensors
  (`estimation.py:260`, `update_coordinator.py:192`); optional-default params back-filled
  (`curriculum.py:58`, `trainer.py:1068`, …); `irt_trainer` re-checked 3× (`callbacks.py:715,728,732`).
- **Produces:** deferred-construction, construction-invariant-as-optional, optional-defaults, re-checked
  collaborators, the setter families.
- **Re-architecture:** construct in `__init__` where operands exist; pass required handles as ctor args;
  wire forward edges once. Mostly `[byte-identical]` (prod order is fixed).

### ROOT 3 — Domain concepts are under-typed; invariants live in primitives + prose
A "response," "ability estimate," "routing decision," "uncertainty," "phase," "checkpoint section" are
carried as `dict` / `Optional[Tensor]` / raw `bool` / raw `str`. Because the TYPE does not hold the
invariant, EVERY consumer re-checks it. **This is the campaign's literal stated goal — the 455 truthiness
sites are the surface of ONE disease.**
- Evidence: 455 truthiness candidates tree-wide; replay-route sentinels (`curriculum_trainer.py:566-568`,
  `replay.py:164`); semantic aliasing of "uncertainty" (`estimation.py:1367,1455,1595` consumed
  `weighting.py:193`); parallel-records (`_last_call_state` `trainer.py:2101`; `estimation.py:737` /
  `callbacks.py:911`); prose-enforced write-order (`curriculum_trainer.py:610-613`).
- **Produces:** ambiguous truthiness, sentinel routes, semantic aliasing, parallel-records, prose-ordering,
  derived-facts-as-fields.
- **Re-architecture:** type the domain concepts (`ResponseBatch`, `AbilityEstimate`/named uncertainty
  variants, `RouteDraw`/`RoutingMixture` [already done for curriculum], typed checkpoint snapshots [already
  done], `FitResult`) so the invalid state is unconstructable. **Note the synergy with ROOT 1:** a single
  state owner naturally exposes TYPED batches, dissolving the parallel-records flavor for free.

### ROOT 4 — Mis-drawn model / estimator / buffer responsibility boundaries
The model is a thin param bag; the estimator does fitting AND shape-dispatch AND state-holding; the buffer
is owned by the wrong object.
- Evidence: estimators branch on `num_dims` / `a.dim()` (`estimation.py:580,633,1282,1543`) because the
  model exposes neither `ability_dim` nor `discrimination_matrix(item_ids)`; `MAPEstimator` built only to
  call `fit_ability_from_outcomes` (`eval_generalization.py:299`); VI↔MAP ~18 duplicated interface methods,
  no shared base.
- **Produces:** model-shape leak, estimator-owns-buffer, stateful-namespace, parallel-class duplication.
- **Re-architecture:** model owns shape (`ability_dim`, `discrimination_matrix`); estimator is a pure fitter
  (`fit(model, ResponseBatch) -> FitResult`); buffer is trainer-owned; `AbilityEstimator` base for the
  shared interface. Mostly `[byte-identical]`; the uncertainty-naming + freshness items are `[user]`.

### ROOT 5 — Metric production is not separated from sinks
- Evidence: `IRTMetricsCallback.on_log` reaches into ~8 private `_last_*` fields across 4 objects (2-hop
  reach-throughs); the Aim/JSONL divergence S5 partially addressed.
- **Produces:** god-aggregator reach-through, duplicated formulas across sinks.
- **Re-architecture:** producers write to the shared metric batch (`logs`); sinks are pure consumers
  (the Aim-as-sink treatment, extended to `IRTMetricsCallback`). `[deliberate]` / `[user]` where a formula
  moves.

### ROOT 6 — Mechanism & phase are re-derived, not resolved once into a typed plan (added by the Codex union, §4)
`IrtRunPlan` carries only coarse booleans (`run_plan.py:24`); `PhasePolicy.for_step` recomputes gates from raw
config every call (`phase.py:23`); `_current_phase` rebuilds per reward call (`trainer.py:1695`).
→ *Produces:* redundant conjuncts, optional-route args, re-derived warmup gates, config drift across
reward/sampler/replay/checkpoint/script. *Re-architecture:* `MechanismPlan` (config→plan once) + `StepPhase`
(runtime→typed phase). `[byte-identical]`. (Claude had this diffusely under R1/R3; Codex elevated it.)

### ROOT 7 — TRL integration scattered as subclass overrides, not confined to one adapter (Claude MISSED; from Codex, §4)
TRL private behavior is shadowed across `curriculum_trainer.py` (dataloader :421, loss/advantage :531/792/911),
`curriculum.py` (RepeatSampler mirror :1959), and resume special-cases (`callbacks.py:1992`, `train.py:1506`).
→ *Produces:* framework-drift risk, copied sampler invariants, scattered resume logic, private dict-key
protocols, unsupported-key guards. *Re-architecture:* one `integration/trl_adapter.py` — the only module that
knows TRL private names/version contracts. `[deliberate]`/`[bi]`. A layering root invisible from the catalog.

---

## 2. Symptom → root map (the harvest, re-indexed by disease)

| Symptom class (2026-06-15 catalog) | Root | Notes |
|---|---|---|
| Ambiguous truthiness (455 sites, under-counted) | **R3** | under-typing; severity LOW but pervasive |
| Optional-default disguised as required | **R2** | split construction |
| Redundant conjuncts | R2/R3 | derived state not typed |
| Sentinel routes / correlated Optionals | **R3** | route not a type |
| Back-reference mesh | **R1** | no state owner |
| Split-brain trainer | **R1** | state-holder vs TRL-driver |
| Ownership inversion (buffer) | **R1 + R4** | wrong owner + wrong boundary |
| Parallel-record protocols | **R1 + R3** | no owner ⇒ no typed row |
| Semantic aliasing ("uncertainty") | **R3 + R4** | one name, four types |
| Stateful-namespace objects | **R4** | fitter not standalone |
| Model-shape leak | **R4** | model lacks shape API |
| Parallel-class duplication (VI↔MAP) | **R4** | no shared base |
| God-aggregator metrics | **R5** | production ≠ sink |
| Re-derived mechanism/phase (per-step) | **R6** | run-plan not typed (added by the Codex union, §4) |
| TRL subclass overrides scattered | **R7** | framework integration not isolated (Codex union, §4) |
| Dead / write-only fields | R0 | accretion residue |

---

## 3. Strategic implication — the campaign's tier order is backwards

The campaign sweeps mechanical symptom-classes first (Tier 1: DIS-TRUTH/OPT/CONJ) and defers the root
re-architectures to last (Tier 3). From a root view this is inverted: fixing **R1** (one state owner) and
**R3** (type the concepts) *dissolves whole clusters of the 455 symptoms as side effects* — agent_21's own
words: collapsing the split-brain "dissolves Pattern-1, most of Pattern-5, and the shallow shims as side
effects." Sweeping the 455 symptoms first leaves the roots intact to regrow them with the next mechanism. **The
independent Codex pass (§4) corroborates this quantitatively:** its three highest-leverage root changes
"erase roughly two-thirds to three-quarters of the existing symptom catalog."

**Recommended re-sequencing (unified, with the concrete targets both passes converged on):**
1. **R1+R2+R7 — `IRTRuntime` + `IRTTRLAdapter`** built before TRL, IRT state injected as stable interfaces;
   `trl_adapter.py` becomes the sole TRL-private integration point. (Dissolves the back-ref mesh, split-brain,
   `_pending_shrinkage_state`, the setter families, and the scattered TRL overrides.)
2. **R3 (rows) — typed `ResponseRows`/`RolloutRows`** exchanged at every boundary. (Dissolves parallel-records,
   `_last_call_state`, replay-merge special cases, propensity side-channels.)
3. **R1+R4 — `IRTOnlineState` + estimator-as-fitter** (`fit(model, ResponseLog, prior) -> AbilityPosterior`);
   checkpoint serializes the aggregate, not scraped private fields. (Dissolves ownership inversion, buffer
   identity guards, reset scatter, DDP field-sync scatter.)
4. **R6 — `MechanismPlan` + `StepPhase`** resolved once. (Dissolves redundant conjuncts, optional-route args,
   re-derived warmup gates, config drift.)
5. **R3 (scalars) — `ItemBank` / `AbilityPosterior` / `PredictiveProbability`** typed. (Dissolves uncertainty
   aliasing, item-id/position confusion, point-vs-marginal errors.)
6. **R5 — `MetricEvent` producers/sinks.** (Dissolves the god-aggregator + Aim reach-back.)
7. **Residual mechanical mop-up** — the truthiness/optional/conjunct/hack symptoms the root fixes did NOT
   already erase (the recall-corrected §5 scan tags each to its root, so residue is visible).

Each root pass is its own design-doc + Codex #1 design consult + byte-identity-gated stage (most are tagged
`[byte-identical]`; the math interiors and the flagged method-bearing items are the author's call). This
is a larger program than the symptom-sweep campaign — it is the re-architecting ROOT 0 (accretion) has been
deferring. **It is the author's decision (a) whether to adopt the roots-first re-sequencing at all, and
(b) how far to take it** before the M1–M5 experiments, given the risk/reward of touching the trainer core
vs. the mechanical-sweep path the campaign was already on.

---

## 3a. Deep-finding harvest, indexed by root (the documented DEEP list)

Every deep structural finding from the 2026-06-15 harvest — Codex's estimation critique (C#) + the 5
deep-critique agents (A21–A25) + the master plan — re-indexed under the root it manifests. This is the
deep half of "the list, documented." (The mechanical half — 455 truthiness/optional/conjunct/hack sites —
is the recall-corrected file-by-file scan in §5.) Tags: `[bi]`=byte-identical, `[del]`=deliberate behavior
change, `[u]`=user/method-bearing.

**R1 — no single state owner (highest leverage):**
- Back-reference mesh: 6 back-refs / 4 setter families / 6 aliased attr names for 2 roots — A21-NewA
  (`trainer.py:1549,1723,1006-1007,926`, `curriculum_trainer.py:1012,327-328`, `callbacks.py:349-350`,
  `update_coordinator.py:37-38`). `[del]` (merge) / `[bi]` (move the 2 inverted fields).
- Split-brain trainer: `_replay_generation_step` owned `trainer.py:407` written `curriculum_trainer.py:652`;
  `_collapse_prevention_state` owned `trainer.py:394` produced/restored on B — A21-NewB. `[del]`/`[bi]` subset.
- Estimator-owns-buffer: `estimation.py:260,1144` but mutated `callbacks.py:910`/`update_coordinator.py:94`,
  serialized `checkpointing.py:1099`, identity-checked `trainer.py:1378` — C#1. `[bi]` → trainer `response_history`.
- "Per-step runtime snapshot nobody owns": PhasePolicy recomputed 4× (`trainer.py:1848,1919,2000,2172`) +
  ~8 `_last_*` diagnostic fields — A22-lead. `[del]`.
- `set_collapse_prevention_trainer` derivable back-ref — A21-1a `[bi]`; `_ddp.last_metrics` cross-owner write
  — A22-PC6; prediction-buffer split owner — A22-PC5; EmbeddingCallback reader-mutates-producer — A22-PC7.
- SkillTargetedSampler two-writer into base private cache — A23-F8; `_ability_sigma` two owners — A23-F9;
  CalibrationLifecycle single-owner-but-distributed-triggers — A24-G. all `[del]`.

**R2 — split construction → runtime optionality:**
- `_pending_shrinkage_state` deferred-construction (`trainer.py:387,1207,931`) — master DIS-CONSTR `[design]`.
- buffer-without-`ability_dim` ⇒ `abilities:Optional` ⇒ coordinator manufactures empties
  (`estimation.py:260`, `update_coordinator.py:192`) — C#3 `[bi]`.
- `_apply_result` `irt_trainer` re-checked 3× + coordinator mirror (`callbacks.py:715,728,732`) — DIS-CONSTR `[design]`.
- optional-default params ×8 (`curriculum.py:58`, `trainer.py:1068`, `curriculum_trainer.py:163`, …) — DIS-OPT `[bi]`.

**R3 — under-typed domain concepts:**
- 455 truthiness sites (under-counted → §5 recall-corrected scan) `[bi]`.
- `_last_call_state` 5-field dict → dataclass — A21-2a `[bi]`; M4 replay union hand-concat — A21-2b.
- `_num_generations None==G1` alias (4 sites) — A21-4a `[bi]`; `IRTTrainingState` one struct/two disjoint
  roles + 3 dead fields — A22-PC1 `[del]`; `num_dimensions>1 ≡ MIRT` (5 sites) → `is_multidimensional` —
  A24-A `[del]`; `_Density` protocol-without-object — A23-F7 `[del]`.
- semantic aliasing "uncertainty" (VI σ / MAP SEM / Laplace cov / samples) — C#6 `[u]`.
- sentinel routes: `CandidateEvaluation` never crosses a boundary → inline in `admit()` (A23-F2) — **tension**
  with S7 which ADDED it; `ReplayCycle` still live `curriculum_trainer.py:106` (master-plan "dissolved" is wrong).

**R4 — mis-drawn model/estimator/buffer boundaries:**
- model-shape leak `estimation.py:580,633,1282,1543` → model `ability_dim`+`discrimination_matrix` — C#9 `[bi]`.
- stateful-namespace `MAPEstimator` `eval_generalization.py:299` → `fit_map_ability` — C#4 `[bi]`.
- VI↔MAP ~18-method dup → `AbilityEstimator` base — C-plus `[bi]`; freeze/restore ×3 → `frozen_params` — C#5 `[bi]`.
- VI/quadrature mode split in `JointEstimator` (`calibration.py:508,757,1096,1268`) → strategy seam — A24-C
  `[u]`-adjacent/large (**conflict** with the campaign's byte-identical `CalibrationMode` enum — adjudicate).
- `_reject_unknown_keys`/`_require_keys` ×6 → `_schema.py` — A24-D `[bi]` clean win; 2PL≡MIRT `get_difficulty`
  override → base — A24-F1 `[del]`; `fit_item_parameters` refit decomp → `RefitBatch` — C-CC3B `[bi]`;
  `_ScoredState` VI (μ,ELBO) pairing — C-CC3A `[bi]`; freshness VI/MAP/PhasePolicy disagree — C#7 `[u]`;
  MAP dead-attribute interface-parity → `ResponseWeightingPolicy` — C#8 `[bi]`.

**R5 — metrics production ≠ sink:**
- God-aggregator `IRTMetricsCallback.on_log` reaches ~8 private `_last_*` across 4 objects (2-hop) — A22-PC2 `[del]`.

**R0 — accretion residue / dead:**
- `_last_route_draws` write-only ×11 — A23-F1 `[del]`; `_last_gathered_calibration` fossil — A22-PC3 `[bi]`;
  dead accessors `get_prediction_data`/`last_m2_stats` (A22-PC4), `EmbeddingCache.initialize`/
  `ResponseMatrix.from_dict`/`get_ability_uncertainty`/`get_skill_head_weights` (A24-E); `RefitHistory.num_dimensions`
  write-only — A24-B `[del]`; `ResponseBuffer.add` oversized-truncation dead guard (two overflow policies) —
  A23-F4 `[del]`; `_committed_state_dict` clone-of-clone — A23-F6 `[bi]`; E1/E2/E3 eliminate-by-construction
  (double-isnan, divisibility re-check, epsilon_high dup) — A21 `[bi]`; DIS-DEAD ~15 items — master plan.

**Confirmed clean (do NOT re-raise):** the hardened checkpoint decode/validate + paired schemas (A24);
IRTUpdateCoordinator, PhasePolicy-as-stateless-snapshot, DDP fingerprint, cooperative-error fold (A22);
the curriculum route dissolution + weighting single-owners + buffer two-tier discipline (A23); `point_p_hat`
vs `compute_posterior_averaged_p` is a real split, not aliasing. All math interiors are `[u]`.

*(This inventory predates the Codex union and indexes R0–R5. The two union-added roots are in §4: **R6**'s
evidence is the "PhasePolicy recomputed 4×" item above (under R1) + the `_num_generations` alias (under R3),
which Codex re-frames as one mechanism/phase-plan disease; **R7** is Codex-unique — the harvest's per-file
agents did not surface the cross-cutting TRL-override scatter. The 5th deep-critique agent, A25
[config/eval/collapse/utils/scripts], is folded into R0's "DIS-DEAD ~15 items" — its headline was the dead
`evaluation.py` diagnostics layer.)*

## 4. Codex independent root-cause pass — UNION (DONE 2026-06-16)

Codex (gpt-5.5, xhigh, read-only, ~13.5 min, 573K tokens) read all 38 scoped files + the method docs +
installed TRL/Accelerate source, UNPRIMED by §1. It named SEVEN root structural choices. The union: **5 AGREE**
with Claude's roots (often with sharper concrete targets), and **2 NEW roots Claude missed/underweighted** —
the value of the independent pass. Consult log `/tmp/codex_root_cause_critique.log`; prompt
`docs/coding_protocol/2026-06-16-root-cause-critique-prompt.md`.

### Codex's 7 roots ↔ Claude's R0–R5

| Codex root | Claude | Verdict | Codex's concrete target |
|---|---|---|---|
| C1 Split runtime ownership (2 trainers + backref mesh, from TRL `reward_funcs`-at-init pressure) | R1+R2 | AGREE | `IRTRuntime` built pre-TRL + `IRTTRLAdapter`; the `IRTGRPOTrainer` wrapper disappears |
| C2 Rows are not a domain object (parallel tensors + side-channel dicts) | R3 | AGREE | `ResponseRows`/`RolloutRows` exchanged at every sampler/reward/replay/buffer/checkpoint boundary |
| C3 Online IRT state fragmented; estimator owns the buffer | R1+R4 | AGREE | `IRTOnlineState` aggregate; `AbilityEstimator.fit(model, ResponseLog, prior) -> AbilityPosterior` |
| **C4 Mechanism/phase semantics not a typed plan** (`IrtRunPlan` coarse; `PhasePolicy` re-derived 4×/pass) | partial R1/R3 | **NEW → R6** | `MechanismPlan` resolved once + `StepPhase` produced per update |
| C5 Core concepts raw tensors/strings/dicts (uncertainty alias, item-id vs position, point vs marginal) | R3 | AGREE | `ItemBank`, `AbilityPosterior{mean,covariance,source}`, `PredictiveProbability{point,marginal}` |
| C6 Metrics god-aggregator + sink reach-back | R5 | AGREE | `MetricEvent` / `MetricProducer.collect` / `MetricSink.write`; owners publish, JSON/Aim pure sinks |
| **C7 TRL integration spread through subclass shadowing** (dataloader/sampler/loss overrides, resume cases) | — (MISSED) | **NEW → R7** | one `integration/trl_adapter.py` — the ONLY module that knows TRL private names/version contracts |

### The 2 roots the independent pass added
- **R6 — Mechanism & phase are re-derived, not resolved once into a typed plan.** `IrtRunPlan` carries only
  coarse booleans (`run_plan.py:24`); `PhasePolicy.for_step` recomputes gates from raw config every call
  (`phase.py:23`); `_current_phase` rebuilds per reward call (`trainer.py:1695`); `train.py` branches on
  run_plan + flags + sampler-presence + calibration separately. → `MechanismPlan` (config→plan once) +
  `StepPhase` (runtime→typed phase) consumed as nominal objects, not several bools + nullable collaborators.
  Dissolves redundant conjuncts, optional-route args, re-derived warmup gates, and config drift across
  reward/sampler/replay/checkpoint/script. `[byte-identical]`. *(Claude had this diffusely under R1's
  "per-step snapshot nobody owns" + R3; Codex correctly elevates it to its own root.)*
- **R7 — TRL integration is scattered as subclass overrides instead of confined to one adapter.** TRL private
  behavior is shadowed across `curriculum_trainer.py` (dataloader override :421, loss/advantage overrides
  :531/:792/:911), `curriculum.py` (RepeatSampler mirror :1959), and resume special-cases (`callbacks.py:1992`,
  `train.py:1506`). → one `integration/trl_adapter.py` owning the subclass + installed-version contracts; the
  rest of IRT sees stable domain hooks. Dissolves framework-drift risk, copied sampler invariants, scattered
  resume logic, private dict-key protocols, unsupported-key guards. `[deliberate]` (version pin) /
  `[byte-identical]`. **Claude missed this entirely** — a layering/boundary root invisible from the symptom catalog.

### Codex's target module graph (the concrete re-architecture both passes converge on)
- `domain/` — `ItemBank`, `ResponseRows`, `RolloutRows`, `AbilityPosterior`, `PredictiveProbability`,
  `MechanismPlan`, `StepPhase` (pure types, no TRL).
- `algorithms/` — VI/MAP fitting, item refit, weighting, curriculum scoring, replay admission, diagnostics
  (pure; never know TRL callbacks).
- `runtime/` — `IRTRuntime`, `IRTOnlineState`, `IRTUpdateCoordinator`, checkpoint encode/decode, DDP via
  `ddp.py` only.
- `integration/trl_adapter.py` — the ONLY TRL/Accelerate private integration point.
- `sinks/` — JSON/Aim/console consume `MetricEvent`s; never compute IRT metrics.

Ownership model (both passes agree): runtime owns state; estimators compute posterior updates; samplers own
only sampling state; replay owns rollout rows; checkpointing serializes runtime state; metrics flow outward
from owners; raw `torch.distributed` confined to `ddp.py` + coordinators.

### Codex's "shape-catalog-blind" classes + leverage + method-bearing flags
Classes a surface audit cannot see (Codex): construction-order debt; temporal side-channel dependency (reward
call writes state read later by advantage/replay/loss); checkpoint topology leak (schema mirrors object graph,
not domain state); protocol shadowing (R7); unit aliasing (R3); authority externalization (item-bank identity
outside its consumers); sink/producer inversion (R5). Codex's leverage claim — the 3 changes (IRTRuntime+adapter;
typed rows; IRTOnlineState) "erase roughly two-thirds to three-quarters of the symptom catalog" — independently
corroborates §3's roots-first strategy. **Method-bearing items Codex flagged for the author (do NOT redesign):**
M3/M5 posterior-averaged vs point scoring (`curriculum.py:602/850/1827` vs spec `m1_m5_principled_formulation.md:851`);
`m5_u_source` skill-vector construction (`config.py:413`, `curriculum.py:1413`); confirmatory dimension mapping +
held-out split (`confirmatory.py:30/196`); offline VI/MAP/quadrature + item-refit math (`calibration.py:336`,
`estimation.py:1656`); collapse-prevention ability-match weighting (`collapse_prevention.py:594`).

## 5. Recall-corrected mechanical scan (the proven-broken truthiness class)

Method: read each candidate's operand, type-trace it, adjudicate against the CAMPAIGN bar (a non-bool operand
under truthiness is a finding regardless of today's mis-branch; "re-guarded" → severity, not dismissal);
count-match per file. The 2026-06-15 agent declared the "numerical/tensor core … rewards.py … math_utils …
clean"; that verdict is FALSE. Recall-correction (worked, declared-clean leaf files):

- **rewards.py** — 7 sites, 4 missed by the agent AND the master plan: `:96` `if pred_letters` (frozenset|None)
  →`is not None`; `:100` `if question and` (Optional[str])→`is not None`; `:103` `if correct_value and` (str)
  →`!= ""`; `:56` `if not text and completion` (str+list); + plan-flagged `:159/:164` (Optional[list]), `:220`
  (str). All R3, byte-identical.
- **math_utils.py** — ≥10 sites the agent missed (lines 110-238 alone): `:119` `if not expected` (str→`==""`);
  `:131/:146/:151` `if not <parse-result>` (list→`len()==0`); `:163` `if not ga or not gb` (lists); `:182`
  `if not answer` (str); `:186/:190` `if text_match` (re.Match|None→`is not None`); `:226` `if not head` (str);
  `:213` `if not s` (Optional[str], boundary — borderline). (`:296-329` not yet adjudicated.) All R3, byte-identical.

**Confirmed recall hole:** two declared-clean leaf files alone hold ~14 missed truthiness sites — the failure
is real and pervasive, as §0 predicted. **Disposition (efficiency, not a silent drop):** the FULL per-file
count-matched adjudication of all 152 located candidates is a bounded, drift-proof, byte-identical mechanical
remedy-sweep — but **most trainer-core truthiness is DISSOLVED by the R1/R3 re-architecture**, so running the
exhaustive sweep BEFORE the root stages would re-touch sites the roots erase. Therefore: tag every site to its
root in §6; run the remedy-sweep on the **independent residual only** (leaf modules the roots don't touch —
`math_utils`, `rewards`, `config`/`utils` boundary checks) AFTER the root stages. The residual is mechanical;
the leverage is in the roots.

## 6. Reconciliation — the 455 harvested sites accounted for (no silent drops)

Every distinct site the 2026-06-15 agents flagged is dispositioned against the 7 roots:
- **Captured-in-a-root (the bulk).** Back-ref/ownership/parallel-record/split-checkpoint sites → R1; optional-
  default/deferred-construction sites → R2; truthiness/sentinel/aliasing sites → R3; model-shape/estimator/
  dedup sites → R4; metrics reach-through sites → R5; run-plan/phase re-derivation sites → R6; TRL-override
  sites → R7. The §3a deep-finding inventory IS this mapping for the deep half; the mechanical half maps by
  class (§2). A root fix dissolves its cluster; the recall-corrected §5 residual is what survives independently.
- **Confirmed clean — do NOT re-raise** (cross-verified by agents 22/23/24): hardened checkpoint decode/validate
  + paired schemas; IRTUpdateCoordinator + cooperative protocol + DDP fingerprint; PhasePolicy-as-stateless-
  snapshot; the curriculum route dissolution + weighting single-owners + buffer two-tier discipline; `point_p_hat`
  vs `compute_posterior_averaged_p`; `IRTDDPSyncState.enabled` vs `active`; metric_names; diagnostics.
- **Retracted — false positives, do NOT "fix":** `build_response_matrix.py:305` MCQ-prevalence guard (only
  ingests lm-eval samples where `doc` carries `question_type`); `train.py:667` "live bug" (reclassified to a
  byte-identical truthiness/fail-closed cleanup) — both in master plan §RETRACTED.
- **Method-bearing — author's call, NEVER self-adjudicated:** uncertainty semantics; freshness (VI/MAP/Phase);
  dual-p̂; M2 union normalization; VI/quadrature/EM math; M3/M5 scoring; m5_u_source; confirmatory mapping +
  held-out split; collapse ability-match weighting.

Completeness is now mechanical, not asserted: every harvested site is captured-in-root, confirmed-clean,
retracted-with-reason, or method-bearing — no silent drops.

---

## 7. Execution plan (the work, one root at a time)

Audit is complete (§0–§10: roots §1-§6, flow §8, charter §9, audit-completion register §10, finding→task ledger §11 —
all added through 2026-06-17). This §7 table is the STRUCTURAL-ROOT build (R0-R7); the non-structural fix-backlog from the
audit waves (#19-#27: config-validation, observability, TRL-tests, data-lineage, doc-fidelity, C1, validation-suite, perf)
interleaves with it — see the §11 ledger for the full finding→task map. The build is the roots-first re-sequencing of §3,
each root its own protocol stage (design doc → Codex #1 design consult → implement → I verify + Codex #2 → `simulate`
byte-identity gate), one fresh session per stage per the campaign cadence. Recommended order and risk:

| Stage | Root(s) | Change | Risk | Tag |
|---|---|---|---|---|
| A | R4-slice | `_schema.py` dedup (`_reject_unknown_keys`×6), `is_multidimensional`, base `get_difficulty`, dead-code deletes | LOW | `[bi]` |
| B | R5 | `MetricEvent` producers/sinks; god-aggregator → owners publish to `logs` | MED | `[del]` |
| C | R6 | `MechanismPlan` + `StepPhase` resolved once | MED | `[bi]` |
| D | R3-rows | typed `ResponseRows`/`RolloutRows` at every boundary | HIGH | `[bi]` |
| E | R1+R4 | `IRTOnlineState` + estimator-as-fitter; checkpoint serializes the aggregate | HIGH | `[bi]` |
| F | R1+R2+R7 | `IRTRuntime` + `IRTTRLAdapter`; collapse the two-trainer split; isolate TRL in `trl_adapter.py` | HIGHEST | `[del]`/`[bi]` |
| G | residual | recall-corrected truthiness/dead-code remedy-sweep on the leaf residual (§5) | LOW | `[bi]` |

Rationale for starting LOW→HIGH rather than leverage-first: the low-risk R4-slice/R5/R6 stages validate the
typed-domain approach and `domain/`/`sinks/` module moves on safe ground before the trainer-core surgery
(stage F) that the whole mesh hangs on. Stages D→F are the high-leverage core; each is `[byte-identical]` on
the training numerics (the `simulate` 154/154 oracle proves it) except the flagged `[del]`/`[user]` items.
Math interiors and the §4 method-bearing list are the author's call throughout.

## 8. Flow-layer findings (2026-06-17 deep-walk audit)

**Why this pass.** `AbilitySnapshot.invalidates` (`curriculum.py:92-113`) passed FOUR prior shape-audits because it IS
a "good shape" (a frozen typed snapshot), yet hid a reset-leaves-cache workaround, a threshold defeated in practice,
a value object failing the deletion test, and an `eq`/`hash` landmine. Shape-scans (sentinel/Optional/truthiness/dup
+ caller-trace) are structurally BLIND to the data-flow / lifecycle layer. This pass hunts that layer: 5 auditors
(Codex wide read-only + 4 breadth agents over orchestration / estimation / curriculum / model clusters + my
cross-cutting scans), worked example = AbilitySnapshot, five hunt-classes — (A) workaround-for-elsewhere,
(B) dead/defeated-in-practice, (C) apparatus-that-doesn't-earn-its-place, (D) latent landmine, (E) not-most-principled-form.
Every finding carries a data-flow trace (who writes / when / lifecycle), not a syntax match.

**Meta-lesson (now standing method):** a structural audit MUST run a flow-layer pass, not only shape/caller-trace
scans, or it misses this whole class — so the per-stage design doc now carries a subsystem flow-walk. The
**class-B "defeated-in-practice"** findings are HYPOTHESES pending a real-run cadence measurement; they cannot be
confirmed from static code and are tagged `[premise-unverified]`. `[verified]` = I personally traced it; `[agent-traced]`
= reported with a flow trace, pending my fix-time verification.

### 8a. MED — deep findings (good shape hiding a flow problem)

- **FL1 `[verified]` (R1/R5, class C/D)** — `IRTTrainingState` (`callbacks.py:155-183`) is a fictional "single source of
  truth": its two instances use DISJOINT halves — `IRTUpdateCallback._state` only the 3 counters
  (376-385/668-673/719-723/1149-1154), `IRTMetricsCallback._state` only the ECE buffers (1279-1280/1295/1424/1460) —
  so each instance carries a dead half. Fix: split into an `ECEPredictionBuffer` (metrics cb) + inline cadence counters
  (update cb). `[byte-identical]` → Stage B/E.
- **FL2 `[verified]` (R1, class A)** — drift cache has multiple owners: `cached_drift_mean/max` written by
  `maybe_capture_anchors` (conditional-zero, `calibration_lifecycle.py:118-120`), `recompute_drift` (`:137-138`), and
  `load_state_dict` (`:176-177`); on the embedding-resume timeline the `load_state_dict→recompute_drift` reconcile is dead
  (early-returns on `initial_difficulty is None`) and `maybe_capture_anchors` later zeros it. Fix: `recompute_drift` sole
  writer; capture calls it. `[deliberate]` (stale-window logging only) → Stage E / task #14.
- **FL3 `[verified]` (class C/B `[premise: deadness verified]`)** — `RefitHistory` draws `samples_per_retained_cycle=64`
  posterior samples + n/k accumulation every retained cycle, but at the default `diagnostic_freq=0` the consumers
  (coupling/learnability taggers, gate `callbacks.py:751`) never run; only `latest().b` is read ungated. Fix: gate
  sample-retention + n/k accumulation on `diagnostic_freq>0`. `[deliberate]` (no consumed value changes) → Stage E.
- **FL4 `[agent-traced]` (class B/C)** — `theta_samples` drawn on retained cycles even when the sole consumer (coupling
  diagnostic) is statically gated off (`_discrimination_statically_frozen`); producer retain-gate ⊋ consumer run-condition.
  Fix: align the retain gate with the consumer's. `[deliberate]` → Stage E.
- **FL5 `[verified]` (R1, class A/B)** — item refit has two sufficiency owners: a hardcoded global `len(buffer)>=100`
  (`update_coordinator.py:69`, `callbacks.py:1135`) AND the per-item `item_refit_min_trials` owner (`callbacks.py:937`).
  The magic `100` is the smell. **CAVEAT (my verification): the coarse global gate ALSO avoids the drain/aggregate COLLECTIVE
  on tiny buffers — so the fix is NOT a plain delete; make the coarse gate principled (or move the per-item check before the
  collective), preserving collective-avoidance.** `[deliberate]` → Stage E under DDP care.
- **FL6 `[agent-traced]` (class A/B, OFFLINE)** — `build_response_matrix.py` groups sample files by `model_id` only
  (`find_sample_files`, `:643`); multiple task/shard files per model are treated as reruns by `_select_best_file`, so
  dropped tasks silently shrink the item universe (the completeness gate never sees them). Fix: group by
  `(model_id, task_id)`, union per task. `[deliberate]` for multi-file inputs → calibration-pipeline pass (pre-Stage-E regen).
- **FL7 `[verified]` (class B/D)** — M4 replay can be enabled but admit zero rows forever:
  `cap_split = (replay_max_admitted_per_batch // steps_per_generation) * steps_per_generation` (`replay.py:259`) = 0 when the
  cap < `steps_per_generation`; `config.py:560` only checks positivity (default 256 is safe → a config-footgun). Fix: reject
  `replay_max_admitted_per_batch < steps_per_generation` in `_check_grpo_compatibility`. `[deliberate]` (invalid configs only)
  → Stage F / config-validation.

### 8b. LOW — latent / mechanical / dead-code

- `[verified]` **class-D `eq`/`hash` landmine** — tensor-bearing frozen dataclasses (`AbilitySnapshot`, `_DistributionDensity`,
  `_RouteDraw`, `TrainerStateSnapshot`, `ReplayCycle`, `RefitCycleRecord`) AND NamedTuples (`PosteriorSnapshot`,
  `AbilityFitResult`) auto-generate `__eq__`/`__hash__` that crash on tensors; latent (carriers, not compared). Uniform fix
  `eq=False`. → Stage G.
- `[agent-traced]` `count_parameters` (`irt_models.py:343-385`) classifies item-vs-predictor by substring-matching parameter
  NAMES → AIC/BIC; the `else→item_params` fallback silently miscounts a future param. → model stage.
- `[agent-traced]` `get_difficulty_param`/`get_raw_discrimination_param` (`irt_models.py:269-324`) are UNGUARDED (unlike the
  `.difficulty` properties); MIRT's `_difficulty=None` placeholder makes the dead `else` return None silently; 2PL/MIRT
  asymmetry. → model stage.
- `[verified]` MAP accepts `use_importance_weighting`/`recency_half_life` but overwrites them in `__init__`; dead for MAP refit.
  → Stage E / config.
- `[agent-traced]` `CurriculumDataLoaderMixin.set_curriculum_step` reads `self._irt_trainer`, absent from the mixin's declared
  contract (only the concrete subclass supplies it). → Stage F.
- `[agent-traced]` `_e_step_vi` (`calibration.py:811-819`) materializes the dense (R,I) matrix every E-step, defeating the
  ragged design `_e_step_1d` uses (OFFLINE). → calibration pass.
- `[agent-traced]` `ReplayCycle.fresh_old` reuse fast-path never binds on the default math path (doc-only). → Stage F.
- **Dead-code cluster** (zero prod readers, verify-at-fix-time): `EmbeddingCache.get_stats`+`EmbeddingCacheStats`+
  `last_refresh_step=-1`; `get_raw_statistics` (3-tuple); sim-only `compute_marginal_probs`; `_last_route_draws`; rollout-store
  `store_index`/`is_empty`; already-tracked `_last_gathered_calibration` fossil (A22-PC3). → Stage G remedy-sweep.

### 8c. CAUTION — NOT a cleanup

The **M3 probability cache** (`curriculum.py`) is woven into the DDP post-`all_reduce` timeline (invalidation placed after
the sync so all ranks drop stale cache together; recompute pinned to that barrier so ranks build item distributions from
byte-identical `_synced_counts`). The `AbilitySnapshot`/Form-B work (task #15) that touches it is therefore DISTRIBUTED-LOGIC,
not a byte-identical drive-by — folded into task #15.

### 8d. Disposition

Flow-layer findings are ADDITIVE to the shape/root register (§1-§6), not a replacement. They fold into the existing A–G
stages by root (FL1→B/E, FL2/3/4/5→E, FL6→calibration-artifact pass, FL7→F/config; LOW tail→G + model/calibration stages) +
tasks #14/#15. No new stage; the flow-layer walk is now a STANDING part of each stage's design doc. Source: agent logs +
`/tmp/flow_audit_codex.log`; task #16.

## 9. Audit-axis charter — the complete dimension set (the definition of "done")

We kept "discovering" because each pass was ONE lens; **completeness is covering the AXIS SET, not depth on one axis.**
This is the finite set (Claude's 8 + Codex's meta-audit, merged 2026-06-17). Auditing is "done" only when each STATIC
axis has had one pass AND the RUNTIME regime has run. Both passes independently concluded the deeper cause is a
**static-analysis ceiling**: DDP deadlocks, bf16 overflow, allocator peaks, torn checkpoints, resume drift, and
multi-day metric decay exist only under runtime schedules + real payloads — static reduces the search space, the
runtime regime closes it. (`S`=static-checkable, `R`=runtime/instrumented/profiling/fault-injection.)

**DONE (structural/static):** shape-layer ✓ · root-structural R0-R7 ✓ · flow-layer (§8) ✓ · Wave-1 static — all 14
axes to their static limit (§10: 1a #9/#4/#8 · 1b #2/#7/#10/#12 · 1c #3/#5/#6/#11/#13/#14) ✓

**REMAINING — by impact on long DDP paper runs:**

*Correctness-at-scale (mission-critical):*
1. **Launch/Topology contract** `[S+R]` — does the paper command launch the intended world-size/backend/precision?
   **RESOLVED (user 2026-06-17):** `run_numinamath_experiment.sh:137` uses `python` (single-rank) BY DESIGN — it
   is the single-GPU **dry-run** harness; real multi-GPU runs launch via `torchrun` directly (CLAUDE.md:62), and
   the code has full `world_size` handling. (`accelerate_ds_zero2.yaml` unreferenced/stale — DeepSpeed
   out-of-scope-by-design.) Residual hardening (optional, low-cost): echo the resolved `world_size` loudly at
   startup so a mis-launch of the REAL experiment cannot silently single-rank. The axis itself still needs its
   runtime smoke (does `torchrun --nproc_per_node=N` actually map N ranks/GPUs as intended).
2. **DDP collective liveness & scale** `[S+R]` ✓static (Wave1b: C1 6× drain-gather peak; no static hang) — 8/16/32 ranks,
   empty/skewed payloads, memory envelope (`ddp.py:224` var-len gather, `update_coordinator` 6 gathers, replay gathers).
   Oracle tests small-scale only; OOM ceiling NEEDS the Wave-2 soak.
3. **Checkpoint atomicity & crash-resume** `[S+R]` ✓static (Wave1c: A-4 silent-corrupt-resume + A-2 torn-write, both
   HIGH, both found statically → #14) — partial dirs (`irt_state.pt` before `rollout_store_rankN.pt`), bare `torch.save`
   (`checkpointing.py:832/1135`); kill/restart exactness + truncated-binary fault-injection NEED the Wave-2 regime.
4. **Numerical envelope/precision** `[S+R]` — bf16/fp32/fp64, overflow, finite guards, estimator stability
   (`exp(seq_log_rho)` `replay.py:144`, SNIPS tiny-propensity `estimation.py:531`). Past: S6 float32 IPW drift.
5. **Determinism & trajectory reproducibility** `[S+R]` ✓static (Wave1c: B-1 set_epoch-reseed contract untested;
   B-5 unseeded init overwritten-on-supported-paths; `deterministic:true` needed for bitwise) — same-seed,
   resume-vs-uninterrupted, rank-count invariance, vLLM-vs-native gen. CPU-trajectory covered; paper-scale launcher
   determinism is not.

*Efficiency & config:*
6. **Performance/memory/sync hotspots** `[S+R]` ✓static (Wave1c: 12 statically-decisive hazards — hot-path `.item()`/
   `.tolist()` syncs + O(bank) recomputes/dense-all-reduces; magnitude = Wave-2) — O(bank) reductions (`weighting.py:479`
   two `num_items` float64 all-reduces), CPU↔GPU syncs, allocator peaks. Past: S8 2× broadcast peak.
7. **Effective config matrix** `[S+R]` — post-resolution combinations (replay×emb×resume×DDP);
   `validate_config_matrix.py` covers `IRTConfig` construction but excludes embeddings + runtime resolution.
   Past: M4 zero-admit, MAP dead-knobs.

*Data & science (paper validity):*
8. **Data & artifact lineage** `[S]` — response-matrix → calibration → training item identity, `_binarize`
   thresholds, duplicate-id last-win, reward-parser version, resume-dataset identity. Past: build_response_matrix multi-file.
9. **Scientific/statistical validity** `[R]` — IRT identifiability, overdispersion, MCQ contamination, partial-credit,
   shrinkage, skill-targeting validity, calibration-quality sensitivity. "Code correct but the PAPER CLAIM biased" —
   arguably the most important axis for an experiments codebase; **Claude's meta-pass MISSED it entirely.**

*Maintainability & ops:*
10. **Vendor/API drift** `[S]` — TRL/Accelerate private-API reach (mirrors `_buffered_inputs`, wraps gen output keys).
11. **Observability/alertability** `[S+R]` ✓static (Wave1c: A1-A9 — NO skip/rollback counter exists; A7 stale-diagnostic
    re-emit; A4 silent discrimination re-freeze; dead-series-on-failure) — long-run failures becoming actionable signals
    vs warnings swallowed (reporting-only diagnostics swallowed on failure `callbacks.py:765`).
12. **Test fitness/mutation/gate** `[S+R]` — do tests catch mutations + are they gated (`test-suite-audit` instrument).
13. **Comment/doc fidelity** `[S]` ✓DONE (Wave1c: B1-B4 — incl. NEW M4→M5 preconditioner lie in 2 hot files + CLAUDE.md;
    2 pre-flags REFUTED as accurate) — operator/paper-affecting comment lies. → doc-fidelity task.
14. **Artifact trust/loading safety** `[S, low]` ✓DONE (Wave1c: ~40 sites, all low-risk private-run; 6 production loaders
    = trust boundary if ever externalized; `weights_only=False` REQUIRED — config dataclasses). NO fix in scope.

**Highest-leverage moves:** the STATIC pass is now complete across all 14 axes (§10 Waves 1a/1b/1c) — every axis has had
one static pass; the `✓static` tags above mark what each found and what it leaves to runtime. The single biggest
remaining move is the regime that closes the `[R]` halves of #2-#6 + #9 + #11 at once — a **2/4/8/16-rank instrumented
short run** (NaN/Inf tripwires + profiler + config-matrix + a kill/restart) that ALSO converts the §8 `[premise-unverified]`
hypotheses + the #6 perf-magnitude + A-3 truncated-binary fault-injection into measurements (task #17). The static
findings are now individually tasked (§10 dispositions → task list). Source: `docs/coding_protocol/audit_logs_2026_06_17/`.

## 10. Audit-Completion Program — findings register (§9 axes; task #17)

Each axis: me deep + Codex/agents under a sharp mandate, findings VERIFIED before landing here. `[V]`=I verified;
`[E]`=agent empirically probed (loaded artifacts / ran probes); `[A]`=analytical, needs a run to confirm.

### Wave 1a (2026-06-17)

**#9 Scientific/statistical validity** (Codex; `/tmp/axis9_scientific_validity_codex.log`). The code implements the
2PL/MIRT math and is validity-AWARE (frozen online discrimination, item-ID alignment, confirmatory mask for M5,
IPW/EMA), but does NOT by itself establish psychometric validity.
- **HELD-OUT LEAKAGE `[V]` (paper-critical)** — `held_out_skill_mask` is built + persisted + read ONLY by the post-hoc
  evals; NO training/curriculum path excludes held-out items (Phase-4 "curriculum held-out exclusion" deferred). Any
  held-out/zero-shot generalization claim is LEAKAGE unless excluded externally. FIX: wire curriculum exclusion, or
  fail-loud-require external. [DECISION PENDING USER.]
- **MCQ contamination `[V]`** — 2PL has no guessing param (c=0); MCQ exclusion is a subsample DEFAULT + warn-only check,
  not a hard gate. If MCQs pass, the ~1/n_options floor biases a/b/p_hat → M1/M2/M3/M5. FIX: fail-hard on MCQ for 2PL.
- **VALIDATION-REQUIRED `[A]` (the larger deliverable):** identifiability (rotation/anchoring), partial-credit→binary,
  overdispersion/κ, shrinkage at small-N, M5 selection feedback-loop, calibration-error amplification — HYPOTHESES
  needing simulations/ablations (Codex's verdict). → a
  VALIDATION SUITE deliverable (Wave-2 sim regime + `validate_*.py`); the paper's validity evidence, not a code bug.
- **Update 2026-06-19 (this phase advanced §9):**
  - *Held-out leakage* → **FIXED** (`c6e2f5f`, #18): curriculum sampling now excludes held-out items.
  - *MCQ contamination* → **SETTLED, no fail-hard needed** (efficacy study Sim C): empirical guessing-floor ≈0.05 (not 0.25) → 2PL fits adequately (c≈0 violation mild); `docs/calibration_efficacy_study_2026_06_19.md`.
  - *Calibration-error amplification + calibration-quality sensitivity* → **SETTLED** (Tier 2a): M1–M5 retain 63–90% of oracle benefit under realistic calibration degradation. Calibration regenerated paper-ready (converged 2PL + 7-dim confirmatory MIRT); convergence criterion fixed (`4d03350`).
  - *Overdispersion/κ* → **SHARPENED to a concrete finding (no longer a bare hypothesis):** the ability posterior already assumes overdispersion (`bayesian_effective_kappa=0.5` → `effective_trials=G·0.5`, checkpoint-load-bearing) while M1's baseline assumes κ=1 (`weighting.py:531` floor `p̂(1−p̂)/G`; `:809` `α=τ²/(τ²+p̂(1−p̂)/(G−1))`). Predicted bias: τ̂² inflated → α too high → baseline over-weights the noisy LOO mean. **Method-bearing → user** (fix = consistent effective-trials in τ̂²/α). Queued Wave-2 **A2** (measure the bias).
  - *Identifiability* (7-dim rotation/anchoring) → queued Wave-2 **A1** (7-dim confirmatory MIRT regenerated + converged; per-loading SE/stability is the open measure). *Shrinkage at small-N* → queued Wave-2 **A4** (prior re-tuning).

**#4 Numerical envelope** (agent, empirically probed). Verdict: UNUSUALLY WELL-DEFENDED (float64 at every ρ/exp/variance/
DDP-reduction boundary; SNIPS self-normalize + soft_saturate IPW bound [0.1,10]; recency age-0=weight-1; one-pass
variance float64+floored; sigmoid-saturation→0 propagates correctly; transactional NaN-rollback on VI/MAP/refit).
- **M5 `_precondition` rank-deficient amplification `[V/E]` (LOW)** — `curriculum.py:1469-1488`; ridge is RELATIVE
  (`1e-6·mean(diag(I))`, confirmed) → a never-observed skill amplifies ~1.6e5× → after L1 renorm ~99.7% of M5 targeting
  mass on the skill the bank CANNOT inform (finite, not NaN; silent semantic collapse). Non-default (m5_geometry_aware).
  Cross-links #9's M5 feedback-loop. FIX: absolute ridge floor, or drop unidentified dims. `[deliberate]`
- **DO-NOT-RE-RAISE (verified-safe; skip next numerical pass):** replay `exp(seq_log_rho)` float64; SNIPS `1/(p+1e-8)`
  self-normalized; item-refit IPW soft_saturate-clamped; recency normalization; one-pass variance float64+floor;
  sigmoid saturation→0; DDP reduce-sums-not-means; KL exp-overflow (needs `prior_std<1e-15`, validated out).

**#8 Data & artifact lineage** (agent, verified vs on-disk npz + checkpoints). Identity machinery STRONG on resume
(fingerprint + set-equality + persisted item_ids, all pre-mutation); current numeric-only single-file artifact is
internally consistent. Latent traps (dodged by current data shape, real on re-runs):
- **Multi-file/task response-drop `[E]` (HIGH-if-sharded)** — `_select_best_file` keeps ONE file's responses per model;
  sharded/per-task eval files silently dropped (only metadata unioned). FIX: union responses across a model's files.
- **Builder-sort vs cold-start-sort divergence `[E]` (MED→HIGH)** — `_item_sort_key` natural-sort vs `train.py` cold-start
  sort coincide ONLY for numeric-only ids; diverge for prefixed/zero-padded ids → silent wrong param mapping on the
  cold-start path. FIX: single-source the ordering contract + a mixed-id test.
- **Calibration checkpoint has NO fingerprint `[E]` (MED)** — fresh-start relies on item-id set-equality only; same-id
  content drift across calibration-vs-training datasets unguarded (resume IS guarded). FIX: persist + compare the
  calibration dataset fingerprint at fresh-start load.
- LOW: on-disk `calibration_{2pl,mirt}` artifacts stale (fail-closed; runner regenerates); two byte-identical
  `_derive_item_key` copies (test-pinned, rot-risk).

**Disposition:** held-out leakage + MCQ → validity-hardening (decide first); validation-required set → Wave-2 sim regime
+ `validate_*.py`; numerical F1 → M5/curriculum stage (task #15-adjacent); data-lineage traps → calibration-pipeline
pass (pre-Stage-E regen). Wave 1b (axes #2/#7/#10/#12/#13/#14) + Wave 2 (runtime capstone) pending.

### Wave 1b (2026-06-17)

**#2 DDP collective-liveness (static).** NO static-confirmed hang/rank-divergence — the cooperative protocol holds
everywhere (validates S2/S3). Residue is scale/memory:
- **C1 `[V]` (HIGH, scale)** — the IRT response-drain does SIX concurrent `all_gather_variable_length`
  (`update_coordinator.py:199-204`), each padding to `world_size × max_pending` (`ddp.py:240-250`; one straggler makes
  ALL ranks pad to its size). Transient peak ≈ `6 × world_size × max_pending` on the NCCL device, bounded by nothing →
  OOM→NCCL-hang at 16/32 ranks under skew. FIX: pack the 6 into one `(N,k)` gather, or flat-gather to `sum(counts)`. OOM
  ceiling NEEDS the Wave-2 soak.
- C2 ECE gather `[E]` (same `world_size×pad` shape, lower); one asymmetric-raise path (rank-0 `accumulate_observations`) NEEDS-soak.
- DOC-FIX: `ddp_contract.md:131` says the grouping MIN-reduce is "at train end" — it's per-batch (`_aggregate_grouped_outcomes`). Stale label.

**#7 Effective config-matrix (Codex) — the silently-defeated-config class, 9 findings.** All fix via config-time validation /
fail-loud-at-startup (byte-identical on valid configs). HIGH: (1) M4 replay admits with stale/prior ability while fresh
rows stay vanilla (admission doesn't check `ability_is_fresh`) — contradicts the M4 same-baseline contract `[not-bi]`;
(2) `cold_start_items=True` + `item_refit_freq=0` → item mechanisms deferred forever; (3) `[V]` `ability_update_freq=0`
(valid "disable" value; `config.py:547` only checks ≥0) silently defeats every ability-dependent mechanism. MED-HIGH:
(4) embedding-only validates but trains as plain GRPO (`any_irt_active` excludes embeddings); (5) M5 zero-route
(`skill_targeting_ratio=0` / `exploration=1` / `decay≤warmup`). MED: (6) confirmatory MIRT not config-enforced (late
trainer-construction fail); (7) `warmup≥max_steps` → mechanism no-op whole run; (8) embedding-refresh × FSDP/ZeRO-3
late-fail (FSDP out-of-scope, low relevance); LOW: (9) MAP accepts dead `vi_*` knobs. → a config-validation hardening pass
(extends the earlier config-boundary pass with CROSS-FIELD guards). Codex confirmed NO new M4 IS-level defeat via the launcher.

**#10 Vendor/API drift (verified vs installed `trl 0.29.1` / `accelerate 1.12.0`) — the concrete evidence for root R7.**
~5 SILENT MIRRORS of TRL internals held together by the `trl<0.30` pin: D1 `compute_gap_penalty` mirrors TRL's 7-loss-type
`_compute_loss` normalizer; D4 dataloader + D5 `RepeatSampler` mirrored verbatim; C1 `resolve_steps_per_generation` mirrors
`GRPOConfig.__post_init__`; C5 `[V]` our advantage override assumes TRL always re-centers (`grpo_trainer.py:1907` confirmed);
S3 IPW alignment assumes Accelerate `BatchSamplerShard` shards contiguously → silent wrong IPW. All fail SILENTLY on a
within-range TRL change. FIX: contract tests pinning each mirror against installed TRL (`tests/test_off_policy_replay_plan_contracts.py`'s
TRL-behavior tests are the exemplar — KEEP) + the R7 single-adapter confinement (Stage F). Minor: S1 `_save_checkpoint` dead `**kwargs`.

**#12 Test-suite fitness (refinement-filtered; self-refuted pessimism).** Suite is STRONG: no rot/drop (counts match), no
stale goldens (simulate recomputes), M1/M3 math hand-pinned, DDP M1-tau²/ability/exposure parity-tested with real
disjoint-data 2-process gloo. Real gaps:
- **M2 discrimination-stats: NO different-data DDP parity test `[V]` (MED)** — M2 made batch-global under DDP but only
  single-process tests; a pre-averaging regression passes all tests + silently changes the paper's M2 loss-scale/std/ESS.
  FIX: `test_m2_ddp_matches_single_gpu` (mirror the tau² parity). The one real DDP-test gap.
- Stale contract `tests/test_off_policy_replay_plan_contracts.py` ("before production replay exists"; M4 shipped) — ~9/145
  tests exercise replaced prototypes; KEEP the TRL-behavior tests (load-bearing per #10), clean/relabel the prototypes.
- Oracle blind spots: replay × MAP and replay × M5 NEVER crossed (AST-verified), both valid configs `[user — confirm in plan]`.
- 3 cheap pins missing: IPW inversion direction (1/p ratio 5:2:1); recency tie-handling (duplicate steps); truncated-`.pt` +
  missing/corrupt per-rank rollout-store fail-atomic (resume robustness).
- REFUTED (do-not-re-raise): DDP-parity-is-same-data (it's disjoint); M2-`p(1-p)`-not-caught (it is); collective-order-assertion-missing (NOT-finding).

**Wave 1b static COMPLETE** (#2/#7/#10/#12). #13/#14 closed in Wave 1c below.

### Wave 1c (2026-06-17) — closing the static pass (#3/#5/#6/#11/#13/#14)

Launched after the "wave 1 is only that?" recalibration: earlier waves punted #3/#5/#6/#11 wholesale to "runtime" when
each has a static-findable half, and deferred #13/#14. These three scans complete the static pass. (Logs preserved:
`docs/coding_protocol/audit_logs_2026_06_17/wave1c_*.log`.)

**#3 Checkpoint atomicity & #5 crash-resume determinism** (agent; verified-in-code by me). Resume IDENTITY machinery is
strong; the WRITE/RESUME ROBUSTNESS has two real defects:
- **A-4 `[V]` (HIGH — silent corrupt resume)** — `_save_checkpoint` (`curriculum_trainer.py:1081`) writes HF files
  (model/opt/sched/RNG) via `super()._save_checkpoint` FIRST, then `irt_state.pt` (:1119), then rollout stores (:1138).
  A crash in the HF-done→irt_state.pt window leaves a dir that LOOKS resumable (HF `trainer_state.json` present) but
  `restore_irt_from_checkpoint` (:1160) treats a missing `irt_state.pt` as a WARNING + "start IRT from scratch" → fresh
  IRT state (cold M1 baselines/τ²/ability/buffer/refit-history) grafted onto a step-S policy, NO crash. Risk asymmetry
  is BACKWARDS: the rollout store (less critical) HAS a `required` guard (:1174); `irt_state.pt` (primary state) does
  not. FIX: required-guard — HF-complete + IRT-active ⇒ `irt_state.pt` mandatory (mirror the rollout-store guard). [→#14]
- **A-2 `[V]` (HIGH — torn writes)** — `irt_state.pt`/`irt_model.pt`/`rollout_store_rankN.pt` are bare `torch.save`
  (`checkpointing.py:832,1135`, `trainer.py:1319`); NO temp+`os.replace`+`fsync` anywhere (grep-confirmed: no atomic-save
  helper exists). Crash mid-write → truncated file. FIX: shared `atomic_torch_save` (temp+fsync+atomic rename). [→#14]
- **B-1 `[E]` (MED — set_epoch contract untested)** — per-epoch reseed relies on Accelerate propagating `set_epoch` to
  the IRT sampler; 0 repo call sites (agent CORRECTED its own "never called" worry → Accelerate DOES call it, verified in
  installed source), but the contract is untested + breaks silently on a wrapper-nesting change. PIN with a test. [→tests]
- A-3 `[A]` (MED): decode-before-mutate is correct-by-reading (`load_irt_checkpoint_inplace` decodes fully before
  `load_state_dict` :1371) but has NO truncated-binary fault-injection test → Wave-2 [→#14]. B-2/B-5 `[V]` (LOW): bitwise
  repro needs `deterministic:true` (default False; document); `torch.randn` init unseeded but overwritten on every
  supported path (cold-start only). REFUTED (verified-safe): VI `_update_count` IS checkpointed (resume matches); DDP
  reduce-sums-not-means; no wall-clock/glob ordering dependence.

**#6 Performance/memory/sync hotspots** (Codex; 12 findings, ALL `[S+R]` — hazard statically decisive, Wave-2 ranks
magnitude). Recurring shape: hot-path CPU↔GPU syncs (`.item()`/`.tolist()` per batch/step) + O(bank=40,927)
recomputes/dense-all-reduces where few items changed. Top: (1) curriculum `.tolist()` syncs on gen path
(`curriculum.py:177,258,1063,2078`); (2) M3 full-bank slope scan + diagnostic `.item()`s (`:602-897`); (3) M2
`compute_discrimination_weights` rebuilds full-bank + quantile + DDP reductions per advantage batch (`weighting.py:342`);
(4) `_update_tau_squared` dense float64 `(num_items,)` all-reduce for a few touched groups (`:479`); (5) drain
`get_pending_raw_statistics_with_trials` allocates 5 full-bank tensors (`update_coordinator.py:274`); (6) reward/adv
`.item()`s + per-batch ECE `.cpu().tolist()` at `log_freq:1` (`trainer.py:1993-2301`,`callbacks.py:1264`); (7) VI scalar
checks/`elbo.item()` inside the optimizer loop (`estimation.py:715`); (8) item-refit per-step full-batch finite-checks
(`callbacks.py:892`,`estimation.py:1656`); (9) replay double-pad/re-forward peak (`replay.py:235-520`); (10) store-admit
`.cpu()` per-row on hot path (`rollout_store.py:152`); (11) collapse `.tolist()` per warmup step (`collapse_prevention.py:315`);
(12) drain extra `torch.cat` unions adjacent to C1 (`update_coordinator.py:211`). FIX class: cache bank-keyed components
by item-param version; accumulate diagnostics as tensors, scalarize only in `on_log`; sparse `(id,val)` reductions for
touched items. [→ perf backlog task, blockedBy #17 — MEASURE magnitude before optimizing.]

**#11 Observability/alertability** (agent; verified). HEADLINE: NO skipped-step/rolled-back-update counter or rate alert
anywhere in production (`rg skip_count|nan_count|consecutive` → only `simulate_all_paths.py`). The transactional-rollback
design has four NaN/inf revert paths that warn-and-continue with no count → an operator cannot answer "how many
ability/refit updates silently rolled back over 3 days?" 9 REAL findings:
- **A7 `[V]` (the real teeth)** — `_run_diagnostics` except clause (`callbacks.py:765`) warns + bare `return` WITHOUT
  clearing `_last_diagnostic_result`; emitters (`:1389,:1406`) early-return only on None → after one success + later
  failures they RE-PUBLISH STALE learnability/coupling counts every log step → a failing solve looks flat-healthy. FIX:
  set `_last_diagnostic_result=None` on failure (+ a `*_failed` flag).
- **A4 `[V]` (most insidious)** — after operator-configured `unfreeze_discrimination_after`, discrimination is SILENTLY
  re-frozen whenever `ability_std < unfreeze_min_ability_std` (`callbacks.py:826`), no warn/metric → the configured M2
  online-`a` adaptation becomes a no-op. Cross-links #7's silently-defeated-config cluster.
- A1/A2/A3 (VI/MAP/refit non-finite reverts, no counter; A2 also keeps broadcasting STALE σ_θ); A5 (collapse self-disable);
  A8/A9 (`vi_elbo`/ECE series go DEAD on failure rather than emitting 0/flag — absence-of-data is what dashboards miss).
  FIX class: one checkpointed `*_nonfinite_fallback_count`/`refit_failed_count` family always-emitted + rate alert
  (covers A1/A2/A3); sentinel + `*_failed`/`*_disabled` flag for the dead-series cases (A5/A7/A8/A9). [→ observability task.]
- Sanctioned (verified hard-fail, do-not-re-raise): base-reward non-finite RAISES (`trainer.py:1958`); offline VI E/M
  RAISES (`calibration.py:874`); embedding-broadcast NaN → all-rank RAISE; M4 store-restore → RAISE.

**#13 Comment/doc fidelity** (agent; verified). 4 REAL lies (2 pre-flagged + 2 NEW), 2 pre-flags REFUTED:
- **B2 `[V]` (NEW, 2 hot files + CLAUDE.md)** — `trainer.py:1519` + `weighting.py:9` say the p(1−p) frontier factor lives
  in "the M4 [Laplace] preconditioner" — but M4 has NO preconditioner (`replay.py` grep-empty; M4 = plain baseline
  `r−p̂_point` + slope-only admission tiebreak). The real one is M5's geometry-aware `_precondition` (`curriculum.py:1469`,
  Fisher `G(θ)=Σaaᵀ·p̃(1−p̃)`). Same lie in CLAUDE.md §"Four IRT Mechanisms". FIX: "M4 Laplace" → "M5 geometry-aware" (3 sites).
- B1 `[V]` (pre-flagged) — `IRTTrainingState` docstring (`callbacks.py:159`) claims "single source of truth for ECE
  buffers AND counters" but two DISJOINT instances each use one half. B3 `[V]` (pre-flagged; = Wave1b DOC-FIX) —
  `ddp_contract.md:131` labels the per-step grouping MIN-reduce "at train end". B4 `[V]` (NEW) — `refit_history.py:8`
  "exactly two writers" omits `load_state_dict` (third writer, all-ranks on resume). FIX: doc-only mechanical pass.
- REFUTED (verified ACCURATE, not lies): `count_parameters` name-coupling (θ is not an `nn.Parameter` → correct by
  construction); `_precondition` relative ridge "without dominating" (accurate).

**#14 Artifact trust/loading safety** (agent; enumerated). ~40 `torch.load(weights_only=False)`/`np.load(allow_pickle=True)`
sites; ALL LOW-RISK for a private single-author repo (no untrusted-checkpoint ingestion). 6 production loaders
(`checkpointing.py:894,1004,1163,1301` + `trainer.py:1359` + `embeddings.py:593`) are the trust boundary IF checkpoints
ever become externally sourced; `weights_only=False` is REQUIRED there (checkpoints store config dataclasses/metadata) →
would need a safe-globals allowlist, not a one-line flip. NO fix for current scope; documented for completeness.

**WAVE 1 (static) FULLY COMPLETE** — all 14 axes scanned to their static limit (1a #9/#4/#8 · 1b #2/#7/#10/#12 · 1c
#3/#5/#6/#11/#13/#14). NEXT = Wave 2 runtime capstone (task #17).

### Cross-axis themes (the consolidated picture)

Engineering is **well-defended** in the steady state (numerical envelope, DDP liveness, resume identity, test-suite all
came back strong). The real exposure is SIX clusters (the static pass over all 14 axes is now complete), several found
by independent converging axes:
1. **Scientific validity** (#9, +#4-M5, +#12-oracle) — held-out LEAKAGE (training doesn't exclude held-out; paper-critical,
   task #18) + MCQ-contamination-not-enforced + the missing VALIDATION-SUITE for the M1-M5 claims (the paper's evidence).
2. **Crash-resume robustness** (#3 A-4/A-2 — Wave 1c, HIGH) — silent corrupt resume (missing `irt_state.pt` ⇒ fresh IRT
   on a step-S policy, no crash) + torn bare-`torch.save` writes. The one cluster that silently CORRUPTS a multi-day run
   rather than slowing it. → task #14 (atomic save + required-irt_state guard).
3. **Silently-defeated configs** (#7 ×9, +#9-MCQ-default, +#10-MAP-knobs, +#11-A4-silent-refreeze) → a config-validation
   hardening pass (cross-field, fail-loud).
4. **Observability blindness** (#11 A1-A9 — Wave 1c) — no skip/rollback counter exists; diagnostics re-publish STALE counts
   on failure (A7); key series go DEAD instead of emitting a flag → a degrading 3-day run looks healthy. → observability task.
5. **TRL silent-mirror drift** (#10 ×5, +#12-stale-contract) → contract tests + R7 confinement (Stage F).
6. **Doc-fidelity lies** (#13 B1-B4 — Wave 1c) — incl. the M4→M5 preconditioner lie in 2 hot files + CLAUDE.md. → doc pass.
Plus scale/memory (NEEDS-soak, magnitude only): **C1** (the 6× `world_size×pad` drain gather, OOM→hang at scale) + the
#6 perf hot-path cluster (12 findings, all statically-decisive hazards) + the data-lineage re-run traps.
Convergences (strong signals — same defect found by independent passes, a confidence multiplier): M5-weak-skill (#4
numerical ∩ #9 scientific); replay×{MAP,M5} (#7 config ∩ #12 oracle); the replay-contract file (#10 keep-TRL-tests ∩ #12
clean-prototypes); A4-silent-refreeze (#11 observability ∩ #7 config); **IRTTrainingState two-disjoint** (flow §8-FL1 ∩
doc-fidelity #13-B1); **build_response_matrix multi-file drop** (flow §8-FL6 ∩ data-lineage #8); **M4 zero-admit**
(flow §8-FL7 ∩ config #7 ∩ §9-Past).

## 11. Findings → task ledger (the complete aggregation, every phase → its task)

The single place that proves nothing is stranded: every finding cluster across ALL phases (§1-§6 roots, §8 flow, §9-§10
audit waves) maps to a tracked task (harness #7-#27) or a closed disposition. Convergences (one defect, two passes) share
a row. Built 2026-06-17 when the static pass closed.

| Phase / source | Finding cluster | Task | Status |
|---|---|---|---|
| §1-§6 roots R0-R7 | structural disease (state ownership, model/estimator boundaries, metrics, mechanism/phase, rows, TRL-scatter) | Stages A-G = #7-#13 | A done (`f78793f`); B-G pending |
| §8-FL1 ∩ §10-1c-B1 | `IRTTrainingState` one-struct/two-disjoint-halves | split → Stage B/E (#8/#11); stop docstring lie → #24 | pending |
| §8-FL2 | drift-cache multi-owner | #14 (Stage-E-adjacent) | pending |
| §8-FL3/FL4 | RefitHistory / theta_samples retain-gate ⊋ consumer | Stage E #11 | pending |
| §8-FL5 | item-refit dual sufficiency owner (DDP collective-avoidance care) | Stage E #11 | pending |
| §8-FL6 ∩ §10-1a-#8 | `build_response_matrix` multi-file/task response-drop | #22 | pending |
| §8-FL7 | M4 replay zero-admit config footgun | #19 | pending |
| §8-LOW | eq/hash-on-tensor landmine; count_parameters/get_difficulty asymmetry; MAP dead vi_*-knobs; mixin contract; dead-code cluster | #13 (G) + #19 (MAP-knobs) + model-stage | pending |
| §9-#1 | launch/topology contract | RESOLVED (single-GPU dry-run by design; CLAUDE.md:62) | closed |
| §10-1a-#9 | held-out LEAKAGE | #18 (design converged) | pending |
| §10-1a-#9 | MCQ contamination not hard-gated | #19 | pending |
| §10-1a-#9 | VALIDATION-REQUIRED set (identifiability, partial-credit, overdispersion, shrinkage, M5 loop, ECE-amplification) | #26 | blockedBy #17 |
| §10-1a-#4 | M5 `_precondition` rank-deficient amplification (F1) | #15 | pending |
| §10-1b-#2 | C1 — 6× `world_size×pad` drain gather (OOM→hang) | #25 | pending (magnitude via #17) |
| §10-1b-#7 | silently-defeated configs ×9 | #19 | pending |
| §10-1b-#10 | TRL silent mirrors ×5 | tests #21 + confinement Stage F #12 | pending |
| §10-1b-#12 | test-suite gaps (M2 DDP parity + 3 pins + stale contract) | #23 | pending |
| §10-1c-#3 | A-4 silent-corrupt-resume + A-2 torn-write + A-3 truncated-binary test | #14 | pending |
| §10-1c-#5 | B-1 set_epoch reseed contract untested | #23 | pending |
| §10-1c-#6 | 12 perf hot-path hazards | #27 | blockedBy #17 |
| §10-1c-#11 | observability A1-A9 (no counters; stale re-emit; dead series) | #20 (A4→#19) | pending |
| §10-1c-#13 | doc-fidelity lies B1-B4 (+ CLAUDE.md) | #24 | pending |
| §10-1c-#14 | ~40 unsafe `torch.load` sites | none — low-risk private-run, documented | closed |
| §9/§10 runtime halves | the `[R]` halves of #2-#6 + #9 + #11 + §8 `[premise-unverified]` | #17 Wave-2 capstone | pending |

**Coverage check (2026-06-17):** all 14 charter axes scanned (§9 done-markers); all flow findings (§8) + all wave
findings (§10) carry a task or a closed disposition; the 6 exposure clusters + all convergences are tasked. The
authoritative source logs are preserved in `docs/coding_protocol/audit_logs_2026_06_17/`. NOTHING material lives only in
`/tmp` or the conversation. Open work = #18 (next) → fix-backlog #19-#27 → Wave-2 #17; structural Stages B-G = #8-#13.
