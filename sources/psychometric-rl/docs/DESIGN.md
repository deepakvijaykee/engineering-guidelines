# Psychometric-RL design

This document owns stable implementation and state-ownership invariants.
[`MONOGRAPH.md`](MONOGRAPH.md) is the sole source of truth for scientific
meaning, mathematics, and algorithms. Concrete implementation prose in the
monograph is explanatory reference, not an additional software contract. It is
revised when execution disproves its premise without moving the scientific
mechanism, formulation, estimand, or information boundary. If this document
would change one of those scientific commitments, stop and reconcile this
document.

[`requirements.txt`](../requirements.txt) owns declared
dependencies.

## 1. Boundary and dependency direction

The stable value flow is:

```text
caller-supplied inputs
    -> entry point
    -> admitted domain values
    -> pure scientific computations
    -> owned scientific state transitions
    -> one concrete framework edge
    -> immutable evidence
```

An executable slice preserves the complete active caller obligation and the
transitive semantics of this path. Each accepted request or correction remains
bound to a current terminal result, a named later slice, an owner collision, or
an explicit supersession; narrowing the current slice cannot erase it. A later
obligation earns no dormant executable surface.

For a claim, the **active executable system** is the complete causal closure of
that frozen obligation: the real entry-to-terminal path; every project producer,
shared executable dependency, state, side effect, publication, and claimed
continuation edge that can affect its result; and the support path executed by
evidence required for the claim. Derive that closure from a repository-wide
search, never from an author's file list. A directory, invocation style, or
“auxiliary” label cannot remove a causal edge. Conversely, an independently
consumed executable path that is neither changed nor claimed and has no
project-owned causal or evidence edge to the obligation neither supports nor
blocks it merely because it is colocated in the repository. Invocability alone
does not make a utility, test, or script progress toward a different terminal
result.

Executable dependencies follow the same owner-to-consumer direction. The
project-owned inter-module graph of the active system is acyclic: when one module
consumes a fact owned by another, the consumer may depend on the owner, but the
owner cannot depend on that consumer. Runtime imports, type-only imports, quoted
or postponed annotations, local or lazy imports, dynamic lookup, registration,
callbacks, and state back-references all remain dependency edges; changing how
an edge is expressed cannot make cyclic ownership acyclic. If two modules require
one another, repair the ownership direction or remove an unearned boundary. A
protocol, base class, registry, or shared-types module is not introduced merely
to make that cycle importable.

In Python, a forward reference or `from __future__ import annotations` is used
only for a type relationship that independently requires deferred evaluation,
not to evade a circular import. Genuine recursive typing contained within one
owner is not an inter-module cycle; use `typing.Self` when it states a
class-return contract directly. When an executing dependency inspects annotations
at runtime, trace and execute that consumer before relying on postponed
annotations, whose runtime representation differs from eagerly evaluated
annotations.

Every transformation conserves the dimensions its owner and current consumer
require: identity and join key; semantic value and units; cardinality, order,
and grouping; failure meaning; ownership and publication; lifetime, clock, and
topology; and resource effects at real collection, device, process, or I/O
boundaries. A dimension is aggregated or discarded only when its owner or
consumer authorizes that loss. An intermediate artifact, field name, observed
shape, test, or implementation plan cannot supply the missing meaning.

The scientific core does not depend on a training framework, distributed
runtime, framework batch dictionary, worker handle, model layout, checkpoint
format, or launcher. Framework representation is translated only at the
concrete edge that currently executes.

This project is not a generic reinforcement-learning platform. It has no backend
registry, compatibility layer, extension bus, or speculative second adapter. A
new edge is earned only by a current second implementation and demonstrated
parity for the scientific, gradient, publication, and continuation behavior that
edge affects or claims.

## 2. Caller inputs and admission

Only values the current entry point actually lets its caller choose are caller
inputs. Examples include data source, configuration, partition, prompt, model,
tokenizer, locations, resources, and numeric settings when the executing path
supports alternatives. A concrete entry point may instead have a named source,
partition, or format as part of its identity. That fixed purpose is not an
experiment default, and it does not earn a configuration field merely to make
the selection look caller-supplied. A choice becomes caller input when a current
caller can meaningfully select another supported value.

The implementation consumes real caller choices as supplied and records the
values actually consumed. It does not provide experiment defaults, compare them
with documentation constants, certify an “official” selection, discover
substitutes, or silently rewrite the request. A scientific requirement to retain
immutable item or run identity does not by itself earn a loader revision
argument, runtime version check, or compatibility branch. Resolved external
versions belong to execution evidence when the active claim requires them.

