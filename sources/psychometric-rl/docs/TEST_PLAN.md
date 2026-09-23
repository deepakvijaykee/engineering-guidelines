# Verification guide

This document owns engineering verification guidance, evidence admissibility,
and the confirmatory research-admission boundary.
It does not define expected mathematics or algorithms:
[`MONOGRAPH.md`](MONOGRAPH.md) is their sole authority. It does not select
runtime facts or commands: caller inputs and execution evidence establish what
ran. [`DESIGN.md`](DESIGN.md) owns stable implementation and state boundaries.

A check states the question that evidence should answer. It does not prescribe a
second implementation of the system under test or prohibit unrelated
implementation while the answer is unknown.

Evidence quality and review depth are separate. Weak evidence cannot support a
strong claim merely because the change received deep review.

## Evidence admissibility

For a repair, scientific claim, or high-risk state transition, admissible
evidence records:

- for a repair, the frozen pre-change production-path failure; for a new
  scientific or high-risk boundary, a greenfield independent oracle once a real
  caller exists;
- an oracle independent of the implementation under test;
- the unchanged post-change command and its complete result;
- a realistic named wrong implementation or bypass that the evidence rejects;
  and
- collected scenarios, failures, skips, deselections, and unavailable evidence
  rungs.

For a focused lower-risk utility, an independent expected input/output case and
the complete actual result may be sufficient. Add stronger falsification when
the utility becomes evidence for a stronger claim.

A producer cannot accept its own artifact. A project validator checking only
project-produced output, a command that never discriminated the defect, a setup
or collection failure, or a required scenario converted to skip, `xfail`,
fallback, warning, or deselection is not acceptance evidence.

When a live boundary, dependency, or required environment cannot execute, report
that evidence as `NOT RUN`. A cheaper or simulated rung cannot support a claim
that requires a higher rung. The limitation applies to that claim, not to
unrelated implementation.

A claim intended to be portable, reproducible, or published is admitted only
after its unchanged command is rerun from an identified clean source snapshot in
a fresh environment reconstructed from the dependency resolution recorded for
that run. Every executable command input must belong to that snapshot or be an
immutably identified external artifact. Ignored or untracked working-tree code,
tests, fixtures, outputs, local caches, and ambient packages may guide local
development, but cannot admit that stronger claim. Recording and reconstructing
what actually resolved does not pin future source declarations or caller inputs.
Without this rerun, report the evidence as local-only.

## Using the guide

Apply a section when the current caller exercises its subject or when a claim
depends on it. A deferred mechanism has no production surface merely to satisfy
a future section. A check may be refined when installed-source inspection or
execution reveals the real boundary, provided the revision records the
observation and remains faithful to the owning scientific or design contract.
This is discovery, not evasion.

An unmet, failed, or unrun engineering check limits only the behavior or claim
it measures. It does not impose a repository-wide stop, a serial milestone
order, or an observation-only phase. Actual subject dependencies still apply:
for example, replay cannot execute before replay state exists, and a distributed
claim needs distributed evidence.

