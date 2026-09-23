# Generalized Redesign Audit Rules

This is a reusable audit matrix for the psychometric-RL redesign. It
consolidates the standing rules without replacing the authoritative sources:

All paths are relative to this document's directory, so the doc set is
move-proof:

- `PPO_AdaptiveMeasurement_paper.pdf` is the method source.
- `DESIGN.md` is the design source.
- `ANTIPATTERN_CATALOGUE.md` is the anti-pattern catalogue (the predecessor
  codebase's recurring structural mistakes, with each entry's redesign rule).
- `LESSONS.md` is the structural and extensibility rationale.
- `coding_protocol.md` is the engineering protocol.
- `skeletons/TEST_PLAN.md` is the verification gate map.
- `DDP_OPERATIONS.md` is the long-run distributed operations runbook (NCCL
  triage, SDC playbook, determinism-as-replay-oracle). The distributed
  CONTRACT it deliberately does not restate lives in DESIGN §14/§6/§8 and
  `distributed.py`.
- The standing audit stance is also binding: interrogate the design as a
  draft under total scrutiny, with "conforms; no change" as the default
  verdict — a change needs a cited violation, not a plausible improvement —
  and land every finding, decision, and rationale in the authoritative
  documents in place, never in new notes or versioned files.

**Repo move.** This directory is the complete development seed for the new
repository: every authoritative source above is in-tree, and the whole tree
moves as one unit with no external dependency. Three sources were materialised
in-tree for that purpose, and for the redesign the in-tree versions are the
authoritative ones: `PPO_AdaptiveMeasurement_paper.pdf` (verbatim copy — the
method source is immutable), `coding_protocol.md` (the engineering protocol
with its repo bindings rebound to this doc set: spec-of-record → the paper +
`DESIGN.md`, verification gates → `skeletons/TEST_PLAN.md`, the frozen stack →
DESIGN §28, distributed references → DESIGN §14 + `DDP_OPERATIONS.md`), and
`DDP_OPERATIONS.md` (the generalised successor to the old repo's
`docs/ddp_contract.md`: the durable operational runbook carried, the
old-implementation runtime timeline and INV-1..9 deliberately not). The old
repo's `docs/PPO_AdaptiveMeasurement_paper.pdf`, `docs/coding_protocol/` and
`docs/ddp_contract.md` remain in place, authoritative for the OLD codebase
only — the two doc sets serve different codebases and carry no sync
obligation. References to the old `irt_grpo/` in `ANTIPATTERN_CATALOGUE.md`/
`DESIGN.md` are prose about the catalogue's historical subject, not live
dependencies — and unambiguous, since the redesign's package is `irt_rl/`. `config.py`'s default `catalog_path` names a data artifact
regenerated per repo.

The rules below are intentionally generalized. They name durable invariants,
evidence obligations, violation patterns, principled fixes, and verification
signals rather than current implementation line numbers. When a concrete
implementation evolves, re-apply the rule by tracing the new owner, producer,
consumer, and verification gate.

## How To Use This Matrix

For every proposed change, walk the matrix in this order:

1. Identify the governing source for the claim: paper, design spec,
   anti-pattern catalogue, lessons, coding protocol, library source, or test
   gate.
2. Convert the claim into an evidence obligation of the correct type.
   Quantitative claims need measurement; code-state claims need reads;
   "every" or "only" claims need enumeration; method claims need derivation;
   library claims need source verification.
3. Find the owner before adding state, validation, logging, metrics,
   checkpoint fields, or cache invalidation.
4. Prefer making invalid states unrepresentable over probing for them later.
5. Apply the deletion test to every abstraction, helper, field, branch, and
   seam.
6. After editing, re-read the touched artifacts and all changed concepts'
   reference sites. A change is done only when the artifact contains the rule
   or contract as intended.
7. Emit the required per-change audit: coding-protocol conformance,
   anti-pattern regression check, and first-principles soundness.

## Planning And Review Discipline

### W1. Explore before planning

- Rule: no substantive plan or fix is drafted until the concrete bug/design
  story is traced through named files, callers, callees, and at least one
  representative path.
