# Psychometric Policy Optimisation — Design (authoritative, current state)

This is the single authoritative design specification — the design and the reasoning for each choice.
`ANTIPATTERN_CATALOGUE.md` (the old-code anti-patterns this avoids) and `LESSONS.md` (why the structure stays small)
are companion references.

**Source of truth for the method:** `PPO_AdaptiveMeasurement_paper.pdf` (in this doc set). Reference convention: `Eq N` and
dotted section refs (`§X.Y`) are to the paper; the paper's top-level sections are written `paper §N`; a bare
`§N` is a cross-reference to a section of THIS document. The paper has one appendix, **Appendix A** (the
coupling-diagnostic estimators).

**Requirements:** principled · simple · elegant · robust; correct under DDP with **bf16**; fully **resumable**;
readable; core includes §3.3 δ̂ and the §3.9 coupling diagnostic, and remains **extensible** to the paper's
further ideas (the paper §4 feature predictor, §3.11 scaffolding). **Scale is a property, not a validated target**: the IRT layer is `O(num_items)` and
never sharded, so it does not require model-parameter gathers — but 32B/MoE is UNVALIDATED
(no planned run exercises it; the paper names a 3B base model, while this redesign proposes a smaller workhorse
only for cheaper ablations) and the MoE-router landmines (§19) are model-side and out of experimental scope.

**No reuse mandate.** Nothing in the predecessor repo's `irt_grpo/` is carried over; it is referenced only as a catalogue
of what to avoid (`ANTIPATTERN_CATALOGUE.md`).

---

## 1. Thesis and the four-way ownership

The paper is one sentence: **a single calibrated object `p̃ᵢ(θ_t)=σ(aᵢ(θ_t−bᵢ)+δᵢ)` exists, and every
mechanism is a read of it at a defined point in the GRPO step.** The spine of the design is a four-way split of
who owns what:

| Owner | Owns | Never does |
|---|---|---|
| **`MeasurementState`** | **time** — all mutable online books and their update ordering | compute a mechanism; touch a framework batch |
| **`Prediction`** | **reads** — `p̃` (latent/live/vintage), discrimination, Fisher | hold mutable state |
| **`Mechanisms`** | **equations** — M1–M5 + τ² update, pure kernels | own state; know about the framework |
| **TRL adapter** | **framework row-plumbing** — generation, row identity, shuffle/split, reductions | contain method logic or psychometric math |

The first three are training-framework-agnostic: they use PyTorch tensors but import no TRL/Transformers training
framework. Only the TRL adapter touches that framework, and it does so as a set of pure functions one
`GRPOTrainer` subclass calls. There is no `StepAdapter`/`IRTBatch`
portability abstraction: standing one up for a single backend is a premature seam. It is added only when a
second backend is committed, at which point the pure helpers lift into it unchanged.

## 2. The step protocol — §3.12 as the per-step flow

The per-training-step flow of §3.12, implemented as pure functions the TRL subclass calls on TRL's own tensors:

```
SampledBatch  ──(generate, G rollouts)──▶ FreshRollouts
FreshRollouts ──(MeasurementState.read_for_advantages)──▶ Reads      # full-bank p̃_live, the bare latent η, τ²
                                                                     #   + the held EffectiveDiscrimination window view
Reads + admitted replay ──(M1 fresh · M4 replay · merge · one M2 over the union)──▶ MixedBatch
MixedBatch    ──(inner optimiser: CISPO/GSPO/PPO-clip, a black box)──▶ (gradient step)
FreshRollouts ──(MeasurementState.commit_step)──▶ windows accumulated; the generation clock advances
              (at the ability cadence, the orchestrator reduces the windows and calls apply_refit_boundary)
```

Row identity through generation→shuffle→grad-accum-split is **positional and G-contiguous** for fresh rows; a
stable `row_uid` is introduced **only at the replay-store boundary**, where shuffle/split/resume genuinely
require it — never a spine field on every fresh row.

## 3. Module map

Separated by ownership (§1). Expected core ≈ 3–4 K LOC; the mechanism layer ≈ 80 LOC.

```
irt_rl/
  # framework-agnostic core (no TRL/Transformers import; PyTorch is the tensor substrate)
  catalog.py           ItemCatalog: immutable calibrated (a,b), MIRT loadings+bifactor mask, validity flags,
                       held-out split, item_uid↔row map, calibration_fingerprint, TrainingEligibility. Frozen
                       after load.
  measurement_state.py MeasurementState: the single owner of time. Value books (AbilityBook+recent ability
                       window, VarianceBook, DifficultyBook+item accumulator, DeltaLedger, BaselineSignalBook
                       (explicit null when inactive), AuditLedger,
                       CouplingTrajectoryFilter state (explicit null when inactive), GateBook, Clock).
                       read_for_advantages / commit_step / apply_refit_boundary; owns
                       invariants and (de)serialisation.
  prediction.py        Pure predict(ids,θ,b,δ) — explicit live difficulty and δ args (0/δ_live/δ_vintage), no mode flag — discrimination, fisher_info. MeasurementModel
                       Protocol + parameter-source classes + capabilities.
  ability.py           Deterministic Laplace MAP + full closed-form Σθ from reduced integer stats; b-refit; the
                       δ̂ empirical-Bayes correction. fp64.
  sufficient_statistics.py  Dense reduced-stat carriers: OutcomeCounts, ResidualMoments, DeltaEvidence,
                       SignalMoments.
  mechanisms.py        Pure kernels M1–M5 + τ² update + build_q (exact paper equations).
  rollouts.py          RolloutPacket (replay-only row_uid, full logp provenance); token-budgeted CPU store;
                       paper-drop admission (default) and trl_cispo_cap approximation.
  reward.py            Verifier: answer extraction, gold parse, equivalence; versioned; fail-loud.
  distributed.py       Sole collective surface: dense integer-stat reduce, deterministic-fit ordering,
                       runtime-predicate gating, cross-rank hash.
  diagnostics.py       §3.9 coupling estimator (reads the boundary-aligned trajectory posterior from measurement_state), ECE, learnability, replay-drift,
                       unanimous-rate, D/q-divergence and overdispersion observability. Reporting only.
  features.py          paper §4 feature predictor (alt parameter source). Optional leaf.
  baseline_curricula.py Non-IRT §6.2 baseline signals (length/entropy/inconsistent) — comparison arms only.
  checkpoint.py        IRT-atomic, manifest-linked, paired-retention save/resume; verify-before-restore (§16).
  config.py            One flat typed dataclass + phase flags.
  adapters/
    trl.py             IRTGRPOTrainer(GRPOTrainer): two overrides; compose_advantages; the config join
                       (validate_trl_args + build_grpo_config); the orchestrator callback.
  (step.py             a DEFERRED portability seam — a docstring kept OUTSIDE the package, in
                       skeletons/deferred/, so promotion cannot carry it in until a second backend exists; §28.)
scripts/
  calibration.py (build_response_matrix + fit_irt + calibrate_coupling_thresholds) · train.py · eval.py ·
  analyze.py   (thin entry points)
```

## 4. Calibration, the fingerprint, and the parametrization convention

`p̃ᵢ` is meaningful **only if item i is presented and graded byte-identically to how it was calibrated.** That
invariant is one named key:

```
calibration_fingerprint = hash(canonical_item_content, gold, verifier_version)
```

- **Cross-model invariant:** item difficulty is the cross-model latent, so the heterogeneous panel's per-model
  chat template is **not** in the hash. Per-record presentation / truncation / tokenizer metadata lives in the
  calibration manifest; `fit_irt` reduces it to a per-item `calibration_truncated` flag stored in the catalog —
  the calibration-side operand of the launch mismatch check, whose run side `scripts/train.py` computes by
  rendering the bank under this run's template/tokenizer (the framework-free core cannot tokenize). The
  training run records its own template/tokenizer separately for resume.