The historical label [Gate 8](#gate-8-evaluation-and-paper-protocol) names the
confirmatory research-admission boundary, not an engineering process gate. Its
pre-registration and the
[`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol)
contract are frozen for confirmatory use.

## Guideline 1: observe the base-optimiser path and validate the catalogue

Observe the selected unmodified base-optimiser entry point and installed source
before changing the framework boundary. Read-only probes are useful for learning
what the framework actually owns. If some behavior cannot yet be observed,
report the corresponding base-optimiser parity, publication, or checkpoint-load
claim as `NOT RUN`; this does not prohibit a separately owned data-preparation
utility or other unrelated work.

To claim base-optimiser-path parity and checkpoint consumption, exercise the
unmodified entry point through generation, exact verification, framework reward
plumbing, base-optimiser advantage construction, one optimizer transition,
framework save, and framework load in a new process by the named checkpoint
consumer.

Evidence for that path claim records observed rather than inferred behavior:

- base-optimiser batch fields, row transformations and ordering;
- masks, response denominator, and log-probability provenance;
- base-optimiser clocks and optimizer/scheduler mutation;
- failure propagation, retries, model passes, and wall time; and
- decoded framework checkpoint inventory and the state presented to the named
  new-process consumer.

Separately, the catalogue and verifier checks apply to the data path consumed by
the current caller:

- catalogue ingress, not the verifier, admits source rows and complete structured
  gold;
- source-content lineage and ordering derive from consumed content, not input
  position; that narrower join key does not establish the scientific item
  identity, whose prompt context, environment, and verifier version are owned by
  [`MONOGRAPH.md` §2.1](MONOGRAPH.md#21-items-verifiers-and-the-bank);
- the verifier consumes the admitted whole gold; a framework wrapper around that
  complete value does not authorize extracting a gold substring from free text
  or a worked solution;
- verifier argument order, parsing, timeout, and exception semantics match the
  selected installed source;
- an unparseable or incorrect completion receives reward zero; and
- project code does not silently replace the framework scorer's failure semantics.
  If the selected framework scorer maps a timeout or dependency exception to its
  configured score, that result is retained and any event the scorer exposes is
  included in the run's available failure accounting. An unobservable
  distinction limits the corresponding accounting claim; it does not by itself
  earn a wrapper or separate runtime outcome.

Semantic admission evidence uses complete, unmodified records selected and
labelled from the real producer and semantic consumer before exposure to the
target implementation or its tests. Fabricated or shortened records may isolate
mechanical behavior, but they cannot validate or admit the semantic population
or replace a decisive source case. A producer field is evidence only for the
meaning its owner defines; an undocumented validity or status label cannot admit
or reject a project population merely because its name sounds applicable.

Catalogue validation over the full selected population is required only before
a research claim uses that population. Deterministic fixtures can falsify the
contract but cannot admit the population.

Named wrong implementations include gold substring extraction, swapped verifier
arguments, a project wrapper that changes framework timeout or exception scoring,
hidden row retry, prompt truncation that changes admission, using a
source-content key as full scientific item identity, and executable architecture
introduced as “documentation” or “scaffolding” before it has a current caller.

## Guideline 2: validate the base-optimiser incumbent

Every arm independently reconstructs the same admitted boundary zero before
consuming response evidence. Equality covers every base-optimiser component and
random-state assignment that the launch protocol declares common; independently
assigned response-generation streams are verified by identity rather than
expected to emit equal samples. Boundary zero is not inferred from a model file
or project artifact, and future sample equality across arms or process lifetimes
is not part of it.

### Preparation boundary

Preparation adds only what the base-optimiser incumbent demonstrably requires
and what its current caller consumes. While inactive, it must reproduce the
validated base-optimiser trajectory exactly — realized batches, advantages and
loss, gradient, optimizer and scheduler state, and decoded framework checkpoint
state. While active, it executes one base-optimiser transition with stable group
identity and publishes no project completion artifact and no scientific state.

No project code that publishes or persists scientific state may be
reachable from the preparation caller while the preparation path is being
validated. Later publication or checkpoint-consumer behavior must not be
reachable from the preparation caller. After publication and loading are added,
rerunning the preparation path must still establish that separation. An
unresolved parity difference or reachable later behavior leaves the
corresponding parity claim unsupported. What form that behavior takes is not
predicted here; reachability from the observed caller is what is checked.

### Publication and checkpoint-consumer boundary

Publication and loading are added when their framework boundary and current
caller are understood, in whatever form execution shows is actually required.
The base-optimiser incumbent must then:

- retain the unmodified base-optimiser learning owners defined by DESIGN;
- reproduce the validated base-optimiser trajectory from the same boundary zero;
- publish only the observed complete framework state required by the named
  consumer;
- load that state in a new process without project-held live training state;
- present the same named saved state to that consumer without mutating the
  published checkpoint; and
- interpret stochastic consumer outputs under their declared response law,
  never as a required bitwise continuation of an earlier process.

Later adapter seams rerun an inactive-path parity trajectory against this
incumbent. Equality is behavioral and state-based; serialization-byte equality
alone is not a learning-path oracle.

Named wrong implementations include a learned preparation phase, hidden
burn-in, partial or positive “boundary-zero checkpoint,” project success
inferred from a clock, state required by the current consumer omitted from the
checkpoint, a load that mutates its source artifact, a hidden training resume,
and publication or loading behavior reachable during preparation.

## Guideline 3: instrument and one-step-ahead prediction

Pure calibration, measurement, and prediction kernels must match
[`MONOGRAPH.md` §§4.1--4.7](MONOGRAPH.md#41-each-prompt-is-a-curve) using
independent high-precision numerical or enumeration oracles. The monograph owns
the scientific restrictions, priors, and identification. A current executing
caller records and justifies any numerical realization and tolerance before
using it to evaluate results; this document supplies no default.

Useful checks include:

- the selected calibration objective and derivatives against an independent
  higher-precision computation over the frozen panel and observation design;
- recovery of planted item and panel-state maps under the monograph's
  identification constraints;
- transactional, stateless fitting from an immutable input snapshot to a
  candidate or explicit failure;
- candidate admission against convergence, identification, diagnostic,
  coverage, model-family, and catalogue contracts before any consumer can load
  it;
- recovery of planted shared and item-specific trajectories inside the
  validated numerical envelope;
- one-step-ahead prediction: a row cannot influence the prediction used for
  itself;
- the monograph's separation between target/proposal correction and the
  conditional response-model update;
- the selected persistent comparator and predictive compression against
  independent full-law oracles; and
- separation of one-step-ahead prediction from checkpoint measurement, held-out
  validation, linking, probes, audit, and evaluation.

Changing actor exposure may change the operational state but cannot change a
fixed evaluation record whose evidence is held constant. Feeding evaluation
evidence into an actor update, operational state, or undeclared training
decision, or using actor-selected evidence to admit the instrument, must fail.

Named wrong implementations include self-inclusion, proposal-weighted response
fitting, reversed response coding, an omitted identification constraint, a
stateful fitter, a project-created instrument accepting itself, and
evaluation-to-actor-state feedback.

## Guideline 4: fresh target-draw transition

Independent pure-kernel tests bind the monograph's
[the estimating equation](MONOGRAPH.md#32-the-four-facts-a-sample-carries),
[control variate](MONOGRAPH.md#52-the-baseline),
[complete fresh coefficient](MONOGRAPH.md#52-the-baseline),
and [composition with policy learning](MONOGRAPH.md#6-composition-with-the-base-optimiser).
They must cover the complete validated input envelope and cast before
precision-sensitive arithmetic.

The real caller then proves:

- stable item, group, row, proposal, behaviour-policy, current-policy, and
  snapshot identity survive collection, ordering, packing, and framework
  sharding;
- every row uses only its immutable pre-transition scientific snapshot;
- response-distribution correction is applied exactly once;
- the target-draw proposal equals the target by construction, so this path
  proves only the identity proposal factor and claims no nontrivial
  proposal-correction integration evidence;
- the project supplies the complete detached scientific value without
  project-owned current-batch normalization or base-optimiser-loss rescaling;
- the selected base-optimiser response denominator and aggregation remain
  unchanged;
- the realized gradient and optimizer transition match an independent oracle;
  and
- scientific candidate state publishes only after observed framework success.

Row-dependent scientific values cross one explicit admitted boundary; framework
dictionaries and singleton caches are not scientific sources. Project-invalid
coefficients or candidate state prevent the framework call. A framework failure
after possible mutation terminates the seed–arm attempt without scientific or
completion publication. Any retry has a new identity and independently
reconstructs boundary zero.

Named wrong implementations include self-including or group-centered baselines,
duplicate response transport, position-based joins, the wrong response
denominator, early scientific commit, and a project-shadowed base-optimiser loss.

## Guideline 5: distributed execution and publication

Apply this section to any path that claims a distributed topology.

The evidence ladder is cumulative:

1. deterministic CPU kernels and contracts;
2. focused local single-GPU integration;
3. real multiprocess control and publication;
4. real multi-GPU training and checkpoint consumption; and
5. any larger topology actually claimed by a research run.

Useful checks include:

- the realized global scientific membership and any framework sharding preserve
  stable identity and the declared population;
- every project-owned global statistic or membership rule is exercised with
  unequal, disjoint rank-local inputs and compared with an independent
  single-process calculation over their union; rank agreement or identical
  rank-local inputs alone do not establish global semantics;
- rank-compatible framework collective order, gates, shapes, and dtypes;
- framework ownership of policy layout, gradients, and framework checkpoint
  state;
- the active scientific state uses its one declared consistency, writer, and
  publication model, and any project collective has an observed statistical
  unit and publication boundary;
- explicit device and dtype crossings only at adapter boundaries;
- symmetric failure without hang or scientific publication; and
- new-process checkpoint loading at every topology claimed by its current
  consumer.

The complete published unit is derived from the observed framework artifact and
the values required by its named consumer. The consumer decodes the complete
unit before use, and a partial candidate cannot be admitted as a completed
checkpoint. The actual writer and readers determine how publication completion
is represented.

A one-GPU result cannot accept a multi-GPU claim. Named wrong implementations
include rank-local transition gates, padded or dropped scientific rows, a local
value treated as globally authoritative without its declared consistency and
publication boundary, a consumer-required component omitted from a checkpoint,
and a same-attempt continuation inferred from load success.

## Guideline 6: cost-constrained allocation

Construction of a cost-enabled run is conditioned on an independently admitted
validation record. Work that establishes the validation path may
precede that admission; an executing cost-enabled research arm may not.

Independent enumeration or numerical oracles bind the
[cost-constrained design](MONOGRAPH.md#53-where-to-generate)
and [unbiased correction](MONOGRAPH.md#3-the-estimating-equation).
The executing validation records the caller inputs required by those linked
contracts before observing outcomes. This guide supplies no operational defaults
or expected input identities.

Useful checks include:

- proposal normalization, target support, stable draw identity, and exact
  recorded proposal probability;
- recovery of the fixed-target expectation under adaptive draws;
- an end-to-end draw and training transition with a non-identity proposal that
  rejects omitted, duplicated, or inverted target/proposal correction;
- agreement of the selected approximation with its independent validation oracle
  throughout the admitted envelope;
- passive regret and cost diagnostics that cannot alter later draws;
- candidate observation and independent admission before current run
  construction; and
- independent continued availability of the target-draw run
  after a rejected cost candidate.

Named wrong implementations include the superseded acquisition rule, missing
proposal correction, silent target renormalization, a proposal producer
admitting its own result, adaptive use of post-response cost, and a fallback
allocator after rejection.

## Guideline 7: uniform success replay

Independent finite-cohort enumeration binds the replay estimator,
behaviour-policy transport, and fixed-capacity mixture defined by
[`MONOGRAPH.md` §5](MONOGRAPH.md#54-replaying-a-stored-success).
The executing validation records the caller inputs required by the linked
contract before observing outcomes. This guide supplies no operational defaults
or expected input identities.

Before any replay runtime or state exists in any form, the validation caller
must independently measure the selected transport, dependence and bias, age,
diversity, breadth, and total-compute envelope. A separate admission owner
publishes an adopted or rejected decision from those observations and the
prespecified validation contract. Only an adopted decision, together with every
prerequisite required by current construction, may construct replay. Rejection
leaves the cost-allocation run available and leaves replay runtime and state
absent.

Useful checks include:

- exact whole-block admission and eviction, cohort counts, source identity, and
  source-policy provenance;
- publication of a source block only after the base-optimiser and scientific
  transition that produced it commits;
- distinct replay-selection, collection-proposal, source-behavior, snapshot, and
  current-policy probabilities;
- exact selected-row correction and response transport applied once at their
  owned boundaries;
- success-replay samples do not acquire a fresh baseline, update the
  one-step-ahead predictive law, or re-enter the store;
- replay readiness and mixture decisions use only the immutable pre-response
  cohort;
- selected rows are not dropped or reweighted by realized length;
- the fixed-capacity mixture displaces the planned fresh rows without a
  replay-only policy pass;
- replay state realizes its declared consistency and publication model while
  preserving the exact global draw law;
- separate reporting of saved generation and total replay compute.

When replay is not ready, the active run's declared fresh transition remains
valid; this is an explicit state transition, not a fallback estimator.
Diagnostics are passive and cannot filter or adapt a draw.

Named wrong implementations include a replay baseline, current instead of
source proposal provenance, omitted replay-selection correction, clipped or
token-normalized response transport, double current-policy correction,
length-dependent packing, local replay state used outside its declared
consistency model, hidden replay-only model passes, a validation producer
admitting replay construction, and replay construction after rejection.

## Gate 8: evaluation and paper protocol

**Activation:** the confirmatory-evaluation milestone and every
evidence-producing confirmatory run.

### Pre-run validation and admission

Before closed-loop confirmatory construction, the frozen-policy gradient study
uses shared immutable target-draw response batches for the comparators selected
by the confirmatory plan and a larger independent target-draw reference. An
independent oracle verifies the full named-parameter gradient ordering and
prespecified geometry across the validated group designs. Comparator evidence
cannot enter the reference gradient.

The study takes no optimizer or scheduler transition and leaves decoded model
and base-optimiser state unchanged. Its record accounts for every generation,
verification, forward, backward, transfer, stored byte, and wall-time unit as
validation cost. A separate admission decision consumes that record;
rejection, incomplete accounting, or state mutation blocks confirmatory plan
construction.

### Evaluation and publication admission

Evaluation is an idempotent consumer of a complete published checkpoint. It
cannot mutate the training checkpoint, one-step-ahead predictive law, proposal,
replay, or stopping rule. Invoking the launch-frozen training-health stop is not
rule mutation, but its measurement--actor divergence input is eligible only
after the corresponding analysis is frozen.

The evaluation and publication admission verifies:

- the selected catalogue, target, verifier, model, tokenizer, instrument, and
  partition identities match training;
- actor, measurement, held-out, audit, and untouched evaluation partitions
  satisfy the prespecified lineage and leakage exclusions;
- evaluation ordinals, budgets, seeds, safety rules, outcomes, and analysis were
  frozen before result inspection;
- every supported arm starts from the required common boundary and differs only
  on its declared axis;
- evaluation evidence enters no actor update or undeclared training decision;
  only the prespecified post-analysis-freeze measurement--actor divergence may
  invoke the already-frozen training-health stop, without changing its rule or
  any training state;
- failed, rejected, excluded, restarted, and insufficient-evidence seeds remain
  visible;
- generation, verification, training, evaluation, storage, communication,
  model-pass, wall-time, and total-compute accounting are complete; and
- the immutable seed-level records satisfy
  [`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol).

The full catalogue validation and admission, checkpoint-publication and
evaluation-load evidence, failure and retry handling, real hardware evidence
required by the run, and independent review must pass before confirmatory
publication.

Named wrong implementations include a post-result exclusion, hidden retry,
replacement seed artifact, changed stopping rule, training/evaluation leakage,
unmatched budget, unrecorded validation or run compute, comparator evidence
inside the reference gradient, an optimizer-mutating or self-admitted gradient
study, an undeclared arm, a divergence stop before analysis freeze, and any
other evaluation stream or mutable rule controlling stopping.

## Cross-cutting implementation guidelines

For the current executing surface:

- the claim's complete active executable system has the causal scope owned by
  [`DESIGN.md` §1](DESIGN.md#1-boundary-and-dependency-direction), is derived
  from a repository-wide search rather than accepted from the author's
  allowlist, and every construct belongs to a named current run form or to
  evidence required by the current claim;
- only the named current run forms construct; unsupported or inert combinations
  fail before model or distributed initialization;
- a deferred surface has no flag, branch, state, fixture, collected test,
  placeholder, or public export;
- every mutable field and clock has one writer and one publication owner; a
  continuation owner exists only when a current caller claims continuation;
- each active external representation is converted once at its owning ingress,
  which admits only properties observable there and required by the next current
  consumer;
- every supported failure produces its declared durable outcome without stale
  success-shaped data;
- observability reads committed state and adds no hidden synchronization or
  behavior change; and
- any inactive framework seam preserves the validated base-optimiser trajectory.

Failure injection occurs at the exact protected boundary and proves the
relevant mutation or side effect occurred before the failure when rollback or
publication behavior is under test. The implementation cannot accept itself by
emitting the expected status.

## Test organization and reports

Tests are independently runnable by contract: pure kernels, state transitions,
framework boundary, persistence, distributed execution, and scientific
protocol. Experiment and analysis scripts call the same tested library logic;
they are not alternate implementations or monolithic acceptance tests.

Commands and test modules are added only by the increment that gives them a
current caller. The bounded working record preserves the command; a future
increment creates no empty test module or skipped placeholder.

Every verification report records, where applicable:

- code, dependency, caller-input, data, model, tokenizer, verifier, and hardware
  identity applicable to the claim;
- the exact commands and complete outcomes;
- collected tests, failures, skips, deselections, and scenarios;
- the installed-source `path:line` and probe output establishing every external
  behavior the claim relies on;
- the independent oracle and rejected named wrong implementation; and
- the highest evidence rung actually executed.

Unexpectedly missing or skipped required coverage leaves the corresponding
claim unsupported. For Gate 8, that means failed admission. For an engineering
check, report the specific limitation and continue only with work that does not
depend on the unsupported claim.