- Violation pattern: acting on a vague category such as "DDP bug", "config
  smell", or "resume issue" without a concrete producer, consumer, and failure
  mode.
- Evidence required: file reads, call-site enumeration, entry-point walk, and
  the exact config or lifecycle point at which the issue manifests.
- Principled fix: restate the claim concretely, then let the traced invariant
  determine the change.
- Verification: the plan or audit report can name what flagged the issue,
  the concrete problem, the source evidence, and dismissed false positives.

### W2. Disposition every external finding

- Rule: when the trigger is an audit or review with multiple findings, every
  item receives an explicit disposition: keep, skip with reason, or subsume
  under another fix.
- Violation pattern: silently dropping a finding because it is inconvenient,
  preexisting, or outside the first edit that came to mind.
- Evidence required: list each finding and its rationale.
- Principled fix: accept real bugs, reject hypothetical or over-engineered
  fixes with named evidence, and defer only with severity, location, and reason.
- Verification: no review item lacks a disposition.

### W3. Design alternatives before new mechanisms

- Rule: any new mechanism, public API, module boundary, checkpoint schema, or
  distributed coordination shape needs materially different alternatives
  considered before selection.
- Violation pattern: shipping the first plausible design, adding a seam because
  it seems flexible, or accepting a reviewer-proposed fix without checking if
  it is itself a band-aid.
- Evidence required: at least two distinct designs or a written reason the
  change is too small/obvious for alternatives.
- Principled fix: choose the smallest design that makes the invalid state
  unrepresentable and concentrates real complexity.
- Verification: rejected alternatives are named with why they lose.

### W4. Review before broad tests for substantive changes

- Rule: structural, numerical, distributed, checkpoint, public API, or method
  changes require a skeptical review before treating tests as the final gate.
- Violation pattern: running tests to bless a design that has not been checked
  for ownership, scope drift, simpler alternatives, and hidden regressions.
- Evidence required: review lens covering goal alignment, refinement over
  accretion, distributed/scale readiness, functional regression, completeness,
  merge readiness, and simpler principled alternatives.
- Principled fix: resolve material review findings before broad verification.
- Verification: no critical, high, or medium review findings remain, or each is
  explicitly deferred with rationale.

### W5. Acceptance criteria describe observable behavior

- Rule: every planned fix has observable acceptance criteria, not only
  implementation tasks.
- Violation pattern: "add helper", "update config", or "run tests" as the
  acceptance condition.
- Evidence required: behavior that would be seen in tests, docs, source, or a
  run.
- Principled fix: restate each criterion as an externally checkable outcome.
- Verification: each kept finding maps to at least one observable criterion.

## Source Authority

### A1. Respect the authority split

- Rule: method semantics come from the paper; ownership, runtime protocol, and
  module boundaries come from the design spec; known failure modes come from
  the catalogue and lessons; engineering discipline comes from the coding
  protocol.
- Violation pattern: a file comment, skeleton, or implementation silently
  chooses a behavior that differs from any authority, or "fixes" a conflict by
  adding a local caveat instead of reconciling the owning document.
- Evidence required: cite or read the relevant source section and the local
  artifact being changed.
- Principled fix: update the owning artifact in place, or change the dependent
  artifact to match it. Do not create competing design notes.
- Verification: source and dependent artifact state the same rule with one
  owner and no alternate vocabulary.

### A2. Treat the redesign as a draft

- Rule: the current redesign earns reuse only where it already satisfies the
  paper, spec, catalogue, lessons, protocol, and prompt-level constraints.
- Violation pattern: preserving a draft interface because it exists, or
  tolerating a known smell as "close enough."
- Evidence required: name the rule the existing shape satisfies; if it does
  not, classify the violation.
- Principled fix: re-derive the shape from the invariant. Delete or replace
  draft code when deletion removes accidental complexity.
- Verification: the resulting shape is simpler because the invariant is owned,
  not because a symptom is suppressed.

### A3. Treat old code as negative evidence

- Rule: the old implementation is a catalogue of failure modes, not a source
  to copy.
- Violation pattern: importing old structure, lifecycle, flags, private
  reach-through, or checkpoint habits into the redesign because they once
  worked.
