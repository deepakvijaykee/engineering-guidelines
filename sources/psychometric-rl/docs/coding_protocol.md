# Psychometric-RL coding protocol

This document owns the procedure for executable planning, uncertainty
resolution, implementation, failure investigation, minimization, review entry,
protocol recovery, and research-result handling. It does not own scientific
meaning, stable design invariants, verification admission, review judgment,
public implementation names not fixed by scientific protocol, dependency
declarations, or the current implementation choice.
Those belong respectively to [`MONOGRAPH.md`](MONOGRAPH.md),
[`DESIGN.md`](DESIGN.md), [`TEST_PLAN.md`](TEST_PLAN.md),
[`REVIEW.md`](REVIEW.md), [`NOMENCLATURE.md`](NOMENCLATURE.md),
[`requirements.txt`](../requirements.txt), and
[`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md).

This is one closed loop, not a serial gate schedule. Its unit is a complete
behavior from a real caller to a consumer-visible result. Depth follows the
claim: a local deterministic transformation needs much less evidence than a
scientific estimator, distributed transition, publication or continuation
boundary, or
confirmatory result. The one invariant process boundary is the non-author
review after every executable file change in the active repository.

Documentation-only work follows
[`AGENTS.md` § Documentation review](../AGENTS.md#documentation-review).

## The development loop

For each executable increment:

1. derive the requested behavior and evidence from sources outside the
   implementation;
2. trace the real producer, consumer, owner, and installed dependency path;
3. establish that the unchanged evidence rejects the previous or named wrong
   behavior;
4. implement the shortest complete vertical path, changing one active
   executable file at a time through the engineering gate;
5. prove the requested delta, preserve earlier admitted behavior, and show that
   the real entry point reaches the retained surface;
6. counterfactually remove or contract the search residue while holding that
   evidence fixed;
7. obtain one fresh-context review of each exact minimized file version and the
   cumulative path; and
8. make only the minimized, reviewed result the next baseline.

A green test is the middle of this loop, not its end.

## Before executable implementation

Bound one change by its behavior, not by a convenient file, layer, or helper.
Keep the working record in the conversation or handoff unless a current
consumer needs a repository artifact; do not create process inventories.
After context compaction or a transfer between agents or sessions, do not resume
from the latest task cursor alone. First apply the re-entry check in
[`Handoff and research results`](#handoff-and-research-results). If the complete
active obligation and exact stopped state cannot be reconstructed, recover them
from the raw request and cited sources or stop and ask; do not fill the loss from
the current implementation, tests, or an inferred local goal.

### Freeze the behavioral slice

Before production search can redefine the target, reconstruct the complete
active obligation. Distinguish accepted decisions and later corrections from
exploratory questions. Bind every active clause to the current terminal result,
a named residual obligation and later terminal, an owner collision, or an
explicit supersession. “Not part of this slice” may postpone an obligation but
cannot erase it, and a residual obligation earns no executable surface.

Then trace and record:

- the raw user request, accepted decisions, and corrections;
- the owning sections and any execution-established external facts;
- the real entry point, terminal consumer, and requested observable;
- the prior admitted commands and observations that must remain true;
- an oracle independent of the implementation and its artifacts;
- a realistic underbuild and overbuild that the evidence must reject; and
- the unchanged current-caller command and its actual pre-change result when a
  failing path already exists.

Express the slice as the bounded consumer-transition map and apply the live-edge
criterion defined by
[`REVIEW.md` § Review model and context](REVIEW.md#review-model-and-context)
before proposing code, tests, fixtures, or files. Keep it as a working record in
the conversation or handoff, not a new repository artifact. Derive the
executable file allowlist from this map only after every required edge is
represented. Apply the semantic-conservation invariant in
[`DESIGN.md` §1](DESIGN.md#1-boundary-and-dependency-direction): trace through
intermediate artifacts to the original owner of both each value and its
meaning, and preserve every current-consumer dimension unless its owner
authorizes aggregation or discard.

When the increment selects scope or architecture, the wrong behavior includes a
locally coherent underbuild that stops before the consumer and an overbuild that
reaches it through unneeded ownership. The intended result must distinguish
both.

The slice is the smallest complete caller-to-observable behavior. A multi-file
implementation may pass through expected failing intermediate versions, but
those versions are sequencing states, not completed increments. An intermediate
artifact closes work only when the user or an owning authority makes that
artifact independently useful.

Bound the implementation work, never the scientific formulation exercised by
that work. Every retained production increment implements the final selected
formulation for the behavior it owns. A scientifically reduced candidate used
to discover numerical behavior remains a disposable counterfactual; passing its
own test or leaving a later replacement on the plan cannot promote it into the
production baseline.

An author-written plan, test, fixture, or executable candidate cannot originate,
narrow, or broaden the verbatim request, scientific formulation, or terminal
consumer. An executable slice may expose a conflict with an upstream owner, but
it cannot amend that owner to make its own shape admissible. Stop the affected
slice and reconcile the authority as a separate decision; resume implementation
only against the resulting owner. If the request, active owners, current code, or
external reality leave a material choice unresolved after tracing, ask the
user. Do not choose the smaller or larger convenient interpretation.

### Trace reality before adding structure

Resolve an unknown in this order:

1. read the complete relevant owning section;
2. read the actual producer and consumer in project source;
3. follow the exact path in the installed external source used by the current
   environment;
4. run the smallest probe that distinguishes the remaining hypotheses; and
5. ask the user only if the answer remains load-bearing and unavailable.

Record what answered the question. A check has one of two provenances:

- **owner-prescribed** — cite the section that requires the boundary; or
- **execution-derived** — cite installed `path:line` or verbatim probe output
  showing that a real producer emits the distinguished state.

Uncertainty is not provenance. It does not earn a guard, optional field,
fallback, compatibility path, retry, version branch, validator, wrapper, or
configuration choice. Preserve an adequate natural failure or repair the
earliest owner instead.

When the project must implement an established numerical or statistical method,
trace more than its defining equations. First fix the admitted input, model and
identification, required uncertainty, terminal consumer, update cadence,
publication boundary, and problem scale. Then inspect primary references and
maintained implementations for the parameterisation, numerical schedule,
convergence criterion, failure behavior, and resource scaling that make the
method work in practice, and execute a representative implementation or probe at
the relevant geometry when possible. Those sources inform the project-owned
implementation; they do not override the monograph, import an unrelated library
architecture, or certify the result. Freeze an independent higher-precision or
otherwise distinct oracle and a realistic competing method before selecting the
production realization.

A support construct is justified only when the current entry point reaches it,
a named consumer needs its distinct behavior, it sits at the earliest owner
able to enforce the invariant, and unchanged evidence fails without it. A test
around the construct proves behavior, not necessity.

Before choosing representation, describe the literal causal path in execution
order and classify each value as immutable caller or authority input,
transition-local value, committed cross-transition state, or derived
publication or evidence. Within one transition the path is acyclic; recurrence
crosses a named commit boundary. At each real collection, device, process, or
I/O boundary, include the cardinality and resource effect in the trace. A
reachable edge that loses identity or meaning, or performs work inconsistent
with the claimed scale, is not a complete path.

### Establish discriminating evidence

Run the frozen command before a repair when the failing path exists. For a new
boundary, execute the realistic wrong behavior when practical without editing
production code merely to manufacture failure. A setup error, missing
dependency, skipped scenario, unavailable device, or assertion that never
reaches the production boundary is `NOT RUN` or setup evidence, not the required
red result.

Suitable independent oracles include a hand-derived or enumerated case, a
frozen external artifact, a distinct exact derivation, unmodified dependency
behavior, or an already admitted contract fixture. Expected values computed by
the production path, project artifacts accepted only by project validators, and
the producer's own success label are not independent.

For a fixed external corpus, an oracle owns the independent judgement and its
provenance, keyed to a stable producer identity. It does not become another
owner of the producer's records. Tests obtain the complete values independently
from the producer, or from a mechanically derived transport snapshot whose
binding to that producer is checked independently. A copied value and a copied
digest in the same fixture cannot establish that binding.

If the named wrong behavior remains green, repair the evidence boundary before
implementing. If execution invalidates the premise of the oracle, record the
collision and derive a replacement from the unchanged request, upstream owner,
and terminal consumer. Do not revise the requested behavior to match the
candidate.

## Implement the literal vertical path

Begin with the shortest direct sequence from the real producer to the terminal
consumer. Derive files and artifacts from the frozen consumer-transition map:
for each proposed artifact, name its single purpose, the facts it owns, the
upstream owners it references, and the current consumer that needs it. Record
control and invocation separately; call direction and recurrent state do not
transfer ownership. The code should read in execution order. Add a function for
a stateless transformation and a class only for current identity, mutable state,
or lifecycle ownership. Split files only at a distinct owner, lifecycle, or
independently consumed result, not to satisfy a size or workflow preference.

Apply
[`REVIEW.md` § Human-readable code and durable explanation](REVIEW.md#human-readable-code-and-durable-explanation)
before accepting a comment as a readability repair. First make the names,
control flow, and boundaries carry the ordinary execution. Then document a
caller's non-obvious contract or a durable reason, invariant, mathematical
transformation, unit, ownership boundary, or external constraint that the code
cannot express directly. For non-obvious mathematics, make the local
explanation sufficient to connect the governing equation to the implementation
and convey the intuition not already clear from names and expressions,
including an update's direction where applicable. Use links only to identify
the full owner or derivation. Reread each explanation with the complete
resulting file and its owner; stale prose fails the change with the code it
describes.

Choose the least powerful representation that expresses the path: a literal or
local binding before a named pure transformation; a transformation before an
immutable boundary value; a boundary value before persistent state; persistent
state before a separate file; and a concrete file before an interface or
registry. Move to the next form only when the current path supplies the
identity, lifecycle, ambiguity, second consumer, or second implementation that
earns it.

Challenge the proposed decomposition in both directions. If merging neighbours
would let an artifact produce and admit the same fact, hide independently
changing owners, or make one purpose unreadable, keep the boundary. If removing
a seam leaves the same owner, lifecycle, consumers, and evidence, remove it.
Also challenge pass-through layers by inlining or contracting them; literal
deletion is not a sufficient necessity test when callers merely mirror the
abstraction. The single-file gate follows the mutation order required by the
frozen discriminating evidence; it neither selects the decomposition nor
derives that order from fact flow or invocation. The number or cost of review
rounds never licenses combining owners or introducing a pass-through layer.

Do not add a package hierarchy, manager, registry, callback layer, alternate
representation, generalized configuration surface, backend abstraction,
compatibility branch, or publication format before the current path requires
it. The first real instance stays direct. A shared abstraction is considered
only when a second executing instance demonstrates the common contract and both
paths retain parity.

Every behavior-affecting caller choice is supplied once and consumed by its real
owner. A fact fixed by the entry point's purpose is not configuration. A future
mechanism receives no flag, false branch, placeholder state, test fixture, or
public export.

Words such as correct, faithful, robust, scalable, simple, reproducible,
maintainable, and extensible constrain selection among representations already
required by the traced path. They do not create parsers, guards, pins,
transactions, audit artifacts, configuration, or extension seams. Those require
a current owner and a discriminating observation of their own.

A dependency is a construct. Declare it only in the increment whose executing
path imports it directly, and remove it when its last current importer
disappears. Declared versions do not establish installed behavior; source trace
and execution do.

Before adding or moving a module boundary, reconstruct the runtime and
type/ownership dependency edges required by
[`DESIGN.md` §1](DESIGN.md#1-boundary-and-dependency-direction). Do not make a
cycle importable through a forward reference, postponed annotation, type-only or
local import, dynamic registration, or a mediating abstraction. Repair the
ownership direction or remove the unearned boundary, and execute the real
annotation consumer when dependency behavior relies on runtime annotations.

### Preserve the base-optimiser learning spine

Before changing a framework-owned boundary, execute the selected unmodified
entry point and inspect the installed source actually reached. Keep
base-optimiser batching, probability construction, loss normalisation,
optimisation, reduction, publication, and checkpoint mechanics with the
framework as required by
[`DESIGN.md` §5](DESIGN.md#6-framework-ownership).

Add one project seam only when execution exposes a value that cannot cross an
existing boundary. It has one producer, one consumer, one consumed output, and
claim-appropriate evidence. If it affects learning, include inactive-path
parity against the same base-optimiser trajectory. An unobserved framework
property leaves only the corresponding claim unsupported; it does not justify a
project-owned replacement.

### Investigate a failure before changing code

After an unexplained execution failure, stop mutation on the affected path.
Preserve the literal command, inputs, traceback, relevant state, natural
dependency outcome, and any side effect known to have begun. Separate observed
facts from inference, state competing causes, and falsify them through the real
producer-to-consumer path and installed source.

Locate the earliest owner able to make the invariant true. The repair may be
code, caller input, configuration, dependency state, authority reconciliation,
or no change. If deleting the failing responsibility still permits the requested
result, contract the path instead of surrounding the failure with machinery.
Two consecutive guard-oriented responses to the same failure enter
[protocol-breach recovery](#protocol-breach-recovery).

## The single engineering change gate

Change one executable file at a time in the active repository. After each
resulting version changes—including source, tests, scripts, runtime
configuration, dependencies, schemas, fixtures, generated evidence, and
research artifacts—make no further active executable mutation until that exact
version receives `ADMIT` from a reviewer who did not author it.

Before review, the author reads the complete resulting file and relevant
neighbours; reconstructs its producer, consumer, ownership, dependency, and
failure paths; rereads the applicable authority; inspects the exact diff and
untracked surface; and records actual commands, failures, skips, deselections,
and unavailable scenarios.

The reviewer receives the source trace and, where
[`REVIEW.md` § Independent review](REVIEW.md#independent-review) requires it, the
blind first-stage result, together with the exact file and hash, diff, cumulative
repository context, and verbatim evidence. The reviewer checks the outcome
derived from its external sources; it does not accept an author-created
requirement or author a narrower or broader one.

`ADMIT` permits the next active executable mutation. It does not turn an unrun
integration or unsupported scientific claim into a pass. An expected failing
intermediate file may be admitted only when it reaches the intended boundary
and makes the next owner-level change decisive. `HOLD` permits only its named
minimum repair; the new hash is reviewed again. A repair that changes another
file's context also invalidates the affected earlier verdict.

Disposable counterfactual candidates outside the active repository are test
inputs, not implementation increments. They must not be imported, published,
declared as dependencies, or relabelled as documentation or scaffolding. Only a
simplification proved there may be applied to the active repository, one
executable file at a time through this gate.

## Prove the completed slice

Completion evidence has five parts:

1. **Delta:** the frozen outcome passes on the candidate and fails on the
   unchanged prior or realistic wrong behavior.
2. **Preservation:** every previously admitted command and observation affected
   by the slice still passes.
3. **Conservation:** every required identity, meaning, state, and resource
   dimension survives each transformation.
4. **Reachability:** execution from the real entry point reaches every retained
   production construct; every retained support construct is reached by a named
   evidence consumer.
5. **Scope:** the terminal consumer receives the requested result, while the
   overbuilt and underbuilt alternatives remain rejected.

Report the exact commands and actual results. Tests that exercise only a helper,
schema, fixture, or producer-created artifact cannot establish reachability or
completion at a later boundary.

### Counterfactual minimization

Run minimization only after the delta and preservation evidence discriminate;
weak evidence would delete required behavior.

Against an isolated copy of the candidate, traverse the slice's additions in
reverse search order: first coherent edit groups, then files, then surviving
constructs or edits. Temporarily remove one candidate unit and rerun the frozen
delta and preservation evidence. Challenge retained layers by inlining or
contracting them as well as deleting them. Keep the simpler form whenever the
same terminal behavior, semantic conservation, ownership, and readability
remain. Iterate until another pass removes or contracts nothing at the chosen
granularity.

This establishes local minimality relative to the frozen evidence, not universal
optimality. It is stronger than asking the producing model to “clean up” its own
patch and weaker than a proof under untested requirements. The independent
oracle, wrong behavior, real-consumer execution, and fresh review are therefore
not optional substitutes for one another.

Do not minimize unrelated user work or use destructive operations against the
active tree. If an isolated trial cannot represent the real environment, report
minimization as `NOT RUN` and do not claim the corresponding necessity proof.
Apply proven removals to the active repository through the per-file gate, rerun
the complete proof, and make the minimized result the new baseline.

## Protocol-breach recovery

When a trigger in
[`AGENTS.md` § Protocol-breach containment](../AGENTS.md#protocol-breach-containment)
fires, stop active mutation and preserve the current state. Recovery repairs the
control loop, not a catalogue of symptoms:

1. reconstruct read-only the requested outcome, last trustworthy baseline,
   changed surface, real callers, actual commands, and where evidence or
   ownership ceased to discriminate;
2. use the frozen outcome and prior evidence to decide whether the affected
   surface is retained, removed, or rebuilt at its owner; destructive cleanup,
   dependency mutation, or scope expansion requires the applicable user
   authority; and
3. re-enter with one complete behavioral slice, decisive failing evidence, and
   the per-file gate. A previously false admission must now produce `HOLD`
   against the preserved bad version before the repaired contract is trusted.

An unresolved failure remains visible. Recovery does not infer a pass, silently
restart, add guards around an untraced state, or create a standing issue
inventory.

## Handoff and research results

The handoff is a compact continuity record, not an authority, issue inventory, or
transcript of private reasoning. Whether used for ordinary transfer or context
compaction, it must let a reader without the preceding conversation reconstruct:

- the requested terminal and the ordered accepted corrections, supersessions,
  and unresolved owner collisions;
- every residual obligation and its later terminal;
- the current caller-to-observable slice and external behavior relied upon;
- established facts with their provenance, unsupported claims, and deliberate
  deferrals;
- the underbuild and overbuild that the frozen evidence must reject, and the
  prior admitted evidence that must remain true;
- session constraints that affect the work; and
- the exact last command and actual result, current blocker, next discriminating
  observation, and why it is next.

For completed executable work it also carries the resulting file hashes,
minimization result, and review verdicts. It links to owners and evidence instead
of restating their contracts. On re-entry, check the record against those sources
and apply later user messages only as ordered deltas. Resume only when the full
active obligation and exact next safe action are recoverable; otherwise return
to the raw record and sources or stop and ask.

Before a research run, apply the frozen operating protocol in
[`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol) and
the research-admission boundary in
[`TEST_PLAN.md` Gate 8](TEST_PLAN.md#gate-8-evaluation-and-paper-protocol).
Freeze behavior-affecting inputs before outcomes, record values actually
consumed, and keep production, validation, adoption, measurement, evaluation,
and audit owners distinct. Publish immutable seed-level outcomes and failures;
exclusion, restart, replacement, or changed analysis remains visible.

Say the requested scope is complete only when its real path works end to end,
the frozen evidence rejects the wrong behavior and preserves prior behavior,
the reachable implementation has been minimized, and the exact resulting file
versions have been independently admitted. Confirmatory research completion
additionally requires the monograph protocol and Gate 8.