- Computed at calibration, stored in the `ItemCatalog`, **validated at training start and on resume.**
- An item whose **training-time prompt truncates differently** than at calibration is **quarantined** (reaches
  the policy through the M3 ε-floor, excluded from the high-weight band, from refit, and from the shared
  measurement evidence — the θ̂ window and δ̂'s pooled ν² — because its calibrated (a,b) no longer describes
  the item being trained; its per-item τ² still accumulates, which is what lets M1's α self-correct for it).
- A change in verifier or canonical content **requires recalibration or a new catalog version.**
- Resume additionally verifies a catalog hash covering row order, held-out split, validity, provenance, the
  `calibration_truncated` flags, calibration family, and calibration parameters. The content fingerprint alone
  is not enough because held-out
  and validity drift change the meaning of saved dense state.

**Parametrization convention (pinned).** The linear predictor is the **intercept** form: scalar 2PL
`η=aᵢ(θ−bᵢ)`; MIRT `η=aᵢᵀθ−bᵢ` with `bᵢ` a scalar intercept. The scalar shorthand `σ(a(θ−b))` is the K=1 case
only; for K>1 it is not `aᵀ(θ−b·1)`, which differs by `Σa_k`. `calibration.fit_irt` emits `b_panel` in this
convention — the one `ability.fit_ability`'s Fisher `aaᵀp̃(1−p̃)` and `prediction.predict` assume.

## 5. Offline calibration (fp64)

`scripts/calibration.py`: `build_response_matrix` → `fit_irt`:
- Panel of reference models × item bank → per-`(model_id, item_uid, reward, verifier_version, prompt_hash)`
  records (via lm-eval, kept offline, never a runtime dependency). Group records by `(model_id, item_uid)`
  across shards; join by `item_uid`, never a positional sort.
- Response matrix in **catalog row order**; fp64 EM/MML fit of 2PL or MIRT-bifactor → `ItemCatalog` (`aᵢ`,
  `bᵢ_panel`, loadings + mutual-exclusion bifactor mask, θ₀, the realised per-skill panel θ moments the §3.8
  weak-skill standardisation reads, fit stats, fingerprint). The fit is **gated on
  global convergence** — a non-converged or oscillating global fit is fatal or a loud manifest-recorded flag,
  never shipped silently.
- **Validity gate** (because `aᵢ` drives M2/M3, not just reporting): `aᵢ<0` → `QUARANTINED`; per-item `aᵢ≈0` →
  `RASCH` (constant M2 weight, ε-floor curriculum only, stays in training); high `SE(aᵢ)` → `DEMOTED` (ε-floor
  only). This per-item low-discrimination flag is distinct from the `panel_rasch` parameter-source preset, whose
  whole panel has unit discrimination by construction. The RASCH curriculum treatment is a **declared departure**
  from §3.11, which keeps a Rasch-treated item in the curriculum "on the frontier factor alone": that form
  is exact for a whole-Rasch layer, where the constant drops out of `q = c/Σc`, but for a single constant-a item
  mixed into the linear Eq-9 `|a|·p̃(1−p̃)` score mix it needs a scale for the constant relative to the OK band's
  `|a|`, which the paper does not supply — so the item keeps ε-floor exposure and no invented constant enters the
  score mix.
- **Learnable-band precondition:** at θ₀, a sufficient fraction of items must sit in `p̃∈[0.2,0.8]` for the
  to-be-trained model, else θ̂ pins to the floor and M1–M3 measure noise; validated at startup unless explicitly
  overridden, with the in-band fraction logged.
- MCQ items (guessing floor on a 2PL) are hard-gated, not warn-only; the target domain is short-answer math.

## 6. `MeasurementState` — the single owner of time

One public owner; internal **value books** (plain dataclasses, independently constructable in tests). The books'
update invariant is inherently cross-book (τ² reads `p̃_live` reads θ̂ and δ_live; the warmup gate reads σ_θ and
the refit-delta), so they cannot be split into separate *owners*.

Canonical persisted state inventory: `AbilityBook` (θ̂, full Σθ, + the recent dense (k,n) ability window,
reset each ability refit — a scatter-add accumulator, not a row buffer: the θ̂ fit consumes only the Binomial
sufficient statistic, the window's span is owned by the cadence with no capacity knob and no eviction path, so
a silently thinned θ̂ window is unrepresentable) · `VarianceBook` (τ² EMA + the raw
residual-moment window) · `DifficultyBook` (b + the item-refit evidence accumulator `k_item/n_item`) ·
`DeltaLedger` (δ_live, δ_vintage, ē, SE, ν², evidence accumulators) · `BaselineSignalBook | null` (comparison-arm
curriculum summaries; which signal is cfg truth, not a book field) ·
`AuditLedger` (per-boundary snapshots + boundary-aligned trajectory posterior) ·
`CouplingTrajectoryFilter | null` (the optional joint trajectory filter state; constructed empty at launch for
every audit-capable source — its anchor is the first audit boundary) · `GateBook` (the latched
hysteretic warmup gate) · `Clock` (generation step, q-window id) · the held curriculum proposal `q` with its
held `EffectiveDiscrimination` window view, which carries the Eq-8 recent-batch clip band lo/hi (one writer —
`refresh_curriculum` — for both window artifacts, persisted verbatim; the band has no separate book and its
source is cfg truth). Optional fields are persisted as explicit nulls when inactive;
missing optional keys are schema errors, not feature-off signals. Immutable launch facts (`eligibility`, `G`,
resolved `skill_spec`) are validated from the catalog/config on load rather than treated as mutable books.

**Update protocol** (all in one adapter override call, once per generation):

```
reads = state.read_for_advantages()                  # full-bank snapshot: p̃_live, the bare latent η, τ², the
                                                     #   held EffectiveDiscrimination — stamped with the owner's clock
... advantages composed from `reads` (fresh+replay indexed by item_uid) and consumed by the optimiser ...
state.commit_step(fresh, reads)                       # ability/τ²/δ-evidence/signal windows; ADVANCES the clock
# at the ability cadence the orchestrator reduces the windows and calls ONE ordered transition
# (the sampler reads the resulting q through current_q(), the one read surface for the held proposal):
state.apply_refit_boundary(counts, residuals, delta_evidence, signal)
```

`commit_step` is fed the same `reads` used for advantages, so the read-before-update carrier is an explicit
argument with call-scoped lifetime, never stored state; it advances `clock.generation_step` (the sole writer of
generation time — the adapter never touches the clock). Commit runs every generation including warmup; only the
mechanisms gate on the warmup latch.

**`apply_refit_boundary`** is the one ordered transition (the orchestrator owns cadence and the collective; this
method owns the order). **The audit-window boundary is the item-refit boundary** — a derived identity, not a
knob (the same rule as δ̂'s cadence): Appendix A puts the coupling intercept γ_i under the b-refit's own
difficulty-drift prior, which is exact only with one b-refit per audit cycle; the item window `k_item/n_item`
then holds exactly the closing cycle's fresh `(k,n)`; and δ_vintage stays frozen across the many
ability-cadence δ_live refreshes inside one window — the hold that lets the §3.9 audit see what the live
correction would launder.

1. `refit_ability(counts, residuals, delta_evidence)`: Laplace θ̂/Σθ from the **recent** ability window
   `counts`; the τ² EMA-step; the δ̂ co-refresh (`ē/SE/κ/δ_live/ν²`, rank-identical). Updates σ_θ. Then
   accumulate the reduced `counts` into the item window `difficulty.k_item/n_item` (summing an already-reduced
   window needs no collective).
2. if `generation_step % item_refit_freq == 0` (an audit boundary): `snapshot_audit_boundary(counts)` — append
   θ̂_t/Σ_t, the LOO downdate ingredients (from the recent `counts` the θ̂ fit consumed), and the closing
   cycle's Eq-13 Binomial evidence — the item window `k_item/n_item`, captured **before** step 3 resets it.
3. if `generation_step % item_refit_freq == 0`: `refit_items()` — b-refit (a frozen) from the **item** window
   `k_item/n_item` (the accumulation of ~`item_refit_freq/ability_update_freq` recent windows), over
   `refit_eligible` rows whose accumulated trials clear the per-item `item_refit_min_trials` gate; then reset
   the item window and the δ-evidence window (b moved ⇒ η moved ⇒ ē
   must re-baseline); write `last_refit_delta`.
4. the gate flip — the single gate writer, after the fits that set its inputs (σ_θ from step 1,
   `last_refit_delta` from step 3); hysteresis.
5. at the same item-refit boundary **or when the gate flipped in step 4**: `refresh_curriculum(signal, counts)`
   — the new q (a §6.2 baseline arm scores from the all-reduced signal window; q is rank-identical, so a
   per-rank signal read would build rank-divergent curricula), with the Eq-8 clip band recomputed into the held
   `EffectiveDiscrimination` view from the reduced `counts` (§9); then
   bump `clock.q_window_id`. The curriculum hold T_q is a **derived identity, not a knob**: the paper ties it
   to the item-refit cadence (§3.6/§3.11 — "the proposal q tracks the same updates that move p̃"), so
   T_q ≡ `item_refit_freq` and a separate field could only agree with it or silently break the tie (the same
   rule as δ̂'s cadence and the audit window). Refreshing on a gate flip (not only at item-refit boundaries)
   keeps M3 consistent with
   M1/M2/M4, which read the gate every generation: a re-close returns q to the uniform floor within one
   boundary rather than concentrating on the now-untrusted frontier for up to an item-refit period (§10/§22).
6. at the same audit boundary: `snapshot_vintage()` — freeze the current δ_live as δ_vintage for the window
   just opened, the stable reference the §3.9 diagnostic reads.

**Two evidence horizons.** θ̂ tracks the improving policy from a **recent** window (the `AbilityBook` (k,n)
accumulator, reset each ability refit); b needs `~item_refit_freq` generations of **accumulated** evidence to
clear the min-trials gate (the `DifficultyBook` accumulator, reset at the b-refit). A single window cannot
serve both, so they are distinct accumulators. Both are dense integer books; there is no row buffer, no
capacity knob, and no eviction path — a capacity could only be inert (the cadence bounds the window first) or
silently evict mid-window and thin the θ̂ evidence, so the invalid state is made unrepresentable instead of
floored. Whether the window's evidence suffices is owned dynamically by the σθ warmup gate (§22), with the §5
learnable-band precondition covering launch. The cadence `item_refit_freq` is an integer multiple of
`ability_update_freq` (the nested `% X` trigger fires only at ability boundaries); T_q, the curriculum hold,
is derived ≡ `item_refit_freq` (§10), not a field.

**Ordering invariants** enforced here, not by callers: τ² read-before-update; δ_live vs δ_vintage never
commingled within a step; only fresh rows feed ability/τ²/δ̂, and only measurement-eligible rows
(`eligibility.measurement_ok` — everything except QUARANTINED, whose (a,b) is believed wrong) feed the θ̂
window and δ̂'s evidence, while τ² takes every trained row (M1's α self-correction reads exactly that misfit);
τ² measured around **live**, δ̂'s evidence around
the **bare latent**. Serialization is this one object's job → atomic checkpoint.

## 7. Prediction and the measurement capability model

```python
class MeasurementModel(Protocol):
    capabilities: Capabilities   # has_discrimination, can_audit, is_multidim, pooled_variance (static; no
                                 #   has_uncertainty — every source feeds the same Laplace tracker, so Σθ and
                                 #   the σθ gate exist for every arm and the flag could never vary)
    def predict(self, ids, theta, b, delta) -> Tensor: ...   # σ(a(θ̂−b)+δ); caller passes live b and δ=0/δ_live/δ_vintage
    def discrimination(self, ids) -> Tensor: ...          # constant for 1PL (honest, not None)
    def fisher_info(self, ids, theta, b, delta) -> Tensor: ...  # aaᵀp̃(1−p̃); ability fit passes δ=0
    def update_difficulty(self, b, counts, theta) -> tuple[Tensor, Tensor]: ...  # (b_new, converged) — source's b-update
```

- **Degenerate math is free.** A 1PL/tracker source has `aᵢ≡const` ⇒ the M2 weight is 1 with no call-site
  branch, and M3 keeps only the frontier factor.
- **Genuine absences are static capability flags** (a tracker `can_audit=False` fails at construction, not as a
  `None` three layers down). Live difficulty `b` is an explicit argument from `MeasurementState`, and the
  live/vintage/bare distinction is the **explicit `delta` argument** to `predict`, not a mode flag.
- **Parameter *source* is the real variation → explicit classes:** `Panel2PL`, `PanelRasch`, `OnlineElo1PL`,
  `FeaturePredicted`, `GlobalMean` (the EBPO pooled-prior corner: `a≡1`, `b_global=θ−logit(p̄)`, so `predict`
  returns `p̄` for every item, and M1 collapses to EBPO's shrink-toward-one-global-mean). The Table-2 rungs and
  §6.3 arms are **named presets over sources**, not an inheritance tree.

## 8. Ability & item estimation

- **One estimator: Laplace MAP** (Newton on the concave log-posterior) + **full** closed-form
  `Σθ = (Σ_prior⁻¹ + Σᵢ nᵢ aᵢaᵢᵀ p̃ᵢ(1−p̃ᵢ))⁻¹` (the off-diagonal `aaᵀ` skill coupling, not a diagonal SEM).
  No VI — it is the same Gaussian/ELBO solution (§3.11). The weak Gaussian prior is what keeps the Hessian PD
  (the all-pass/all-fail separation invariant), so there is no singular-covariance special case. The prior is
  **fixed and owned**: `N(θ₀, I_K)` on the panel-standardized θ scale, resolved once by `MeasurementState` at
  construction and re-applied at **every** boundary — never the previous posterior chained forward, which would
  double-count evidence across boundaries (the §3.9 trajectory filter reads per-boundary fits as independent
  measurements) and make Σθ shrink monotonically, so σθ could never rise to re-close the gate (§22). It is a
  structural constant, not a config field: ~one pseudo-observation against a healthy window's hundreds, and in
  the thin-evidence limit it sets σθ ≈ √K — above the close threshold, the gate-closed behavior that limit
  requires.
- Inputs are **reduced integer sufficient stats `(kᵢ,nᵢ)`** (fresh only), dense `[num_items]` in catalog order.
- **`bᵢ` refit** on the same pattern under a strong Gaussian prior anchored at `bᵢ_panel`; **`aᵢ` frozen** (one
  moving learner cannot separate `a` from `θ`; refitting it rotates the MIRT basis). A per-item fit that does not
  converge keeps its previous b, counted for observability.
- **§3.3 δ̂ (empirical Bayes / Kelley).** From the dense, all-reduced evidence window: `ē=logit(r̄)−η̄` against
  the bare latent `η=a(θ̂−b)` (measuring against `live`, which already contains δ, collapses ē); `SE²=1/Σinfo`;
  `κ=ν²/(ν²+SE²)`; `δ=κ·ē`. **ν² is estimated** (the EB variance-component MLE over items with n≥5, once ≥100
  such items exist, EMA-smoothed, seeded by `nu2_init`) — not a fixed knob. δ **co-refreshes with θ̂** at the
  ability-refit cadence (δ is a residual against η, so it tracks θ̂'s clock — there is no separate δ-refit
  knob); the evidence window resets at the b-refit; a Jeffreys clamp on r̄ guards separation. δ is rank-identical
  because the evidence is pooled and reduced, and leak-free because it predates the current group.
- **Determinism.** The online MAP θ/b fit runs **CPU-fp64** with items in fixed catalog order, a fixed Newton
  iteration count (no tolerance early-stop), and single-thread BLAS (`set_num_threads(1)` scoped around the fit)
  with fixed-order Fisher accumulation — so homogeneous ranks compute a bit-identical result from the same
  reduced counts, no fitted-parameter broadcast. Under multi-thread BLAS the per-rank fits diverge in the last
  bits and the cross-rank hash raises on the next refit (fail-fast, not silently-wrong DDP-averaged gradients).
  A heterogeneous cluster that cannot satisfy the deterministic-fit contract is unsupported for online DDP; the
  run fails at launch or at the cross-rank hash rather than switching to fitted-parameter broadcast. The offline
  calibration EM may use GPU (one-time, not rank-critical).

## 9. Mechanisms (pure kernels — the whole "method")

```python
def m1_advantage(rewards, p_tilde, tau_sq):           # Eq 6 — variance-optimal LOO shrinkage; G = rewards.shape[1]
def tau_sq_step(residuals):                            # Eq 7 — binomial-corrected ResidualMoments, max(0,·); floor /nᵢ. The
                                                       #   windowed pooling (moments summed over a refit window,
                                                       #   max(0,·)+EMA per window) is the DECLARED DDP form of
                                                       #   Eq 7's per-batch EMA: raw moments reduce across ranks
                                                       #   where per-rank EMAs cannot, and pooling before the
                                                       #   truncation shrinks its positive bias. The EMA is
                                                       #   evidence-gated per item (a count-0 item keeps its τ²;
                                                       #   τ² is constructed at zero): Eq 7's EMA runs over the
                                                       #   batches containing the item, so an unmasked step would
                                                       #   decay unseen items' τ² toward zero and silently
                                                       #   over-trust a stale prior.
def project_discrimination(disc_vec, u, fisher_inv=None):  # uᵀa, or paper §3.8 uᵀI(θ)⁻¹a (fisher, PD-guarded)
def m2_row_weight(proj_disc, p_tilde, form, lo, hi, score_ok):  # Eq 8/11 — score_ok rows: sign-restored clip₅₋₉₅(|d|)
                                                       #   on the PROJECTED band, /score_ok-magnitude-mean over
                                                       #   the union; non-score rows → weight 1
def m3_score(proj_disc, p_tilde, form, G):             # Eq 9/12 — default c=|d|·p̃(1−p̃); the §6.3 M3 ablation set adds |d|·S(p̃,G), |d|²·p̃(1−p̃), uniform
def s_pg(p, G):                                        # S(p,G)=1−pᴳ−(1−p)ᴳ
def m4_replay_advantage(rewards, baseline):            # Eq 10 — r − baseline; the default arm passes p̃(θ̂_t)
                                                       #   (pure IRT at current ability), the §6.3 cached arms
                                                       #   the packet's collection-time baseline
def build_q(scores, score_mask, floor_dist, epsilon):  # linear (1−ε)c/Σc + ε·floor
```

- Inputs arrive fp32; M1's α and τ²'s small-denominator arithmetic run in fp64. Keep the `G` vs `G−1` divisor
  split (Eq 7 uses `/nᵢ` per-item, which is `/G` in the one-group case; α uses `/(G−1)`) — two estimators' noise
  floors. Keep `p̃(1−p̃)` (the model), not `r̄(1−r̄)`, in α.
- The M2 normaliser is the mean of weight **magnitudes** `|w|` over score_ok rows in the fresh∪replay union:
  under M5 the sign-restored weights are mixed-sign, and a signed mean would collapse toward zero. Non-score rows
  keep weight 1 and do not enter that divisor. An all-off-skill score_ok union (Σ|w| = 0, reachable at a
  mastered specialty under M5) is the zero-signal limit — score_ok weights are exactly 0 and no division is
  performed — never a 0/0 rescale and never a fatal. For scalar M2 (`d=|a|≥0`) the signed and magnitude means coincide.
  The clip band default is the paper §3.5 recent-batch band: the held `EffectiveDiscrimination` view carries
  the 5–95% weighted percentiles of `|d|` over score_ok items sampled in the recent reduced window for the
  current `u`, recomputed by `refresh_curriculum` at each q refresh — the band has no separate book (one
  writer, one window identity with q; its source is the `discrimination_clip_band_source` config truth). The
  score_ok-bank stationary band is a named deterministic ablation, not the default; Eq 8's kernel and batch-mean
  normalisation are unchanged.
- The curriculum proposal is the **linear** Eq-9 mix, not a softmax. Run-specific validity is derived once by
  `ItemCatalog.training_eligibility(...)` and consumed through one `EffectiveDiscrimination` object:
  `score_mask` = `score_ok` selects the high-band items (off for RASCH/DEMOTED/QUARANTINED, which then get M2
  weight 1); `floor_dist` is the ε-floor exposure over the `floor_eligible` items — every bank row except
  held-out (a content/verifier change is bank-level and fatal at the fingerprint gate (§4), never a per-item
  mask).
  Held-out items (`catalog.held_out`, the §6.3 generalization split) are absent from **both** — never trained
  on, so the per-skill gap does not leak.
- The scalar 2PL is the `K=1, u=[1]` case of the MIRT kernels, so there is no separate scalar-vs-M5 path.

## 10. Curriculum sampler

- `CurriculumRepeatSampler` reproduces TRL's `RepeatSampler` nesting exactly (`mini_repeat_count=G`,
  `batch_size=generation_batch_size/G`, `repeat_count=num_iterations·steps_per_generation`) but draws each
  batch's unique items **lazily** from the state's current q (a per-epoch materialised permutation would freeze
  the curriculum). The **same global sequence on every rank** (seed-synced); Accelerate shards it downstream. A
  rank-offset seed would corrupt GRPO's group baselines. `dataloader_num_workers==0` (multi-worker prefetch
  queues indices ahead of the q-window refresh).
- q is maintained by `MeasurementState.refresh_curriculum`, held `T_q` steps — T_q ≡ `item_refit_freq`, a
  derived identity with no config field (§6 step 5): the paper ties the hold cadence to the item-parameter
  refit, and a separate knob could only agree with that tie or silently break it.
  **During warmup (or after the gate re-closes) q is the uniform floor_dist** — the curriculum reads `p̃(θ̂)`, an
  IRT output, and the paper runs plain GRPO with uniform sampling until the σ_θ gate opens. This is enforced in
  `refresh_curriculum` (single-owned; the sampler never branches on the gate), and q is initialized uniform.
  The gate applies to **every** curriculum form, including the §6.2 baseline signals whose scores read no IRT
  output: one warmup protocol (plain GRPO + uniform sampling until the run's gate opens) keeps the comparison
  arms on the same footing as the IRT arms rather than giving heuristics a different engagement rule, and the
  baseline signal books accumulate through warmup (commit is ungated), so a baseline arm's first informative q
  is built from real evidence rather than an empty window. An exactly-zero score mass (Σ(c·score_mask) = 0 —
  e.g. the inconsistency arm during a fully-unanimous window) is the zero-information case and q is the floor
  distribution outright, the same defined behavior the closed gate uses — never a 0/0.
- **Propensity = q[item], diagnostics only.** No IPW on the training gradient (the q-weighted surrogate is what
  is trained). The sampler RNG state is checkpointed for bitwise resume; `q_window_id` is the one owned name for
  q-window time, and a mismatch on resume is fatal.

## 11. Replay (M4)

- **`RolloutPacket` keyed by a replay-only `row_uid`:** `item_uid`, ids, masks, and the **full logp provenance**
  the loss reads, each stream persisted **verbatim** at collection — `old_per_token_logps` (the TRAINER-model
  log π_{t−k}, ρ's denominator), `sampling_per_token_logps` (vLLM's own logps),
  `importance_sampling_ratio` (TRL's computed backend correction, + mode/shape), `ref_per_token_logps` (only
  under `beta>0`), reward,
  `generation_step`. Alignment is validated by `row_uid`, never re-derived positionally.
- **Token-budgeted CPU store** (cap Σ completion tokens); stored replay logp provenance is kept **fp32** through
  packet/store/checkpoint/merge (bf16 can flip the cap near threshold). TRL current-policy logps follow the
  pinned loss path's dtype unless an owned loss/logp hook is built and pinned. Deterministic eviction by
  `(generation_step, row_uid)`. The store is fresh-only and written post-optimizer; replayed rows never re-enter
  it and never feed ability/τ²/δ̂.
- `A^replay = r − p̃ᵢ(θ̂_t)` (**pure IRT** at current ability — needs no logps). The pure-IRT prediction, not the
  M1 shrinkage form and not a group mean.
- **Replay requires the vLLM path.** `use_replay ⟹ use_vllm ∧ vllm_importance_sampling_correction`
  (enforced in `validate_trl_args`). With `num_iterations==1` and `gradient_accumulation_steps ==
  steps_per_generation`, TRL emits fresh `old_per_token_logps` only under vLLM; off-vLLM the merge would have no
  fresh behaviour logps and fresh rows would run silently on-policy. Under vLLM `out` already carries the fresh
  current-policy logps the store and merge need (no private `_get_per_token_logps` reach-in). In this build,
  `RolloutPacket` is the **text-only** TRL loss-row schema (incl. `prompt_mask`, which `_compute_loss` reads) plus
  IRT metadata, so the guarded merge is a schema-checked concat, not a positional reconstruction. If TRL emits
  optional tool/VLM loss keys, replay raises at the adapter boundary until those keys are deliberately added to
  the packet and checkpoint schema.
- **Admission — default (`paper_drop`, the paper-faithful arm):** one rank-uniform **no-grad** forward yields ρ; drop
  out-of-support rows using the support predicate resolved from the selected inner loss's source equation
  (CISPO's one-sided high-ratio cap from `cfg.cispo_ratio_cap`, TRL's two-sided raw-ratio band using the effective
  upper epsilon, or a symmetric log-ratio trust region). Raw-ratio bounds are converted to log-ratio bounds once
  at the adapter boundary; the store never compares raw caps to log ρ. The candidate set is the **whole**
  token-budgeted store — Eq 10 admits every in-support stored row (§3.12 checks the buffer) with no age or
  count filter, so the token budget is the one knob bounding both the store and the per-generation scoring
  cost. The forward runs on **every** rank
  (padded) so it cannot diverge under FSDP; in-support rows are all-gathered through
  `distributed.gather_replay_rows`, pooled globally, and sharded contiguously (K a multiple of
  `steps_per_generation`).
- **Admission — `trl_cispo_cap` (explicit TRL engineering approximation):** admit age-windowed candidates up to a fixed per-rank **capacity** (not a
  quota — the fresh-vs-replay ratio stays emergent; the age window and capacity are the `TrlCispoCap` spec's own
  fields — the age window is this arm's ONLY staleness bound, since it never scores current logps, and exists on
  no other arm), floored to a multiple of `steps_per_generation` so the
  fresh∪replay union stays divisible and TRL's splitter never drops a tail; inject the stored verbatim logp
  provenance — the inner CISPO clip **caps** on exactly `ρ = π_t/π_{t−k}` because TRL clamps
  `exp(log π_t − old)` *before* multiplying by `importance_sampling_ratio` (verified in the pinned loss), so no
  stream needs to be re-synthesized for the cap, and the row keeps the collection-time backend correction it
  carried as a fresh row. This one-sided cap bounds high-ρ replay contributions but KEEPS low-ρ rows
  that a separate current-ρ support drop may remove, so it is a pragmatic approximation of Eq-10, **not**
  paper-faithful.
  It is permitted without an approximation flag only for `loss_type="cispo"` with token-level IS, where the inner
  one-sided cap is the intended approximation. Reusing this per-rank-local admission under other global-normalizer
  losses (`dapo`, `vespo`) is an explicit ablation and requires `allow_approximate_replay=True`; non-global-
  normalizer losses, including GSPO-as-`grpo`+sequence-level IS, must use `paper_drop`. Per-rank-local admission has
  no collective; DDP correctness therefore also requires a loss that divides by global `num_items_in_batch`, so
  `trl_cispo_cap ⟹ loss_type ∈ {cispo,dapo,vespo}`.
- Under vLLM colocate the loss weight is two-level: the inner clip/cap acts on `exp(log π_t − old)` (the
  trainer-model ratio), then multiplies by the emitted `importance_sampling_ratio` (the backend correction
  `π_{t−k}/π^{vllm}_{t−k}` computed at collection). Replay persists both levels verbatim, so an admitted row
  re-enters at `clip(ρ)·ratio_collection = clip(π_t/π_{t−k})·π_{t−k}/π^{vllm}` — the correct decomposition of
  the true importance weight against the actual (vLLM) sampling distribution; the stored
  `sampling_per_token_logps` is inert in the pinned loss (only the validated-off OPSM branch reads it) and is
  kept as named provenance, never re-synthesized.

## 12. The TRL adapter

```python
class IRTGRPOTrainer(GRPOTrainer):                       # the ONLY subclass; two overrides; the loss untouched
    def __init__(self, *a, config, state, row_of_item_uid, replay, sampler_state=None, **k):
        self._reward_sink = FreshRewardSink()            # single writer of per-row fresh rewards
        k["reward_funcs"] = self._reward_sink.wrap(k["reward_funcs"])   # wrap BEFORE super(): TRL binds at init
        super().__init__(*a, **k); self.config = config; self.measurement_state = state; self.replay = replay
        self.row_of_item_uid = row_of_item_uid            # catalog uid→row mapping capability, not the catalog object
        self._validate_launch_contract()                 # re-validate launch joins + owned GRPOConfig mirrors
        # NOT self.state: transformers.Trainer OWNS self.state = TrainerState (TRL reads self.state.global_step).
        # sampler_state (restored by checkpoint.load) is consumed once by _get_train_sampler — the lazy-creation
        # site TRL owns is the one hand-off train.py cannot perform itself.
    def _get_train_sampler(self, dataset=None): ...       # CurriculumRepeatSampler (override 1); applies sampler_state
    def _generate_and_score_completions(self, inputs):    # advantages + replay + commit (override 2)
        out = super()._generate_and_score_completions(inputs)     # reward_func (wrapped) filled _reward_sink here
        if not self.model.training:                       # eval routes through here too — never mutate state
            self._reward_sink.clear(); return out
        if self.replay is not None: validate_replay_loss_schema(out)   # text-only replay boundary (tool/VLM keys raise)
        evidence = capture_fresh_evidence(inputs, out, self._reward_sink)  # item_uid+reward+masks+logps;
        reads = self.measurement_state.read_for_advantages()   # owner-stamped snapshot; the adapter never touches the clock
        if self.measurement_state.gate():                 # mechanisms_on (warmup gate)
            staged = compose_advantages(out, evidence, self.replay, reads, self.row_of_item_uid,
                                        self.config, steps_per_generation=self.args.steps_per_generation,
                                        score_logps=self._score_logps)   # consulted only under PaperDrop admission
            if self.replay is not None: self.replay.stage_pending(staged)   # RolloutStore owns the gen→step carrier
        self.measurement_state.commit_step(                            # accumulates windows; advances clock
            aggregate_fresh(evidence, self.config.baseline_signal_form), reads)   # the §6.2 arm is an explicit
        return out                                                     #   config truth, never field-presence
```
Raw fresh rewards and `item_uid` are **not in TRL's `out`** — it returns the group-mean-subtracted advantages, and
reconstructing rewards from them is impossible on unanimous groups (all-pass ≡ all-fail ≡ zero advantage), the
case M1 exists for. They are captured in a scoped, single-writer per-generation carrier (`_reward_sink` → the
`FreshBatchEvidence` value object): the adapter wraps the pure `reward.verify` in a reward function that records
`(row → item_uid, reward)`, and `capture_fresh_evidence` drains it once, joining `item_uid` from `inputs` and
masks/behaviour-logps from `out`. The wrap accepts exactly ONE reward function: the IRT ability/τ²/δ̂ update is
defined on the single binary verifier outcome, so a second reward func would let the IRT state track a different
quantity than the policy loss (a multi-reward arm needs a designated IRT reward first — it raises until then).
`reward.py` stays IRT-free (verification, not capture).
The override mutates IRT state **only in training**; TRL's eval path (`prediction_step`) runs this same
method, so an unbranched override would advance the clock and leak held-out eval rows into the θ̂/τ²/δ̂ windows.

- **`compose_advantages`** is the one place and one order: raw **M1** on fresh (leave-one-out; whole groups are
  within-process, so the LOO is collective-free), raw **M4** on admitted replay, **merge**, then **one M2** over
  the fresh∪replay union so the batch mean is the union mean (Eq 8). `out["advantages"] = ã·A`. The union active
  -token count and the M2 mean numerator/denominator ride **one fp64** `distributed.reduce_sum` of
  `[Σ|w|, score_ok_row_count, Σ_active_tokens]` — issued only when a global quantity depends on it
  (`use_discrimination_weight ∨ use_replay`, read from the rank-identical config passed to the helper; an M1-only arm has all
  weights 1 and TRL's own global count, so it pays no per-generation collective) — and
  `out["num_items_in_batch"]` is set to the **global** Σ_active_tokens:
  TRL's `num_items_in_batch` is a global `accelerator.gather` sum and the cispo/dapo loss divides by
  `num_items_in_batch / num_processes`, so a per-rank-local count under per-rank-local replay would bias the
  DDP-averaged gradient. **Never override `_compute_loss`** — CISPO/GSPO/PPO-clip stay TRL's.
- **The config join** (`validate_trl_args(cfg, grpo_args)`, in this module because it is the only one importing
  the framework) enforces, never warns: `per_device_train_batch_size % num_generations == 0` when
  `cfg.needs_whole_groups_per_process` — the derived predicate naming the three consumers of LOCAL group
  structure: M1's LOO reshape, the `cached_group_mean` staging baseline, and the §6.2 inconsistency signal
  (whole-group-per-process — TRL slices advantages into a contiguous per-process block, so a partial group would
  straddle ranks and hand a group-reader a silently partial group); `gradient_accumulation_steps == steps_per_generation` (EQUAL, not a multiple — a multiple
  >1 runs two generations per optimizer step and the single staged-packet carrier is overwritten); `save_total_limit
  is None` (HF rotation disabled — the IRT layer owns paired retention); `save_on_each_node is False`;
  `dataloader_num_workers==0` under curriculum; `remove_unused_columns is False` (else TRL strips
  `item_uid`/`gold`, breaking reward capture); `off_policy_mask_threshold is None`; `delta is None`,
  `mask_truncated_completions is False`, and `top_entropy_quantile == 1.0` (each silently changes the loss
  mask/clip semantics — off-paper loss shaping that would need a named mechanism); `load_best_model_at_end is
  False` and no ad hoc `generation_kwargs.seed` (both are resume/retention rules whose rationale lives in §16);
  `save_steps % num_iterations == 0` when `num_iterations > 1` (saves land on generation boundaries in every
  arm — §16); under `use_replay`, `use_vllm ∧ vllm_importance_sampling_correction` (the only path on which `out` carries
  fresh behaviour logps for the merge) and, under `trl_cispo_cap`, `replay_max_count_per_rank` either 0
  (count-uncapped — the token budget is the store's bound) or `>= steps_per_generation` (`validate()` already
  scopes the age window and count cap to that arm). `build_grpo_config(cfg)`
  is the single writer of the inner-optimiser GRPOConfig fields (`scale_rewards="none"`, `loss_type`,
  `importance_sampling_level`, `vllm_importance_sampling_mode`, `epsilon=clip_epsilon`, `epsilon_high` —
  `cispo_ratio_cap` under CISPO, else `clip_epsilon_high` — `num_generations`, `num_iterations`, `beta`,
  `sync_ref_model`,
  `use_liger_kernel=False` — liger bypasses the pinned `_compute_loss` path and therefore needs a separate
  contract test before it can be enabled); `scale_rewards` and `use_liger_kernel` are set here only, not
  IRTConfig fields. The trainer launch contract checks cfg.use_replay matches the explicit `replay` collaborator
  and re-validates those owned GRPOConfig mirror fields after `super().__init__`, so a framework mutation cannot
  silently change the inner optimiser.
- **The orchestrator** (`IRTOrchestrator`, a `TrainerCallback`) owns no online state: at each generation's final slice
  it flushes the staged fresh packets to the store, and at the ability cadence it reduces the dense windows and
  calls `apply_refit_boundary` once, then runs the cross-rank hash on the fitted set `{θ̂, Σθ, b, δ_live, gate, q}`
  every refit. Hashing Σθ and the gate is load-bearing: during warmup or a re-close q is uniform and cannot expose
  a b/δ/Σθ divergence, while a divergent Σθ can split the gate and therefore split the collective path. τ² and
  the M2 clip bands are EMAs/percentiles over an all-reduce with no BLAS fit, so they need no hash.
- **Signature tests** pin the overridden methods, the output keys, and `RepeatSampler`'s nesting against the
  pinned TRL, so a bump fails in CI, not at runtime.

## 13. Reward / verifier

Binary Bernoulli, versioned, fail-loud, no IRT coupling. Answer extraction, gold parsing, MC letter/value
handling, parse-failure categories, `verifier_version` (part of the fingerprint), timeout, determinism (same
completion → same reward). Missing gold or a prompt/length mismatch is fatal; an unparseable answer is reward 0
**with a diagnostic category**, never a silent pass. Graded/partial credit is out of scope.

## 14. Distributed

- **Sole collective surface** (`distributed.py`): primitives + dense `[num_items]` integer/float-moment reduces
  + the per-generation `[Σ|w|, score_ok_row_count, Σ_active_tokens]` reduce + `paper_drop` replay-row gather/shard + the
  cross-rank hash.
- **Reduce dense integer sufficient stats `(kᵢ,nᵢ)`, then fit on every rank** — dense because ranks see disjoint
  item subsets under a sharded curriculum (a variable-length reduce would mismatch shapes or force an all-gather);
  order-independent and bit-exact. No fitted-parameter broadcast.
- **Collective wrappers gate on the runtime predicate** (`is_distributed`). Call sites may be entered only from
  rank-consistent config/state decisions, never rank-local facts; reduce sums/counts, never pre-averaged means;
  reduce dtype is per-carrier — int64 counts, fp64 τ²/δ̂
  moments, fp64 for the hot `[Σ|w|,rows,tokens]` vector so row/token counts stay exact in the single union
  collective. `cooperative_raise`
  turns any rank-local failure into an all-rank raise (no deadlock); a cross-rank hash mismatch is an all-rank
  typed abort; an NCCL timeout fails fast and the launcher restarts from the last atomic checkpoint.

## 15. Numerics under bf16

The policy runs bf16; the **IRT layer is an fp32 island** (`O(num_items)` floats). Cast rewards and stored replay
logp provenance to fp32 at the adapter boundary; `out["advantages"]`, the M2 weights, and every stored replay logp
must already be fp32 before `_compute_loss` and otherwise fail loudly. TRL computes current logps inside
`_compute_loss` from ambient model logits, so fully-fp32 ratio math is not claimed unless an owned loss/logp hook
is built and pinned. Do α/Laplace/τ²/δ̂ in fp64; clamp p̃ to
`[eps,1−eps]`; Jeffreys-smooth empirical rates before logit;
Σθ PD via Cholesky/eigen (the prior precision guarantees it — no jitter on the main path). Any nonfinite
a/b/θ/Σθ/advantage/logp/ratio/loss is **fatal** with step/rank/op/dtype/shape/item_uid/row_uid context.

## 16. Checkpoint & resume

- **IRT-atomic + manifest-linked.** Write the IRT set (`measurement_state`, replay shards, sampler/RNG,
  manifest) to `…tmp/` and rename; the manifest **references** the framework policy checkpoint id and records the
  policy backend dict (plain HF vs FSDP/DCP, FSDP state-dict type, policy subdir, completion-marker rule). HF
  rotation is disabled (`save_total_limit=None`); `checkpoint.prune_complete_pairs` prunes `{policy dir, IRT set}`
  only as a unit and never the latest complete (or best) pair — because HF saves and
  rotates the policy inside `_save_checkpoint` **before** the IRT `on_save` fires. `load_best_model_at_end` is
  rejected because Transformers restores only the policy model; best selection/export is pair-level and loads the
  matching policy, IRT state, replay, sampler, and RNG manifest together. Resume scans complete pairs
  whose policy is COMPLETE for the active backend (DCP-backed FSDP requires `.metadata`, not mere directory
  existence); the latest
  pointer is a hint.
- **`schema_version` + explicit nulls;** persist every field verbatim (including the optional
  `CouplingTrajectoryFilter` trajectory state); never infer a field's meaning from key
  presence. The write is cooperative under DDP (`on_save` fires on every rank): each rank writes its per-rank
  artifacts — its replay shard, its RNG snapshot, and its measurement window shard (the local evidence windows
  are per-rank sums of that rank's own fresh rows since their last consuming boundary — the deterministic-fit
  contract covers only state fitted from *reduced* carriers, so no single rank's window copy is the truth, and
  persisting one as a singleton would double-count it `world_size`× at the first post-resume boundary reduce
  while dropping the other ranks' evidence) — into the temp dir, a barrier confirms every shard, then
  rank 0 alone writes the rank-identical singletons (the fitted measurement state, sampler state, manifest —
  one copy is
  the truth under the deterministic-fit contract) and performs the atomic rename; rank-local failures raise
  cooperatively so no rank renames past a missing shard or hangs on a failed peer. The manifest is one flat record with plain required dict sections: `config` is exactly
  `IRTConfig.to_dict()`, `versions` has the pinned stack keys (`vllm`/`torchaudio`/`torchvision` explicit null off
  the vLLM path), `policy_backend` has the completion-marker rule, `retention` has `keep_last` plus the pair's
  own nullable eval-metric fields — the best pair is derived as the metric-argmax over complete pairs, never a
  persisted flag (manifests are immutable after the atomic rename, so a later, better pair could not clear an
  earlier pair's flag and stale "best" marks would accumulate) — and `coupling_thresholds` is the
  simulation-calibrated reporting-threshold artifact
  (explicit null on non-audit runs). Persist
  all RNG — python/numpy/torch-cpu/cuda states as per-rank snapshots (they are process-local), the sampler
  generator once (rank-identical by construction), plus named gens, the dataloader cursor, the replay cursor,
  and the generation clock. **Resume determinism is scoped to what the pinned stack provides** (verified against TRL
  1.7.0 source): state, sampler draws, and data order restore bitwise, and the transformers generation path
  regenerates bit-identically from the restored torch RNG. In the TRL 1.7 GRPO/vLLM path used here, generation is
  not driven by a checkpoint-restored per-request seed schedule; launch validation rejects `generation_kwargs.seed`
  until such a schedule is designed. vLLM logits are batch-composition-dependent, so a vLLM-path resume is guaranteed
  **boundary-clean** (a save lands only on a
  generation boundary with staged packets flushed — no double-commit, no lost packets, identical prompt draws)
  but completion-level bitwise identity is not claimed. The bit-identical-resume gate runs on the transformers
  generation path.
- **Load verifies** schema, fingerprint, world size, manifest completeness, the pinned-stack versions, the
  catalog hash, resume-incompatible config fields (computed by default-deny — every field is incompatible except an explicit
  resume-safe allowlist, so a new state-shaping field is caught automatically), and that the referenced policy
  is complete — **before touching any state.** `load` receives the launch-constructed
  `MeasurementState`/`RolloutStore` (their model/eligibility/admission collaborators are launch-resolved facts
  the checkpoint does not encode), restores them via their own `load_state_dict` after all verification, and
  **returns** them; `scripts/train.py` builds the trainer **after** resume, so the trainer only ever binds
  restored objects and no pre-resume (θ₀, empty-buffer) snapshot survives inside it. A save lands only on a generation boundary with the staged replay packets flushed:
  with `gradient_accumulation_steps == steps_per_generation`, a generation spans exactly `num_iterations`
  optimizer steps (TRL regenerates every `steps_per_generation·num_iterations` microbatches), so at
  `num_iterations == 1` — the replay-permitted regime — every HF `global_step` is already a generation boundary,
  and under `num_iterations > 1` `validate_trl_args` requires `save_steps % num_iterations == 0`: a
  mid-generation save loses TRL's in-memory buffered reuse slices, and resume regenerates them from the
  already-stepped policy — a silent fork of the remaining inner epochs, not a crash. `on_save` additionally
  requires the replay store to have no staged packets. No separate `save_steps %
  steps_per_generation` rule is imposed. A world-size mismatch is **fatal** in `load`; a separate offline `rebalance` re-keys replay shards by
  `row_uid`, sums the per-rank window shards into a new rank-0 shard (zeros elsewhere — the boundary
  reduce-sum is the windows' only consumer, so the sum is the invariant),
  and emits a new manifest — `load` never re-keys online (a silent resume-path mutation).

## 17. Config

46 flat typed fields, **one knob = one effect** (no field gating two mechanisms), explicit phase flags, no
migration cruft. Public config field names state the responsibility they control (`discrimination_weight_form`,
`curriculum_score_form`); paper mechanism labels live in comments/tests and the equation-locked kernels.
`use_discrimination_weight` and `use_replay` are **derived properties** of their form fields
(`discrimination_weight_form!="unweighted"`, `replay_baseline_source!="none"` — "unweighted" and "none" are the
paper's own §6.3 ablation conditions), so a boolean contradicting its form is unrepresentable rather than
validated. No field
that can take only one value: `scale_rewards`, `use_liger_kernel`, `discrimination_weight_norm_scope`,
and `baseline_all_fail_clamp` are **not** fields — the first two are `build_grpo_config`'s fixed output,
discrimination weighting always uses the global union scope, and the all-fail-clamp seam is unbuilt. Precedence `defaults < base YAML < arm
YAML < CLI`; unknown keys fatal after merge; quoted booleans fatal; CLI typed coercion. The merged config is persisted and diffed on resume. `validate()` holds only
IRT-internal cross-field constraints (the framework join lives in `validate_trl_args`); an anti-drift CI test
verifies the settled defaults exactly. Cross-field constraints include: `use_replay ⟹ num_iterations==1` (a
one-way implication — num_iterations==1 without replay is valid); `replay_token_budget>0 ⟺
replay_baseline_source!="none"` (the budget and the source carry one on/off truth); `replay_age_window` and a
nonzero `replay_max_count_per_rank` are `trl_cispo_cap` parameters, set iff that admission arm is selected
(under `paper_drop` they would silently narrow Eq 10's admission set — rejected, not inert);
`use_replay ∧ beta>0 ⟹ sync_ref_model is False` (a moving reference would invalidate replay rows'
collection-time `ref_per_token_logps`); the 1PL-family sources (`panel_rasch`, `online_elo1pl`, `global_mean`)
require `num_dimensions==1` (`num_dimensions` is the single model-family truth — K=1 is the scalar 2PL, K>1
the bifactor MIRT; there is no separate `model_type` field to keep coherent with it); a non-default
`curriculum_score_form` requires `use_curriculum`, and the §6.2 baseline forms are incompatible with
`use_skill_targeting` (else a baseline arm's q is never drawn from, or the skill direction is silently
ignored — the silent-defeat class §24 rejects); the cadence
multiples of §6; enum membership; `num_generations≥2` when `use_baseline`. (`num_dimensions == catalog.K` needs the catalog's K, so it is
enforced at `MeasurementState` construction — the fail-at-construction site — not in `validate()`.)

## 18. Generation & PEFT

vLLM **colocate** or **server** — a TRL knob. SGLang is not an alternative on this build: the pinned TRL 1.7.0
contains no SGLang integration (verified against the wheel source — its only generation paths are transformers
`generate` and vLLM server/colocate), and the replay path's logp provenance (§11) is grounded in TRL's vLLM-IS
output keys, so adopting SGLang would mean owning the generation path as a third private surface — the
many-private-overrides fragility this design caps at two — or switching frameworks; re-evaluate it only at the
second-backend trigger (§28).
The IRT layer requires only a stable request → row correspondence
(fresh rows are positional; `row_uid` is minted only at the replay-store boundary, §2),
G-contiguous prompts, stored sampling logps, and two split invariants: fresh generation batches are whole
G-contiguous groups per process, while the merged fresh∪replay loss leading dimension is divisible by
`steps_per_generation`. Prefer
**full fine-tuning for any future beyond-3B run** if vLLM weight-sync is required; do not bake in a LoRA
assumption (TRL's PEFT sync gathers/merges adapters before update; non-PEFT streams per-parameter via DTensor `full_tensor()` / ZeRO-3
`GatheredParameters`).

## 19. Scale: a property, not a validated target

The IRT layer is `O(num_items)` fp32, replicated, **never sharded** — decoupled from model size and sharding.
That decoupling means the IRT state does not force model-parameter gathers and does not depend on policy sharding
layout. It is an architectural precondition for scale, not a validation result. Two mandates are validated at
trainer construction: any sharded/FSDP policy backend must use `fsdp_state_dict_type=SHARDED_STATE_DICT`/DCP
(plain non-sharded DDP is recorded separately), and the IRT surface must never gather a sharded model.
**32B/MoE is UNVALIDATED and out of experimental scope** (the paper names a 3B base model; the redesign's
smaller workhorse is an ablation-cost decision, not a paper claim). The MoE landmines are
model-side, not IRT-layer, and are recorded here as a future-experiment note, **not built**: train/inference
router mismatch biasing ρ (→ router-aware IS), aux-loss × RL gradient (→ aux-loss-free balancing), router z-loss
for bf16 stability. Re-evaluate them, and a verl re-adapter, only when a run beyond 3B becomes committed.

## 20. Diagnostics (reporting only — never gates)

A leaf module reading **vintage** predictions + the ability trajectory. Feeding any of these into selection would
make the monitor Goodhart-able (§3.9 is emphatic), so they never gate M1–M4. **The line is verdict vs structure:**
a diagnostic VERDICT — a coupling bucket / λ-threshold, an exploit/suspect label, replay-drift, ECE, or an
unknown/unavailable decision — must never suppress, admit, or weight an item, or alter M1–M4. The boundary-aligned
coupling-residual covariance structure derived from the trajectory posterior is not a verdict, so the §3.8
`skill_u_source='coupling_eig'` M5 basis (`u ∝ Σᵢ vᵢ aᵢ` from that structure's leading eigenvector) is permitted —
a measurement geometry refreshed only on the audit cadence with no per-step feedback loop, not a monitor reading
fed back into selection. Computed at log cadence, on-device, reduced once. It reports:
- **§3.9 longitudinal coupling** (Eq 13 + Appendix A): the leave-one-out ability-motion regressor `d_{i,t}`
  (centered so the intercept absorbs static miscalibration and λ measures motion coupling), the per-item logistic
  coupling fit with the post-intercept opportunity Schur complement `O_i`, and the errors-in-variables slope λ
  computed from **boundary-aligned joint-trajectory posterior samples** (marginal plug-in imposes a zero covariance
  — the Appendix-A bias). The `CouplingTrajectoryFilter` supplies the posterior series aligned with the regressor
  cycles; while it has <2 boundaries the slope is reported **unavailable**, never a confident zero-covariance
  result. Bucket thresholds live in the persisted simulation-calibrated threshold artifact, produced offline by
  `calibration.calibrate_coupling_thresholds` — synthetic items drawn from the calibrated bank's (a,b) with
  planted λ, simulated under the run's G, audit cadence, and difficulty-drift prior (G and the cadence shape
  each cycle's Binomial evidence, and the γ prior enters O_i's Schur denominator directly, so all three shape
  O_i's scale), so the artifact is keyed by catalog fingerprint + cadence + G + the drift-prior scale and a
  keying mismatch at launch
  is fatal; the fitter has no hard-coded
  ROPE/FDR/opportunity numbers. Buckets: coupled (λ≈1) / under (λ≪1) / over (λ≫1) / unknown
  (O_i below threshold).
- **ECE**, **unanimous-rate** `mean(p̃ᴳ+(1−p̃)ᴳ)`, the **coarse learnability split** (rising vs flat-low p̃
  trajectory), the **group-origin split** (sample-efficiency contributions by all-pass / all-fail / mixed —
  §6.3's all-fail-asymmetry visibility), and **replay drift** (the §6.3 set: ESS, clipped/masked-token
  fraction, the log-ratio distribution and importance-weight second moment, support-reject rate,
  positive/negative sign balance, acceptance rate and buffer age by frontier band).
- **Observability of paper-omitted biases:** the **D/q divergence** and the θ̂ shift it induces (the tracker
  fits from q-sampled outcomes without estimator-IPW, so under model misspecification θ̂ is biased toward
  frontier items — reported, not corrected), and the **overdispersion factor** (the τ² binomial floor assumes
  κ=1; RLVR outcomes are overdispersed, inflating τ̂²). These make the known limitations visible rather than
  silent.

## 21. Extensions (tiered, not claimed by hooks)

- **Paper-§4 feature predictor — seam-assisted.** The seam is a `FeaturePredicted` source, but the clean case is only a
  STATIC overlay materialising `(a,b)` **once** into a catalog version before training (a frozen; only p̃ refreshes
  per T_q window via `predict`). The required work is the offline/launch materializer: snapshot or deliberately
  gather sharded embeddings, fit/predict `(a,b)`, write a new catalog version, and mark items whose predicted
  `log a` SE exceeds the threshold as `DEMOTED` (ε-floor only). Dynamic item entry is a wall because the books are
  dense `[num_items]` and there is no hot-path resize.
- **§3.11 scaffolding/mastery — wall.** A hinted item is a *new* catalog uid with its own `(a,b)` and explicit
  provenance; building this wall adds `family_id/parent_uid` to the catalog schema as part of the transition,
  not as nullable columns in the current schema. The missing work is a designated owner for the
  probation/unlock lifecycle, curriculum scheduling, parent/child refit isolation, catalog-version transition,
  and the diagnostic handoff. Mastery remains emergent from the score shape; there is no explicit retirement
  step in the current design.
- **collapse-prevention — not in the paper and not a tier.** The clean/seam-assisted/wall tiers classify the
  paper's own further ideas; collapse-prevention is a refused old-codebase mechanism, so it holds no tier.
  There is no config field, hot-path branch, or hook for it
  now. It may only be added later as an opt-in leaf with a concrete objective, one state owner, and tests showing
  it does not alter the paper-default path.

## 22. Warmup and re-entry

One latched hysteretic gate (`GateBook`), flipped only at refit boundaries: `mechanisms_on` opens when
`σ_θ < warmup_sigma_open` **and** the last refit-delta is small, and closes when `σ_θ > warmup_sigma_close`.
Hysteresis is path-dependent, so the gate is **persisted state**, not a recomputed bool; `last_refit_delta`
initializes to `+inf` so the gate stays closed until the first item-refit produces a real `|Δb|`. While closed
(warmup or a re-close under domain shift), the mechanisms disengage and the curriculum samples uniformly; the IRT
state keeps tracking. A re-close touches neither θ̂ nor Σθ; θ̂ is reset
only when the catalog/domain changes enough to make the posterior semantically invalid (a new catalog version).

## 23. Logging / metrics / manifest boundary

Modules own their metrics; diagnostics are side-effect-free readers. stdout = concise progress; the tracker
(rank-0) = scalar/time-series metrics at log cadence; disk = manifests (every artifact + library/model/tokenizer
/verifier versions), JSONL diagnostics, checkpoints. The IRT-owned hot path adds no per-generation host syncs:
diagnostics run only at log cadence, and IRT metrics are accumulated on device and reduced once at that cadence.
TRL's own pinned generation/loss paths may emit framework metrics; the redesign does not claim to remove those
without taking over more TRL internals.

## 24. Error handling / fail-loud philosophy

Config/data errors → typed exceptions at load. Internal invariant violations abort all ranks (cooperative raise
via the collective surface). NaN/Inf anywhere in an IRT read/advantage/logp/loss is fatal with row/item context.
Checkpoint load verifies everything before touching state. No feature silently no-ops on misconfiguration: a
value that would silently defeat a mechanism (`ability_update_freq=0`, a zero replay budget under a replay arm, a
nonzero admission cap below `steps_per_generation`) is rejected in `validate`/`validate_trl_args`.

## 25. Eval and the ablation ladder

Table-2 / §6.3 arms **A–F as named config presets** over parameter-source classes (A: GRPO uniform; B:
OnlineElo1PL; C: PanelRasch; D: Panel2PL unit-weight; E: Panel2PL + M2; F: adaptive 2PL + δ̂). `scripts/eval.py`
computes the §6.4 schema — held-out pass rate (per freshly-generated rollout **and** per gradient step), the
D-uniform IPW-corrected rate, ECE, unanimous-rate, replay drift, the per-skill generalization gap (from
`catalog.held_out`, never trained on), parameter-quality correlation, cross-dataset transfer, `N_amortize` — and
**never mutates measurement state**. `scripts/analyze.py` renders runs → tables/plots deterministically (a
separate step from computing the metrics).

The §6.4 report also carries the **group-origin split** (sample-efficiency by all-pass / all-fail / mixed
groups — the all-fail asymmetry the paper says to keep visible), read from the training-time diagnostics and
rendered per arm by `scripts/analyze.py`.

**Datasets and models.** GSM8K (easy end, clear verification), MATH500 (middle), AIME (stress, small test set,
not a primary benchmark); OOD checks on Codeforces-style coding. The paper names a 3B-parameter base model. This
redesign proposes a small workhorse (0.5B-Instruct) for extensive ablation plus a 3B headline/stretch; that split
is a compute decision outside the paper claim, and the small model is why the learnable-band precondition (§5)
matters (much of AIME/MATH sits outside the band for a small model, so it would measure noise).

**Empirical grounding (calibration-analysis gate, not hard-coded prose constants).** `scripts/analyze.py` must
recompute the method-shaping bank checks from the response matrix, calibrated catalog manifest, verifier version,
and model snapshot: unanimous-group rate `p̃ᴳ+(1−p̃)ᴳ` at G=4, all-fail/all-pass split by model, correlation of
`|a|` with `p̃(1−p̃)` inside the informative band, and the in-band 5th–95th spread of `|a|`. The report records
the catalog fingerprint and command, and Gate 11 fails if the values are missing or stale. The design decision
these checks must support is qualitative and testable: M1 should recover a substantial no-gradient regime, and M3
should have independent discrimination and frontier factors rather than a redundant score. M1's
variance-optimal α still self-corrects for an untrusted prior by construction: as τ²→∞ (a mis-fit or
truncation-quarantined item) α→1 and the baseline collapses to the item's own leave-one-out mean, so M1 stays
unbiased even where `p̃` is stale. That is why the only untrusted quantity a non-OK item can inject into the
gradient is the M2 weight, and forcing that weight to 1 for RASCH/DEMOTED/QUARANTINED rows is both necessary and
sufficient (§9).

**Run plan.** The implementation supports the full ablation matrix via config; the *run* plan is deliberately
minimal, because most cells are deferred to a later compute decision rather than run up front. The essential
runs and why each is essential: **vanilla GRPO** (the reference point); **IRT-Full** (the headline); the
**M2 row-weight form** ablation `unweighted vs |a| vs |a|p̃(1−p̃) vs |a|²` (the single measurement-derived bet —
whether discrimination weighting helps learning, not just the ability estimate); and the **M4 current-vs-cached**
replay contrast (isolates the current-ability baseline from replay itself). Everything else — the full A–F
ladder, the M3×G sweep, replay×inner-correction — is config-supported and deferred.

**Baselines are re-implemented on our rails, not vendored,** so attribution is clean. EBPO is our M1 with the
prior pooled to the `GlobalMean` source; the §6.2 heuristic curricula (length/entropy/inconsistent) are the
`baseline_curricula` arms. DOTS, ExGRPO, and AR³PO are deferred comparison baselines, not claimed implemented;
promoting any requires a concrete baseline module contract and test gate before it can appear in a run matrix.
Reporting: pass rate per-rollout **and** per-step, wall-clock-to-80%, 5 seeds ± std, and **dual compute
accounting** (train-only **and** total including the one-time panel rollouts, with `N_amortize` = panel cost /
per-run rollout saving) — because the panel is a fixed cost the online baselines A/B do not pay, so reporting only
total compute would hide, and only train-only would flatter, the method; both keep it honest.

## 26. Testing strategy

Eleven gates, each mapping a regression class the audits found to a check; each phase ships its gates green:
1. **kernel exact-equation** (M1–M5, τ², build_q; catches paper-drift).
2. **DDP rank-identity** (dense-reduce bit-exactness incl. disjoint-rank subsets; CPU-fp64 fit bit-identity;
   cross-rank hash detects a perturbation; the global-num_items normalizer under **unequal** per-rank replay).
3. **checkpoint round-trip** (bit-identical resume incl. sampler RNG; atomic dir rename; verify-before-restore;
   world-size fatal-load + offline rebalance; paired retention interleavings).
4. **row-packet integrity & replay** (row_uid alignment; bank-wide read for a replay item absent from fresh;
   missing behaviour-logp raises; fp32 stored replay provenance; paper_drop default; CISPO cap resolution;
   union-M2 order; store timing).
5. **TRL signature** (overrides, output keys, `_compute_loss` reads, `RepeatSampler` nesting — against an
   installed pinned TRL). The adapter contract was grounded on fetched `trl==1.7.0` source plus the pinned
   dependency sources; already read verbatim in 1.7 are the `_generate_and_score_completions` method + its
   train/eval call sites, the reward-func kwarg column threading, `RepeatSampler` nesting, `scale_rewards="none"`
   semantics, all-rank callback dispatch, the absence of any replay buffer in base `GRPOTrainer` (TRL also ships
   an experimental `GRPOWithReplayBufferTrainer`, not used here), and the `cispo` one-sided
   clamp. **Confirmed against fetched source for the pinned stack** (the §28 version set — §28 is the single
   owner of the pins; vLLM on the replay/vLLM path): the advantage block does
   `advantages = rewards − mean_grouped` under the `scale_rewards != "none"` std gate; `_compute_loss` divides by
   `num_items_in_batch / num_processes` for cispo/dapo/vespo and by per-rank-local normalizers for the others
   (the global-count rationale); `old_per_token_logps` falls back at the key level when the key is absent;
   `split_tensor_dict` floor-chunks and drops a tail; Transformers saves and rotates the policy checkpoint before
   `on_save`; `vllm_importance_sampling_correction` exists under that name (default True; canonical fields are
   `vllm_importance_sampling_clip_max/min`; deprecated `_cap` still maps to `clip_max`);
   `vllm_importance_sampling_mode` has the four source modes and VESPO rejects sequence modes; `vllm_mode`
   default is `"colocate"`; and `off_policy_mask_threshold` exists (validated None). The new eval-only
   `num_generations_eval` field does not affect the training path. The per-wheel source locators for these
   behaviours are recorded once, in `TEST_PLAN.md` Gate 5 — the gate that pins them; this section states the
   behaviours, the gate owns the line-range evidence (one definition site, so the two cannot drift).
6. **numerics / bf16 boundary** (fp64 paths match; the fp32-island checks fire; core imports without
   TRL/Transformers installed).
7. **verifier math-equivalence.**
8. **simulate-all-paths** (M1→M5 + replay + δ̂ on a toy bank, 1- and 2-rank; gate opens; warmup samples
   uniformly; commit once per generation; clock/refit order under `steps_per_generation>1` and regen resume;
   the θ/τ/δ/b window separation; cadence guards).
9. **diagnostics reporting-only** (no state mutation; λ unknown below the opportunity threshold; the
   synthetic-exploit injection fires under vintage but is laundered under live; known-λ recovery; trajectory
   posterior gating).
10. **scientific validity & IRT numerics** (held-out leakage; MIRT intercept-vs-difficulty parametrization;
    overdispersion and D/q-divergence observability; silent-defeat config rejection; the m2 degenerate-denominator
    guard; the EM-convergence gate).
11. **calibration-grounding artifact**: recompute the §25 empirical bank checks from the response matrix and
   catalog manifest, record the command/fingerprint/model snapshot, and fail if the report is missing, stale, or
   contains hard-coded values not derived from the artifact.

## 27. Phasing (correctness-first internal build order)

Scope is everything incl. MIRT + δ̂ + the §3.9 estimator. Build order so each layer is validated before the next
reads through it:
1. **Core spine:** catalog (+ fingerprint) · measurement_state (+ books, two windows) · prediction · ability
   (Laplace + δ̂) · mechanisms (M1/M2/M3) · reward · distributed · config · adapters/trl (compose_advantages,
   config join) · checkpoint.
2. **Replay (M4):** rollouts + cispo-cap admission + guarded merge + global union num_items.
3. **MIRT + M5:** vector aᵢ + bifactor mask + m5 kernels + skill direction u + full Σθ.
4. **Coupling diagnostic:** §3.9 estimator + CouplingTrajectoryFilter. Paper-§4 feature prediction remains a
   seam-assisted static materializer, and scaffolding remains a wall (§21); neither is in this phase until it has
   explicit owners and gates.

Each phase ships its §26 gates green before the next begins.

## 28. The portability boundary

The core (`catalog/measurement_state/prediction/ability/mechanisms/rollouts`) has **no TRL/Transformers import**
and is exercised by tests that require PyTorch but no training framework; only `adapters/trl.py` touches TRL. Build the TRL adapter now, hard-pinned to
the downstream stack that was actually sourced: `trl==1.7.0`, `transformers==4.57.6`, `accelerate==1.12.0`,
`torch==2.11.0`, `datasets==4.7.0`, and when the replay/vLLM path is enabled `vllm==0.23.0` plus vLLM's exact
torch-family pins `torchaudio==2.11.0` and `torchvision==0.26.0`. TRL 1.7.0 itself only floors/ranges these
dependencies, and vLLM 0.23.0 exact-pins the torch family, so the project owns the exact stack rather than
inheriting it from TRL metadata. The load-bearing behaviours live downstream (checkpoint order =
transformers; prefetch/sampler = torch; FSDP/DCP layout = accelerate; vLLM IS keys and colocate semantics =
vLLM/TRL), so `validate_pinned_versions` validates the whole active stack at import and the manifest records each
version explicitly, with `null` for inactive optional leaves. Re-evaluate verl the moment
MoE-30B+ becomes a committed experiment — porting is then a second backend design. The pure equation kernels are
expected to carry over; replay admission, sampler semantics, loss-batch schema, normalization, and checkpoint
integration must be rebuilt and verified for that backend.

Promotion is blocked until the project dependency files outside `docs/redesign` pin this exact active stack. A
local environment or root requirements file that resolves to a different TRL/Transformers/vLLM stack fails
TEST_PLAN Gate 5; source-grounded design text alone is not a runtime pin.