- Evidence required: map the old pattern to the catalogue family it belongs to.
- Principled fix: implement the redesign rule that eliminates the failure
  class.
- Verification: the new artifact cannot reproduce the old failure class under
  a different name.

### A4. No backward-compatibility shims for internal evolution

- Rule: this is active research code, not a shipped public library. Internal
  names, formats, call sites, configs, and artifacts are migrated or
  regenerated; old and new paths are not supported in parallel.
- Violation pattern: aliases, re-exports, dual field names, loader branches for
  old schemas, or `None` fallbacks kept only for updated internal callers.
- Evidence required: enumerate current callers and persisted artifact needs.
- Principled fix: rename once, migrate all current references, regenerate stale
  artifacts, and delete the old path.
- Verification: no `old_name or new_name`, compatibility branch, or legacy
  fallback remains except a named live-run or third-party-version exception.

## Method Fidelity

### M1. Equation-locked kernels

- Rule: every mechanism kernel implements the paper equation exactly by
  default. A different kernel is an ablation, named, default off, and isolated.
- Violation pattern: substituting a softmax for a linear proposal, stochastic
  VI for deterministic Laplace when the design requires Laplace, diagonal
  uncertainty for full covariance, symmetric support for a one-sided cap, or
  training-gradient IPW when the paper uses diagnostics only.
- Evidence required: derive the equation from the paper section and compare
  every operand, divisor, dtype island, and cadence.
- Principled fix: make the paper path the simple path. Move non-paper variants
  to opt-in leaves with explicit names and tests.
- Verification: exact-equation tests cover closed forms and mutation cases.

### M2. One shared prediction object

- Rule: all mechanisms read the same calibrated/adaptive prediction object at
  defined times. Live, vintage, and bare-latent predictions are separate named
  reads, not modes guessed by callees.
- Violation pattern: recomputing prediction state in multiple places, passing
  implicit mode flags, or letting diagnostics read live predictions when the
  audit requires vintage.
- Evidence required: trace each prediction consumer and identify which read it
  requires.
- Principled fix: expose explicit read carriers and pass them to pure kernels.
- Verification: consumers cannot access mutable measurement state directly.

### M3. Baselines remain action-independent

- Rule: any baseline that scores an action must not include that action's own
  reward evidence. Cross-step corrections must also be one-step-ahead.
- Violation pattern: including the current completion in its baseline, or
  updating adaptive difficulty from the current group before scoring it.
- Evidence required: temporal walk of read, score, commit, and refit for every
  training/eval entry point.
- Principled fix: make read-before-update a carrier passed into the commit.
- Verification: tests inject all-pass/all-fail/mixed groups and replay/resume
  paths.

### M4. Calibration validity is load-bearing

- Rule: discrimination drives training decisions, so calibration validity is a
  training contract, not only a diagnostic.
- Violation pattern: silently taking absolute value of negative
  discrimination, using noisy discrimination as informative, leaking held-out
  items into training, or letting presentation/content/verifier drift continue.
- Evidence required: enumerate validity states, training masks, refit masks,
  and eval-only paths.
- Principled fix: derive one run eligibility view from catalog identity plus
  run presentation facts; pass it explicitly.
- Verification: held-out and invalid rows cannot enter high-band training
  paths, and only safe rows enter floor exposure.

### M5. Diagnostics report, never gate

- Rule: diagnostics may expose calibration, coupling, overdispersion, replay
  drift, and D/q bias, but may not suppress, admit, weight, or select training
  rows unless the design explicitly adds a new mechanism.
- Violation pattern: using a coupling verdict, exploit label, or drift metric
  to change curriculum or replay on the hot path.
- Evidence required: trace every diagnostic output to its consumers.
- Principled fix: keep diagnostic output in reporting/logging artifacts; if a
  future control loop is desired, define it as a separate mechanism.
- Verification: diagnostics can be disabled or unavailable without changing
  training semantics.

## Ownership, State, And Data Flow

### O1. One mutable owner

- Rule: every mutable book has exactly one owner, and that owner serializes it.
- Violation pattern: counters, buffers, gates, residuals, stats, or clocks
  written by multiple objects, callbacks, or framework hooks.
