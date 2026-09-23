# Why the structure stays small — and how to extend it

Companion to `DESIGN.md` (the spec) and `ANTIPATTERN_CATALOGUE.md` (the old-code anti-pattern catalogue). This document
says *why* the design is shaped as it is, and *how* to extend it without re-growing the old complexity.

## The lesson under all the others

The IRT method is ~80 LOC of pure kernels; the old implementation was ~24 K LOC. **The complexity was never the
algorithm — it was structure.** Every principle below is a corollary, and the design's whole thesis (one
calibrated object `p̃ᵢ(θ_t)`, read at defined points) exists to keep the structure as small as the method.

## The principles (anti-pattern → why → applied)

**One owner of time, not diffuse state.** `[old: A1–A4]` Old: mutable state scattered across the trainer, six
callbacks, and a coordinator, wired by back-pointers and init-order traps, with no single answer to "who writes
the ability EMA / buffer / shrinkage state." → `MeasurementState` is the single owner of time; one writer per
side effect; the kernels hold no state. A single-owner property re-leaks at the **orchestration** layer if you
let it — the generation clock must advance only in `commit_step`, and one `apply_refit_boundary` must own the
sub-refit order, or the diffuse-ownership disease returns one layer up.

**Abstractions must earn their place; defer speculative seams.** `[old: A5]` Old: a dual-estimator ABC (VI +
MAP, never swapped), a curriculum-trainer subclass + an unused mixin, string dispatch duplicated across three
modules, phase enums used as lookup tables — each adding indirection without removing complexity. → One
estimator (Laplace — it *is* the Gaussian ELBO solution, so VI bought noise not capability); one earned seam
(the measurement-source, because the A–F ladder is literally that axis of variation); concrete classes over
registries; warmup is a state predicate, not an enum. The `StepAdapter`/`IRTBatch` portability abstraction is
deferred until a second backend exists — building it for one backend is the anti-pattern itself.

**No optional-path explosion; presets, not flag soup.** Old: five `use_*` flags × nested conditionals = 2⁵
combinations, most untested, with undocumented dependencies; disabled branches rotted silently. → M1–M3 a
coherent default; kernels composed in one place; the A–F arms are named presets; degenerate math is free (a 1PL
source has `a≡const` ⇒ the M2 weight is 1 with no call-site branch).

**Lock to the paper; silent drift is the worst complexity.** `[old: E1]` Old: the code had quietly diverged
from the spec — a softmax-zscore curriculum vs the paper's linear mix, MC-VI vs Laplace, step-based warmup vs
the σ_θ gate, a diagonal SEM vs the full Σθ, a symmetric support test vs CISPO's one-sided clip. The
"complexity" wasn't even implementing the paper. → Every kernel is locked to a paper equation, and the
exact-equation unit tests are the central gate.

**DDP by reduced integer stats + identical fits, not rank-0 broadcasts.** `[old: B1]` Old: rank 0 fit on
all-gathered data, then five ordered broadcasts — deadlock-prone, scale-incompatible, with a rank-local special
case. → Reduce dense integer sufficient stats `(kᵢ,nᵢ)` (bit-exact, order-independent), fit identically on
every rank, no broadcast on the common path; collectives gate only on `is_distributed`; reduce sums, not means.

**Checkpoint by explicit schema, IRT-atomic + manifest-linked; persist named state verbatim.** `[old: C1/C2]`
Old: ten-level nested dicts, six edit-sites per new field, schema inferred from key presence, meaning re-derived
from field presence/counts on load (a recurring resume-bug source). → `schema_version` + explicit nulls; the IRT
set is directory-atomic and the manifest references the framework checkpoint; the warmup gate is persisted
state, not re-derived from a step count.

**One concrete adapter; verify library claims against source.** `[old: E4]` Old: six TRL-private overrides, two
already drifting; and a factually false claim ("TRL 1.x removes the extension contract") that propagated
unchecked and would have pinned the build to an EOL version. → Two overrides: one stable output-key contract and
one pinned internal sampler contract, never the loss; the false claim was caught only by pulling the wheel and
reading the source. A stale claim in a doc is as dangerous as a bug; verify external-system claims against source,
and pin the **stack**
(trl/transformers/torch/accelerate/datasets), not just the top library — the load-bearing behaviours (checkpoint
order, prefetch, FSDP/DCP layout) live downstream. TRL floors most dependencies while ranging vLLM, and the
sourced vLLM 0.23.0 package pins Torch 2.11.0, so the project must pin the active stack exactly rather than
trusting the top-level TRL requirement.

**Extensibility is verified, not declared.** A "designed-for" claim is only proven at first build. The §3.9
diagnostic needs a boundary-aligned trajectory posterior carrying cross-time ability uncertainty; independent
per-refit snapshots and a single latest covariance cannot support the cycle-level regression. Size the audit
ledger for what the extension actually needs, and adversarially check every "designed-for" against the code that
must supply it.