An explicit starter configuration is itself a caller artifact. Values written
in it are visible caller choices, not hidden code defaults; an entry point that
requires such a configuration does not synthesize replacements when it is
absent. The current serialization format and concrete starter values belong to
the implementation direction, not to this stable design.

Supplying a value does not prove claims about external content. Before external
bytes can execute producer-controlled behavior or construct live project objects
or state, they cross a data-only grammar whose permitted primitive values are
derived from the current writer and reader. Decoding that permits producer-defined
object construction before this boundary is not admission, even if schema or
identity checks follow. A live boundary checks only the property that its next
current consumer requires and that the boundary can observe. Source records,
framework output, and persisted state are admitted at their earliest such
boundary; downstream code relies on the admitted value. Project code preserves
the outcomes and events that the selected framework boundary exposes. A
distinction that boundary does not expose limits the corresponding claim and does
not earn a project observer or translated outcome. Imagined invalid values do not
justify downstream guards, coercions, translated outcomes, or fallbacks.

## 3. Construction and activation

The monograph represents the complete scientific mechanism map, including
validated refinements and their prerequisites. Executable representation is
narrower: only a mechanism consumed by a current caller and supported by its
scientific prerequisites may acquire a runtime choice, schema field, branch,
object, state, fixture, or executable identifier. Describing a later mechanism
does not reserve executable architecture for it.