- Evidence required: enumerate every writer and every serializer for the
  state.
- Principled fix: move mutation and serialization to one owner; pass snapshots
  outward.
- Verification: no other object mutates the state or reconstructs it on load.

### O2. No incidental scratch state

- Rule: data flows through explicit arguments and return values, not instance
  fields written by one method and consumed by another.
- Violation pattern: reward sinks, cached masks, sampled propensities, replay
  staging, or gaps stored on a trainer and consumed by another private method
  because framework call order happens to allow it.
- Evidence required: lifecycle walk across generate, score, loss, callback,
  save, eval, and resume paths.
- Principled fix: use scoped carriers with one producer and one consumer, or
  store pending state on the object that both lifecycle sites already hold.
- Verification: reversing unrelated framework calls cannot silently corrupt
  the method; failures are loud at the boundary.

### O3. No reach-through

- Rule: objects expose intent-level methods; callers do not poke private state
  or call unbound superclass/private methods to bypass local overrides.
- Violation pattern: cross-object private writes, trainer-private access from
  reward wrappers, or deliberate bypass of a framework override.
- Evidence required: search for private-field access and unbound private
  method calls around the touched area.
- Principled fix: move the needed behavior behind a named owner method or pass
  the data through a carrier.
- Verification: call graph crosses only public/intended boundaries.

### O4. Branches and modes earn their place

- Rule: a branch must represent a mathematical case, input/schema validation,
  numerical safety, external-library boundary, rank-consistent sync decision,
  or true lifecycle phase.
- Violation pattern: branches compensating for late construction, optional
  collaborators, mixed responsibilities, class identity, ambiguous truthiness,
  sentinels, or disjoint mode arms in one function.
- Evidence required: classify every new branch and enumerate the producers of
  the values it tests.
- Principled fix: resolve mode at construction or split the behavior into
  named typed state/strategy.
- Verification: consumers read resolved state, not raw dicts, class identity,
  or truthiness.

### O5. Optional values are boundary-only

- Rule: an internal required value must not be disguised as optional and
  back-filled by the callee.
- Violation pattern: `None` default, truthy fallback, or ternary fallback for a
  value every current caller already has.
- Evidence required: caller trace for every optional parameter or collaborator.
- Principled fix: make required values required, or bind a no-op/strategy at
  the boundary.
- Verification: the active path has no repeated optional checks for the same
  collaborator.

### O6. Same-shaped siblings travel as one typed carrier

- Rule: when two or more same-shape, same-dtype values describing one
  statistic cross a seam together, they travel as the producer's typed carrier,
  not as positional arguments.
- Violation pattern: a reduce/fit/serialize signature taking several
  interchangeable dense tensors positionally; a transposed call site is silent
  numerical corruption, not an error.
- Evidence required: enumerate seams whose signatures take two or more
  interchangeable tensors or scalars.
- Principled fix: carrier in, carrier out — the carrier is constructed at one
  producer site and consumed by field name everywhere else.
- Verification: a transposed hand-off is unrepresentable at the call site.

## Hard-No Implementation Shapes

### H1. No hacks or type-dispatch probes

- Rule: stable typed inputs do not need `hasattr`, `getattr`, `isinstance`
  dispatch, inline imports, regex completeness claims, broad swallowing
  catches, or canonicalization layers.
- Violation pattern: making code "robust" by probing for shapes no real
  producer emits, or by hiding dependency/type problems.
- Evidence required: producer enumeration and framework contract read.
- Principled fix: enforce the typed boundary once or let an already-loud
  failure speak.
- Verification: no probe remains unless it guards a real external boundary.

### H2. Checks must be non-vacuous

- Rule: a check earns its line only by converting a reachable silent failure,
  hang, or corrupting path into a loud failure, or by improving diagnosis of a
  plausible boundary failure.
- Violation pattern: duplicate guards for impossible inputs, loud-to-loud
  restyling, stacked redundant checks, or checks for contract-excluded states.
- Evidence required: enumerate actual producers and the natural failure mode.
- Principled fix: delete vacuous checks; document excluded contracts; keep one
  loud boundary gate per real axis.