**Comments explain the code, not its history.** A comment cites the invariant it protects and the paper equation
it implements — never the review pass, decision doc, or date that produced it. The history is churn; the
invariant is the contract.

## The extensibility contract

### The principle
Extensibility here does **not** come from many hooks (the old code had those — they killed it). It comes from a
small, pure, training-framework-free core (PyTorch tensors only, no TRL/Transformers dependency) plus exactly one
earned seam (the measurement-source). You extend by adding a concrete source or a new reader, not by threading
another flag through a 2⁵ matrix.

### The three tiers

Already in the scoped build, not an extension tier: **§3.3 δ̂** and the **§3.9 coupling trajectory-posterior path**.
δ̂ is part of the Phase-1 ability logic (live/vintage books, one-step-ahead read/commit ordering,
rank-identical dense evidence reduce). The §3.9 path has a named owner (`AuditLedger` +
`CouplingTrajectoryFilter`), required leave-one-out boundary ingredients, explicit-null inactive persistence, and
reporting-only tests. Treating either as future seam-assisted work would contradict the design.

**Tier 1 — CLEAN (config, or one concrete class):**

| Extension | Plugs in | Touches |
|---|---|---|
| **A–F ladder** | a `parameter_source` preset | config only |
| **M5 / MIRT** | already MIRT-first (`uᵀa`, K=1 = scalar) | `u` source + bifactor catalog |
| **IRT-layer FSDP compatibility** | O(num_items) replicated IRT state | model/train config only; this says nothing about an unvalidated 32B/MoE experiment |

**Tier 2 — SEAM-ASSISTED (the seam exists; explicit work is required):**

| Extension | The seam | The work / caveat |
|---|---|---|
| **§4 feature predictor** | a `FeaturePredicted` source | clean only for a STATIC overlay materialised into a catalog version before training; dynamic entry hits dense `[num_items]` books |
| **Inner-optimizer swap** | `loss_type` config | clean only for losses keeping the `advantages`+`num_items_in_batch` contract; a loss needing `scale_rewards≠none`, `num_iterations>1`, liger, or a different replay mask breaks it |
| **Curriculum sampler** | `_get_train_sampler` | couples to TRL's internal `RepeatSampler` nesting in addition to the generation output-key override; needs lazy-q + a checkpointed cursor + `num_workers=0` |
| **New dataset/domain** | a new catalog version | rebuild panel calibration + verifier + fingerprint + response matrix + tags |
| **§6.2 entropy baseline arm** | `curriculum_score_form` + `BaselineSignalBook` | length/inconsistent ship now; entropy's signal source is a third pinned TRL read (token entropy) that must be declared in `aggregate_fresh` and source-pinned; `config.validate` rejects the form until then |

**Tier 3 — WALL (a real addition, not a config flip):**

| Extension | Why it's a wall |
|---|---|
| **32B/MoE experiment support** | unvalidated and out of current experimental scope; router mismatch, aux-loss/z-loss, weight-sync, and likely verl re-adaptation are model/framework work that must be designed when a run beyond the paper's 3B scale or the redesign's smaller ablation workhorse is actually committed |
| **2nd backend (verl)** | the M1/M2/M4 math lifts, but the advantage/replay plumbing does not move verbatim — `num_items_in_batch`, the vLLM-colocate IS keys, `_compute_loss` semantics, `_get_train_sampler`, the CISPO-cap replay path are all TRL contracts |
| **Scaffolding / item-families** | the probation-pass + measured-unlock lifecycle touches curriculum scheduling, parent/child refit isolation, catalog versioning, and the diagnostic; "unlock via the reporting-only diagnostic" needs a designated owner |
| **Graded-response / 3PL-4PL** | binary is baked in everywhere — the verifier, `(k,n)` stats, the Bernoulli MAP, τ², the Binomial ledger. Graded needs category stats; 3PL/4PL need guessing/slip params across prediction, calibration, Fisher, diagnostics |
| **Online `a`-refit** | refitting `a` rotates the MIRT basis and invalidates the coupling motion (`a`-frozen is a hard gate). Needs a shadow-panel + basis re-anchoring |
| **`S(p,G)`-as-target** | making it a sampler objective that minimises unanimous groups under a fixed budget violates the diagnostics-never-gate split; needs a new objective + possibly adaptive `G` |

### The meta-point
Every "designed-for" is provisional until its first real build. The honest split is **3 clean · 5 seam-assisted
· 6 walls** — the walls are not flaws but the correct cost of the paper's deeper extensions, named here so the
next experimenter budgets for them instead of discovering them mid-build.