Behavior-affecting choices are fixed for an executing run before outcome
evidence is observed. When an admitted policy-training path is constructed, the
caller selects exactly one closed run form named by the monograph; its current
confirmatory forms and contrasts are owned by
[`MONOGRAPH.md` §8.3](MONOGRAPH.md#83-six-arms).
The form identifies every scientific behavior-affecting choice that its current
path consumes; it does not supply defaults for the operational caller inputs in
§2. The observed framework entry point determines how the caller supplies that
selection and those inputs. This design does not define configuration merge
semantics or a second source of values.

Runtime configuration does not expose independent mechanism booleans,
free-form partial profiles, user-defined profile merging, or a Cartesian product
of individually valid choices. Consumers do not reinterpret raw inputs or infer
activation from optional objects, field presence, or counts. Unsupported
combinations fail at the first current owner capable of deciding that they are
unsupported. A deferred mechanism is absent from executable representation; it
is not encoded as `false`, `None`, an inactive object, or placeholder state.

Construction creates only the owners and values the admitted form exercises.
The immutable execution record identifies the form, caller inputs, and resolved
behavior that actually ran, but carries no fields for deferred mechanisms.
Diagnostics and suite orchestration consume that record or enumerate admitted
forms; they cannot activate behavior, synthesize combinations, or become a
second construction path.

A paper ablation is a monograph-owned named contrast between admitted run forms,
not an arbitrary toggle combination. Its arms resolve independently from the
same frozen common inputs, and only the contrast's declared scientific axis may
differ. The admissible resolved difference is fixed before comparative outcomes
are observed. An admission check independent of construction compares the
complete resolved behavior of both arms and rejects any other
behavior-affecting difference. An ablation suite may schedule the closed forms
and seeds declared by the protocol, but cannot create another form by overlay or
merge.

A later mechanism becomes executable through its own admitted vertical slice.
That slice adds only the newly consumed choice and the owner, framework-edge
translation, evidence, or result meaning that its current path actually
requires; it does not rewrite unrelated mechanisms or add a generic registry.
If the addition requires reverse dependencies, edits across unrelated owners, or
reinterpretation of an existing run form, stop and reconcile ownership and the
scientific contrast before implementation. This makes extension local and
explicit without installing speculative surface.

## 4. Ownership, identity, and time

Every mutable fact and clock has one owner, one mutation path, and an explicit
publication boundary. Introduce an aggregate state or controller only when the
current path already has coordinated state that requires one. Helpers, adapters,
samplers, loggers, and persistence code cannot keep authoritative shadow copies.

Stable identity and content lineage survive filtering, grouping, sharding,
replay, persistence, restore, evaluation, and analysis. Joins use identity, not
incidental row position. Current boundary values keep distinct:

- target and proposal distributions;
- source behavior and current policies;
- fresh and replay provenance;
- verifier outcome and eligibility;
- one-step-ahead prediction and evaluation measurement;
- scientific and base-optimiser clocks; and
- candidate, committed, rejected, failed, and disabled states when a current
  consumer requires those distinctions.

An identifier claims only the dimensions established by its producer. A
scored-content identifier derived from an exact problem and raw gold answer can
preserve source lineage and a response-matrix join; it cannot stand in for the
scientific item identity owned by
[`MONOGRAPH.md` §2.1](MONOGRAPH.md#21-items-verifiers-and-the-bank),
which also includes prompt context, environment, and verifier version. The full
item identity is established only at the later boundary that owns and fixes all
of those values. A narrower key remains provenance and is named for that
narrower meaning.

Do not use dependency dictionary keys, singleton “last” values, pending caches,
serialized side columns, sentinels, or callback order as scientific interfaces.
Add a boundary type only when the executing path carries the value and the type
removes a concrete ambiguity.

Before representation, classify each value as immutable caller or authority
input, transition-local value, committed cross-transition state, or derived
publication or evidence. The producer-to-consumer dependencies within one
transition are acyclic. Recurrence crosses a named commit boundary through
committed state; peer back-references, callback-order scratch, and pending or
“last” fields do not substitute for that boundary.

Each scientific transition reads one committed snapshot. Pre-transition
decisions are immutable, and a row cannot change the one-step-ahead state used
to score itself. Candidate state is not current state until its owner commits
it. Derived publications carry the identity and clock of the committed state
from which they were produced.

## 5. Evidence roles

Keep these roles distinct even when they concern the same item:

- source and target-population evidence;
- calibration, validation, and adoption evidence;
- fresh responses and replay responses;
- source behaviour policy and current-policy evidence;
- verifier outcomes and response eligibility;
- one-step-ahead predictions used by training;
- fixed-design checkpoint measurements;
- held-out validation;
- audit and evaluation evidence; and
- immutable research evidence.

An executor produces observations, not its own admission decision. When a
scientific or confirmatory decision requires admission, its owner publishes an
admitted or rejected result from independently checkable observations. Missing
required observations leave that claim `NOT RUN`; file existence, serialization
success, producer labels, or self-validation cannot establish admission.

Fresh training evidence may affect scientific state only after the base-optimiser
transition that consumed it succeeds. Replay never becomes fresh
evidence. Measurement, validation, audit, and evaluation are separate
publications and cannot enter actor coefficients, the one-step-ahead predictive law,
proposal, replay, or model selection. A protocol may let a prespecified summary
invoke an already-frozen training-health stop only when the monograph assigns it
that consumer and its analysis is frozen; it cannot change the stopping rule or
any training state. The monograph owns the exact use and timing of every evidence
role.

## 6. Framework ownership

The scientific design owns which admitted response rows and provenance
constitute an update. Once those rows cross the concrete framework edge, the
base optimiser executing the current path remains the sole owner of:

- base-optimiser batching and ordering;
- current-policy probabilities;
- base-optimiser loss aggregation and normalisation;
- backward computation;
- optimizer and scheduler mutation;
- base-optimiser distributed reduction;
- policy publication; and
- base-optimiser checkpoint mechanics.

Project code supplies only scientific inputs and detached scientific values
that a validated base-optimiser path demonstrably lacks. It never copies or
reimplements the framework training loop, differentiable ratio, loss,
aggregation, backward pass, optimizer or scheduler mutation, distributed
reduction, policy publication, or framework checkpoint mechanics.

When the installed framework exposes a required coefficient or success
lifecycle only through an overridable owner method, one concrete adapter may
coordinate project-owned work at that observed edge: translate immutable
project rows into detached values, derive a project-state candidate locally,
invoke the unchanged framework operation exactly once, and commit the candidate
only after that call returns successfully. Such an adapter owns no pending
cross-hook state, framework mutation, shadow optimizer, alternate training loop,
or second control plane. The unmodified control arm constructs no scientific
state and uses the framework's own trainer behavior directly. A project-state
transition is not evidence that a base-optimiser transition succeeded.

Before changing a base-optimiser-owned boundary, inspect the installed source and
execute the relevant unmodified base-optimiser path. A project seam has one
current caller, one consumed output, and evidence for the framework behavior it
affects; when it touches the learning path, include inactive-path parity.
Observed code and execution determine the seam.

An unobserved framework property leaves the corresponding parity, failure,
publication, or continuation claim unsupported. Missing observability does not
by itself earn a project observer, schema, fixture, hook, wrapper, or sidecar,
and it does not block separately owned work that does not rely on that property.

## 7. Commit, failure, and publication

Within a base-optimiser training transition, project-owned fitting and
publication are transactional. A project-side failure detected before the
framework call prevents that call. Only observed framework success permits
commit of candidate state derived from that transition and its corresponding
evidence.

If dependency-owned mutation may have begun before failure, terminate the
attempt without publishing scientific state or a completion artifact. A failed
confirmatory attempt is final under its identity. Any retry has a new identity
and reconstructs boundary zero; it cannot replace the failure. Do not claim an
unproved rollback or continue from dependency state whose relevant future
behavior is not preserved.

Distinguish outcomes only when a current producer can emit them and a current
consumer requires different behavior. Required distinctions are never collapsed
into `None`, zero, NaN, an empty collection, a warning, or stale success-shaped
data. An adequate exception from its natural owner is preferable to a project
wrapper that adds no needed meaning.

## 8. Distributed and device boundary

The selected framework owns policy layout, framework collectives, gradient
reduction, and distributed checkpoint state. The scientific core neither
inspects policy sharding nor invents a parallel collective or replication
protocol.

When distributed scientific state becomes active, its observed producer and
consumer determine whether it is immutable replicated, reduced, published by
one owner, or deliberately rank-local. Every participating rank enters an owned
collective with compatible order, shape, and dtype. A rank-local condition cannot
decide whether a shared transition occurs.

Device and dtype conversion occurs only at an explicit scientific or framework
boundary. Measurement code does not assume model placement. Observability adds
no undeclared hot-path synchronization.

## 9. Persistence, publication, and attempt identity

Persistence is added only when an executing producer has real state and a named
current consumer needs it. The saved inventory is derived from that producer and
consumer; a planned continuation, future mechanism, or convenient serializer
creates no field, codec, manifest, or publication protocol.

A published unit has one identity and an unambiguous completion boundary. Its
current consumer must decode the complete value before using it, and save and
load must preserve the named state mechanically. The publication mechanism is
chosen from the observed writer and reader; this design does not prescribe a
transaction protocol before those actors require one.

The [current confirmatory protocol](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol)
uses committed checkpoints for scheduled evaluation and immutable evidence, not
for same-attempt training continuation.
An unexpected failure after a seed–arm attempt begins makes that attempt final.
A retry receives a new identity, reconstructs boundary zero, and remains visible
beside the failed attempt. A framework-native resume may support local
development, but it is not confirmatory evidence and does not preserve the
original attempt identity.

Planned segmented continuation is unsupported until a real caller requires it
and a pre-outcome protocol defines the scientific attempt, required saved state,
and admissible evidence. That later claim must be reconciled at its owner before
implementation; it does not earn dormant random-state machinery now.

Measurements, held-out validation, audit, and analysis outcomes are not
training state. Boundary-zero construction is not a learned checkpoint;
equality across arms is established before response evidence is consumed.

## 10. Observability, evaluation, and evidence

Metrics consume committed snapshots and never own or change training state. Each
metric states its population, unit, window, aggregation, and empty-evidence
behavior. A failed diagnostic records failure and cannot republish a prior value
as current.

Every evidence-producing run records its caller inputs, admitted scientific item
identities and applicable source-content lineage, seeds, deterministic settings,
behaviour policies, response distributions, resource allocation, relevant
admission decisions, failures, and compute accounting required by its active
protocol. Evidence describes what
executed; it does not certify itself.

Evaluation is an idempotent consumer of a complete published training state. It
publishes immutable records and cannot mutate training state, its checkpoint, or
the one-step-ahead predictive law. Failed, rejected, excluded, restarted, and
insufficient-evidence attempts remain visible at seed level. Hidden retries,
post-result exclusions, changed stopping rules, and replacement artifacts cannot
be published as the original confirmatory run.

## 11. Public surface and coherence

Pure scientific code implements monograph-owned mathematics through explicit
inputs and return values. Mutable state changes through its owner. The concrete
framework edge translates only the representation needed by its current caller.
Entrypoints assemble those owners and invoke them; analysis calls shared
scientific code rather than reimplementing it.

No source tree, class inventory, helper, public export, or configuration field is
specified before a current caller needs it. Internal convenience creates no
compatibility obligation.

One fact has one owner. Other active documents state only their local
consequence and link to that owner. An active-document collision, unobservable
required invariant, or installed behavior contradicting an active contract
blocks the affected path or claim until it is resolved at its owner—not through
a fallback, compatibility branch, or compensating guard. Work independent of
the collision may continue.