- Verification: every remaining check names the silent or corrupting failure it
  prevents.

### H3. Complexity threshold triggers refactor

- Rule: lifecycle, orchestration, and hot-path functions must be refactored
  before adding another branch once nesting, repeated collaborator checks, or
  mixed validation/mutation crosses the protocol threshold.
- Violation pattern: adding one more guard to an already mode-heavy function.
- Evidence required: branch and responsibility count in the touched function.
- Principled fix: introduce a plan object, enum state, typed snapshot,
  coordinator, collector, context manager, or boundary adapter only when it
  concentrates real complexity.
- Verification: the refactor deletes or centralizes complexity rather than
  spreading it.

## Distributed Runtime And Scale

### D1. Reduce sufficient statistics, fit everywhere

- Rule: distributed fitting reduces sufficient statistics and runs the same
  deterministic fit on every rank. Fitted-parameter broadcast is not the common
  path.
- Violation pattern: rank 0 computes ability, item parameters, residual state,
  or fitted gates and broadcasts them to peers.
- Evidence required: trace the distributed update timeline, including empty
  contribution ranks.
- Principled fix: dense integer/float-moment carriers, all-reduced in catalog
  order, followed by deterministic per-rank fitting.
- Verification: two ranks with disjoint item subsets fit bit-identically.

### D2. Collectives are runtime-gated and shape-identical

- Rule: every rank that enters a collective executes the same collectives in
  the same order with identical dtype and trailing shape. Entry is gated only
  on runtime distributed state or a prior rank-consistent decision.
- Violation pattern: collectives behind rank-local data, user flags, local
  candidate counts, or local error paths.
- Evidence required: cadence/gating map for every collective and model forward
  that can trigger sharded-parameter collectives.
- Principled fix: convert local facts to rank-consistent decisions before the
  collective; pad to identical shapes where needed.
- Verification: multi-rank lockstep tests cover empty/local-mismatch cases.

### D3. Distributed concerns live at the distributed surface

- Rule: raw rank queries and collectives belong in the runtime/coordinator
  surface, not scattered through training logic.
- Violation pattern: training, mechanism, diagnostics, or replay code directly
  using distributed primitives.
- Evidence required: grep touched modules for rank/world/collective calls.
- Principled fix: route through the sole distributed surface or coordinator.
- Verification: framework-free core imports without distributed initialization.

### D4. Scale compatibility is a property, not a claim

- Rule: IRT state is O(num_items), replicated, and decoupled from model
  sharding. Model-scale support requires explicit verification; compatibility
  is not proof.
- Violation pattern: IRT code assumes unsharded model parameters, gathers full
  policy state, stores replay by rows instead of tokens, or depends on model
  device by peeking at policy parameters.
- Evidence required: memory-order estimate and model-sharding boundary trace.
- Principled fix: keep IRT data small, CPU/token-budgeted where appropriate,
  and leave model sharding to the training stack.
- Verification: no IRT hot path gathers or iterates over policy parameters.

## Dtype, Numerics, And Hot Path

### N1. Explicit dtype islands

- Rule: policy runtime dtype does not determine IRT math correctness. Cast at
  the policy-to-IRT boundary; do small-denominator math in fp64 where required.
- Violation pattern: alpha, variance blends, Laplace, delta, log-ratio, or
  count arithmetic running in ambient bf16/fp32 by accident.
- Evidence required: dtype trace from framework tensors through every
  arithmetic kernel.
- Principled fix: boundary casts plus per-carrier dtype contracts.
- Verification: bf16 inputs trip boundary checks or are converted before
  sensitive arithmetic.

### N2. Counts remain exact

- Rule: integer sufficient statistics and token/row counts must remain exact
  wherever exactness matters.
- Violation pattern: carrying counts in a dtype with a silent precision ceiling,
  reducing means instead of sums/counts, or pre-averaging across ranks.
- Evidence required: dtype and magnitude bound for every reduced count.
- Principled fix: integer carriers for dense stats; fp64 scalar union vectors
  only when one collective must carry counts and scalar sums together.
- Verification: mutation tests exceed the old precision boundary or compare
  against integer reference results.

### N3. Hot path stays free of diagnostics

