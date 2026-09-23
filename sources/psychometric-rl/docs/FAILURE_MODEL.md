# Structural failure model

This document owns the generative model of structural failure inherited from
superseded psychometric-RL implementations. It names root mechanisms that can
make a codebase locally defensible and globally unmaintainable. It is not an
issue catalogue, backlog, audit checklist, implementation authority, or source
of scientific meaning.

Detailed historical symptoms remain immutable under [`archive/`](../archive/),
including the retired active catalogue. [`AGENTS.md` card rule
9](../AGENTS.md#the-card) owns finding closure. A symptom that fits a root below
does not add a new entry here. Revise this model only when traced evidence shows
a distinct generative mechanism that the existing roots cannot explain.

## 1. Execution-free expansion

**Root mechanism.** Prose, anticipated experiments, framework breadth, or an
unobserved future check is treated as authority to construct production surface.
Several mechanisms then exist before one literal base-optimiser path establishes
the boundary they must cross.

**System consequence.** Flags, registries, adapters, recovery formats, tests,
and configuration combinations multiply without a current consumer. Later work
must preserve their implied contracts, so the first unexecuted design becomes
the architecture.

**Structural exclusion.** A bounded slice begins with a real caller and an
observable result, earns only the surface its path consumes, and admits no
surface solely for future work. An unsupported claim cannot be bypassed by
implementing around its missing evidence, but it does not prevent work
independent of that claim. Executable meaning follows content, not directory,
filename, prose labels, incomplete bodies, or a promise to “promote” the
artifact later.

## 2. Fragmented ownership and implicit time

**Root mechanism.** A mutable fact or transition is distributed among trainers,
callbacks, helpers, caches, persistence code, and incidental call order. Each
local writer is reasonable because no complete owner exists.

**System consequence.** Peer meshes, back-references, shadow copies, split
checkpoint orchestration, stale diagnostics, and recovery inconsistencies
appear. The same fact acquires several clocks and several partial meanings.

**Structural exclusion.** Each mutable fact has one owner, one mutation path,
one clock, and one publication boundary. Consumers receive committed values;
they do not infer lifecycle from callback order, object presence, counts, or a
neighbour's private state.

## 3. Partial construction represented as absence

**Root mechanism.** Split construction, unsupported modes, or uncertain
dependency behavior is represented with optional collaborators, sentinel
values, lazy wiring, capability probes, and downstream guards.

**System consequence.** Absence becomes a mode system. Every consumer must ask
which pieces exist, a new guard is rational at each site, and the happy path can
no longer be reconstructed without simulating a matrix of partial states.

**Structural exclusion.** Trace the actual producer through installed source
and execution. Establish the value once at the earliest live boundary. Absence
is representable only when a real producer emits it and a named current
consumer behaves differently; otherwise construction is made complete or the
unsupported path is rejected.

## 4. Domain and identity erosion

**Root mechanism.** Scientific identities, clocks, state transitions, and
publication states travel as generic dictionaries, positional rows, raw
booleans, strings, or framework-owned containers. Their invariants live in
prose and are reinterpreted by consumers.

**System consequence.** Row misalignment, semantic aliases, derived facts
stored as mutable state, parallel field bundles, and repeated validation arise.
Persistence and distributed transport preserve bytes without necessarily
preserving meaning.

**Structural exclusion.** Stable identity accompanies every row-dependent
value. A boundary representation is introduced only when a current path carries
a real ambiguity and the representation removes it. Ingress admits meaning
once; downstream code relies on the admitted domain value.

## 5. Framework shadowing

**Root mechanism.** Project code predicts or copies framework behavior
before executing it. Private assumptions spread across subclasses, callbacks,
samplers, launchers, and checkpoint sidecars.

**System consequence.** A project-owned control plane grows beside the
base-optimiser learning spine. Framework upgrades, distributed behavior, save/load, and
failure semantics must then be mirrored across scattered sites, while
self-consistent project tests can remain detached from the real transition.

**Structural exclusion.** Execute the selected base-optimiser path first and
inspect the installed source actually reached. Keep one concrete framework edge;
the framework owns its base-optimiser transition, and project code owns only the
smallest scientific value or seam execution proves missing.

## 6. Admission collapsed into production

**Root mechanism.** Creation, serialization, a finite value, a passing
producer-owned test, a launcher success, or the implementation's own label is
allowed to accept the artifact or claim it produced.

**System consequence.** Green evidence becomes possible under the wrong
behavior. Missing scenarios become skips, partial recovery looks complete, and
one-step-ahead prediction is mistaken for held-out validation.

**Structural exclusion.** Freeze an independent oracle and a realistic wrong
implementation before the repair. Keep production, publication, validation,
adoption, measurement, evaluation, and audit owners distinct. A producer may
present evidence but never admit itself.

## 7. Closed-loop local admission

**Root mechanism.** The producing agent is allowed to choose which parts of the
request are relevant and then choose the effective specification,
decomposition, implementation, tests, and explanation. A requirement marked
“not in this slice” can disappear, while a broad adjective or an intermediate
field name can acquire meaning that its owner never supplied. The resulting
local graph can be complete but lossy: distinct identities are grouped away,
resource work is hidden inside a reachable edge, or a pass-through abstraction
survives because literal deletion would break its callers. During search the
agent narrows a difficult requested outcome to an internally coherent
intermediate artifact or broadens a simple path around anticipated problems.
Its tests and later review then evaluate that derived target. Failed hypotheses
and temporary abstractions remain in the product because the first green state,
not the smallest sufficient state, ends the search. Each individual decision is
reasonable, so diff review and issue-by-issue cleanup admit the accumulation. A
nominally fresh reviewer remains inside the loop when it receives an
author-selected request subset or sees implementation-shaped tests or
categories before reconstructing the semantic boundary from the raw request,
external producer, and real consumer. The workflow itself can become an
unnoticed design input: distinct owners are collapsed to avoid another review
round, or artificial seams are introduced because the process names a file or
stage.

**System consequence.** The implementation, its tests, and its rationale agree
while the real consumer is still missing or surrounded by unneeded ownership.
Large files, optional-path density, configuration languages, issue relabelling,
underspecified but polished utilities, and exhaustive but incomplete audits can
all coexist with green evidence. More instructions or additional review rounds
remain inside the same epistemic loop and can increase noise without restoring
the original outcome. File boundaries then reflect compliance convenience
rather than ownership, so a copied fact and its copied check can certify one
another inside an apparently rigorous test.

**Structural exclusion.** Before choosing representation, preserve every active
request clause as a current terminal, named residual obligation, owner
collision, or explicit supersession. Work in complete vertical caller-to-result
slices whose transformations conserve the current path's identity, meaning,
state, topology, and resource dimensions. Freeze the requested
consumer-visible outcome, independent oracle, realistic underbuild and
overbuild, and previously admitted evidence before production search can
redefine them. Derive the acyclic flow of facts from their owners to their
consumers, then choose the weakest representation that expresses it. A file
boundary follows a distinct owner, lifecycle, or independently consumed result;
challenge it by removal and by contraction or inlining. The per-file gate
orders those already justified boundaries and never determines them. Once the
evidence passes, remove or contract new surface while the frozen outcome and
prior evidence remain true; a passing test around a construct does not prove
its necessity. Then a fresh non-author reconstructs the complete obligation and
causal path from the raw sources before seeing the exact minimized file version.
An erased obligation, unauthorized aggregation, incomplete path, unexplained
survivor, process-shaped decomposition, or evidence that also accepts the named
wrong behavior receives `HOLD`.

## Using the model

A structural finding records the observed producer-to-consumer path, the root
mechanism above, the earliest owning repair, and evidence that can reject the
wrong structure. Repair the root; do not enumerate adjacent symptoms or append
a new rule for each one. If several symptoms share a root, one owner-level
repair subsumes them only after it removes their reachable causes.

The model is deliberately small. Its adequacy is tested by whether a fresh
reviewer can explain how an observed structural failure is generated and where
the current path must be repaired. A failure that cannot be explained is
evidence to revisit the model; a new syntactic variant of an existing failure
is not.