- Rule: generation/optimization hot paths avoid host syncs, diagnostic
  collectives, full-bank diagnostic passes, and avoidable allocations.
- Violation pattern: per-generation `.item()`, p99/percentile gathers, bank-wide
  diagnostic predictions, or logging reductions.
- Evidence required: trace hot-path calls and classify each sync/collective as
  load-bearing or diagnostic.
- Principled fix: move diagnostics to log/refit cadence and read already
  reduced persisted carriers.
- Verification: hot-path test or review shows only load-bearing collectives.

## Persistence And Resume

### P1. Checkpoint state is explicit and complete

- Rule: checkpoint schemas have a single version and persist every named field,
  including explicit nulls.
- Violation pattern: optional fields omitted when inactive, loader `.get()`
  defaults, inferring feature state from missing keys or counts.
- Evidence required: compare runtime state fields to serialized schema fields.
- Principled fix: schema snapshots with required keys and explicit nulls.
- Verification: missing key, wrong null, and version mismatch fail before any
  mutation.

### P2. Save/load is atomic at the artifact-set level

- Rule: the policy checkpoint, IRT state, replay shards, sampler state, RNG, and
  manifest form a verified pair/set, not independent files.
- Violation pattern: file-atomic saves without directory atomicity, policy-only
  or IRT-only resume, retention deleting one half of a pair.
- Evidence required: crash interleaving walk for save, manifest write, pointer
  update, and pruning.
- Principled fix: write a temp directory, verify completeness, atomically
  publish, and prune only complete pairs.
- Verification: simulated crash points always resume from the prior complete
  pair or the newly complete pair.

### P3. Validate before mutating

- Rule: load decodes and validates schema, catalog identity, world size,
  config compatibility, stack versions, and referenced policy completeness
  before changing runtime state.
- Violation pattern: partial restore before validation or online world-size
  re-keying during load.
- Evidence required: load-order trace.
- Principled fix: pure decode to snapshots, validate all, then construct or
  swap runtime objects.
- Verification: failure cases leave existing runtime state untouched.

## Config, Naming, And Comments

### C1. Public names state responsibility

- Rule: public config, docs, and metric names describe what the control does.
  Paper-number labels belong in equation-locked kernels/tests or source
  citations, not as the public API when a functional name is clearer.
- Violation pattern: public fields named for mechanism numbering instead of
  baseline, discrimination weighting, curriculum, replay, skill targeting, or
  diagnostics.
- Evidence required: enumerate public names and classify whether each is a
  responsibility name or equation-local name.
- Principled fix: rename the public surface and migrate all references in the
  same pass. Do not keep aliases.
- Verification: grep for old public names and read surrounding text for stale
  sentences.

### C2. Config stays small and coherent

- Rule: config is a flat, typed research surface with explicit settled phase
  flags, one knob per effect, no migration cruft, and no field that can take
  only one value.
- Violation pattern: flag soup, duplicate activation truth, dead guards,
  retired-key rejection, knobs that gate multiple mechanisms, or hidden
  coupling across fields.
- Evidence required: enumerate fields, defaults, and cross-field constraints.
- Principled fix: keep settled phase flags, give forms responsibility names,
  validate contradictory combinations at the config boundary, and express
  experiment ladders as presets.
- Verification: default config passes; silent-defeat configs fail loudly.

### C3. Comments are durable contracts

- Rule: comments explain the invariant, paper equation, or boundary a reader
  needs. They do not record review history, catalogue labels, dates, or
  temporary process.
- Violation pattern: comments like "fixed by review", catalogue IDs in
  skeletons, stale implementation line numbers, or comments that overclaim
  without stating the invariant.
- Evidence required: read comments in touched blocks, not only grep tokens.
- Principled fix: rewrite as context-free invariant text or delete.
- Verification: a reader without the discussion can understand why the line
  exists.

### C4. Citations name their target document

- Rule: every section/equation citation resolves to exactly one document under a
  stated convention. When two authorities share a numbering scheme (the paper's
  §N and the design spec's §N), bare references are reserved for one of them and
  every reference to the other is qualified (paper §N / DESIGN §N).
- Violation pattern: a docstring citing "§4" where the paper's §4 and the
  design's §4 both exist and mean different things; a document stating a
  reference convention its own text violates.
- Evidence required: enumerate every §/Eq token in the touched artifacts and
  resolve each against the stated convention.
- Principled fix: state the convention once in the owning document; qualify
  every cross-document reference; where a self-contained docstring needs the
  content, restate the invariant rather than leaning on the citation.
- Verification: a grep for bare references returns only in-convention targets.

## Extensibility

### X1. Extensibility is tiered and verified

- Rule: every "designed for" claim is assigned a tier: clean, seam-assisted, or
  wall, with the required work named.
- Violation pattern: claiming a future paper idea is supported because a hook
  exists, or selecting an unimplemented source without an owner for its state.
- Evidence required: identify the current seam and the missing state/work.
- Principled fix: classify the idea honestly and either build the owner or mark
  the idea unavailable until the owner exists.
- Verification: extension claims in design/spec/test docs share the same tier
  and work statement.

### X2. No single-adapter seams

- Rule: do not introduce portability or plugin abstractions for one backend or
  one implementation.
- Violation pattern: abstract adapters, registries, or protocol objects whose
  only concrete user is the current implementation.
- Evidence required: enumerate concrete implementations.
- Principled fix: keep concrete helpers until a second real adapter exists.
- Verification: deleting the proposed abstraction would not make callers
  reimplement real complexity; if so, do not add it.

## External Library Grounding

### L1. Verify library claims against source

- Rule: any claim about TRL, Transformers, Accelerate, PyTorch, datasets, or
  vLLM behavior is grounded in source or official docs for the pinned stack.
- Violation pattern: relying on remembered behavior, stale docs, or old claims
  about extension surfaces, output keys, save order, sampler behavior, or loss
  normalization.
- Evidence required: source read with version/tag and relevant behavior.
- Principled fix: encode behavior in adapter contracts and signature/behavior
  tests; pin the full stack.
- Verification: a version bump fails tests before runtime.

### L2. Do not shadow-copy framework internals

- Rule: the adapter may write supported data-contract keys but should not
  reimplement framework loss logic.
- Violation pattern: overriding loss to duplicate normalizer branches, copying
  private internals, or reaching around framework-owned lifecycle.
- Evidence required: trace framework-owned computation and adapter-owned
  boundary.
- Principled fix: leave inner optimizer logic to the framework and adjust the
  batch contract it consumes.
- Verification: private overrides stay minimal and pinned by tests.

## Testing And Verification

### T1. Tests are mutation-named

- Rule: every regression or parity test names the concrete mutation that would
  make it fail.
- Violation pattern: tests that only prove a helper exists, golden fixtures
  captured after the change, or vague coverage claims.
- Evidence required: for each test, state the mutation and the expected failure.
- Principled fix: deterministic fault injection at the exact contract line.
- Verification: the test fails under the named mutation.

### T2. Gate coverage follows the blast radius

- Rule: verification uses the narrowest reliable checks first, then expands to
  the relevant gates: equation kernels, DDP identity, checkpoint round-trip,
  row/replay integrity, library signature, dtype boundary, verifier,
  integration simulation, reporting-only diagnostics, and scientific validity.
- Violation pattern: running only lint after changing distributed, checkpoint,
  or numerical semantics; or treating helper presence as behavior verification.
- Evidence required: map each touched rule to a gate.
- Principled fix: run or specify the gate that observes the behavior.
- Verification: skipped gates are named with reason.

### T3. Hooks are not optional

- Rule: configured hooks and relevant verification gates must run; do not skip,
  disable, or route around them.
- Violation pattern: reporting work complete while hooks are skipped or
  failing, or weakening tests to pass.
- Evidence required: command output or explicit reason the hook is unavailable.
- Principled fix: fix forward. If the same gate fails repeatedly, stop and
  re-evaluate the design rather than patching around it.
- Verification: hook/test status is reported honestly.

### T4. Effect analysis is mandatory

- Rule: behavioral claims require boundary arithmetic, type/state lattice
  enumeration, temporal/lifecycle walk, cadence/gating map, and framework
  precedent where a mature framework already solves the shape.
- Violation pattern: accepting a label like "failure-path-only collective",
  "global count", "single owner", or "safe save boundary" without walking the
  happy path and edge cases.
- Evidence required: actual constants, input kinds, entry points, cadence
  sites, and source precedent.
- Principled fix: adjust the design to the traced effect, not the prose label.
- Verification: the report states the trace and the edge case that would break
  it.

### T5. Net-deletion and accretion accounting

- Rule: every integration round states what it deleted or simplified. All-add
  diffs are justified or reduced.
- Violation pattern: one plausible guard, predicate, field, metric, or seam
  added per finding until the design becomes defensive clutter.
- Evidence required: additions, deletions, and concepts merged or removed.
- Principled fix: prefer deletion, upstream invariant, typed object, or single
  writer over downstream checks.
- Verification: the change would be shipped by a senior engineer starting from
  scratch.

## Anti-Pattern Regression Classes

Use this section as a regression search list. For every touched artifact, ask
whether the change could reintroduce any class below.

- Architecture and ownership: stateful mechanisms, diffuse ownership, temporal
  cached state, private reach-through, shallow abstractions.
- Distributed and scale: rank-0 fitted broadcasts, rank-local collective gates,
  hot-path diagnostics, model-sharding assumptions.
- State and persistence: presence inference, non-atomic checkpoint units,
  weak resume validation.
- Contracts and correctness: hidden row identity, silent inert/wrong modes,
  duplicated invariants, ambient dtype correctness, magic thresholds.
- Fidelity and scope: paper drift, not-in-paper accretion, config explosion,
  broad framework coupling.
- Scientific validity and numerics: held-out leakage, MCQ guessing-floor
  mismatch, calibration self-bootstrapping, bad parametrization, overdispersion
  invisibility, noisy/negative discrimination, Fisher degeneracy, divisor
  conflation, calibration convergence and lineage gaps.
- Replay and off-policy bias: support units confused, stale logprovenance,
  replay data feeding fresh evidence, bias hidden rather than diagnosed.
- Observability: soft rollbacks or unavailable diagnostics treated as success;
  unavailable and unknown conflated.

## Process And Audit Discipline

### R1. No claim without evidence

- Rule: every factual assertion in a plan, comment, review, or final report is
  backed by performed evidence of the correct type.
- Violation pattern: "probably", "should", "only", "never", or "all" without
  a read, enumeration, derivation, or source citation.
- Principled fix: collect the evidence or weaken/remove the claim.
- Verification: the report names what was read or derived.

### R2. Full-scope propagation

- Rule: a change reopens obligations of all dependent concepts. Propagation is
  a reading pass, not just a token grep.
- Violation pattern: renaming one public field while comments, tests, docs, or
  sibling modules keep the old concept.
- Principled fix: cross-delta grep to locate candidates, then read surrounding
  text to adjudicate meaning.
- Verification: old vocabulary remains only where it is intentionally
  equation-local or source-citation-local.

### R3. Per-change audit is mandatory

For each edit, write three distinct checks:

1. Coding-protocol conformance: list the protocol rows plausibly touched and
   pass/fail each with evidence.
2. Anti-pattern regression: list catalogue/lessons classes plausibly touched
   and pass/fail each with evidence.
3. First-principles soundness: state why the fix removes the root cause rather
   than masking the symptom.

Any failure must be fixed and re-audited before proceeding.

### R4. Final audit closes the loop

A pass is not complete until the final audit explicitly verifies:

- No coding-protocol violations remain in the scoped artifacts.
- No old anti-pattern or sub-optimal pattern has been reintroduced.
- No in-scope paper idea, design decision, runtime constraint, persistence
  requirement, or test gate is missing or incompletely designed.
- External-library claims have been checked against the pinned sources.
- Hooks and relevant verification gates have run or are honestly reported as
  not run with reason.

## General Rule Template

Use this template for new rules or findings so the matrix remains durable:

```text
Rule:
Violation pattern:
Evidence required:
Principled fix:
Verification:
Touched authority:
```

If a future review finds a failure class this matrix does not name, add the
generalized rule in this format in the same pass that fixes the finding.
