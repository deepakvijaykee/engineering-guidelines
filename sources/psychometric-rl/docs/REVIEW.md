# Review, audit, and closure

This document owns twelve reusable review lenses, the audit questions that
operationalize them, and the independent per-file review contract.

It does not define the scientific method, select an implementation shape, or
prescribe runtime inputs. Use:

- [`MONOGRAPH.md`](MONOGRAPH.md) for mathematics and algorithms;
- [`DESIGN.md`](DESIGN.md) for stable implementation and ownership invariants;
- [`AGENTS.md` card rule 9](../AGENTS.md#the-card) for finding-disposition
  semantics;
- [`TEST_PLAN.md`](TEST_PLAN.md) for engineering verification guidance and
  confirmatory research admission;
- [`FAILURE_MODEL.md`](FAILURE_MODEL.md) for the generative structural roots
  distilled from historical failure; and
- [`AGENTS.md`](../AGENTS.md) for authority routing and change classes.

An audit is allowed to find no defect. More findings, checks, types, or prose do
not imply greater assurance. Adding scaffolding to make an audit appear thorough
is itself an adverse finding.

## The twelve review lenses

Select lenses from the behavior the change can affect, not from filename,
keywords, or diff size. A focused local utility may need only authority, live
path, contracts, and verification. Integrated scientific, training-state,
framework, persistence, distributed, protocol, and research-result reviews use
all relevant lenses and normally all twelve. Do not produce ritual `N/A`
verdicts for obviously untouched domains.

Report an applied lens as `PASS` with evidence or `FAIL` / `NOT RUN` with the
specific unsupported claim. The lenses structure judgment; they do not create a
second engineering gate.

| # | Axis | Operationalized by |
|:--|:--|:--|
| 1 | Authority, scope, and method consistency | [Authority and scope](#authority-and-scope) |
| 2 | Scientific fidelity and experimental isolation | [Scientific and evidence boundaries](#scientific-and-evidence-boundaries) |
| 3 | Ownership, lifecycle, and activation | [Representation, identity, ownership, and time](#representation-identity-ownership-and-time) |
| 4 | Architecture and complexity | [Live path and necessity](#live-path-and-necessity), [Human-readable code and durable explanation](#human-readable-code-and-durable-explanation) |
| 5 | Contracts, identity, and artifact admissibility | [Representation…](#representation-identity-ownership-and-time), [Persistence…](#persistence-and-artifact-admissibility) |
| 6 | Numerical and failure behavior | [Numerical, failure, and publication behavior](#numerical-failure-and-publication-behavior) |
| 7 | Distributed, device, and hot-path behavior | [Distributed, device, and hot-path behavior](#distributed-device-and-hot-path-behavior) |
| 8 | Persistence, publication, and attempt identity | [Persistence and artifact admissibility](#persistence-and-artifact-admissibility) |
| 9 | Configuration, observability, and result schema | [Configuration, observability, and research evidence](#configuration-observability-and-research-evidence) |
| 10 | Verification quality | [Verification and adversarial review](#verification-and-adversarial-review) |
| 11 | Structural-regression and adversarial audit | [`FAILURE_MODEL.md`](FAILURE_MODEL.md) |
| 12 | Research-run readiness | [`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol), [`TEST_PLAN.md` Gate 8](TEST_PLAN.md#gate-8-evaluation-and-paper-protocol) |

Axis 4 additionally covers the dependency and framework boundary
questions below.

## Framing a finding

Before reporting an issue, ask:

1. Which active owner supplies the invariant?
2. What observed producer-to-consumer path reaches the behavior?
3. Which supported input or outcome makes the issue consequential?
4. What evidence distinguishes the claim from a realistic wrong behavior?
5. Which earliest owner can remove the cause rather than mask its symptom?

Report a finding as:

```text
Invariant | Evidence | Reachable consequence | Root cause | Owning repair
```

Audit in leverage order: authority and scientific claim; live path and
necessity; representation and ownership; framework boundary; publication and
any claimed continuation; then local control flow. A later symptom need not be
repaired if the owning correction deletes it.

## Audit questions

### Authority and scope

- Does every claim have one active owner, with consumers linking rather than
  restating it?
- Has a stable invariant been mistaken for a selected runtime value, or an
  observed implementation choice generalized into policy?
- Does any document, test, fixture, or source file provide an experiment default
  or expected caller value that the caller should supply?
- Has historical or study-specific material entered the active build without
  current validation?
- Is the requested observable outcome still the review boundary, or has an
  author-written plan or intermediate artifact silently replaced it?
- Is every active request or correction still bound to the current terminal, a
  named later slice, an owner collision, or an explicit supersession—or did
  scope silently erase it?
- Is an unresolved scientific, design, dependency, or nomenclature collision
  being hidden by a convenient implementation choice?
- Did replanning preserve monograph science and frozen pre-registration while
  recording why engineering checks or sequencing changed?

### Live path and necessity

- What current entry point executes the changed behavior, and what consumes its
  output next?
- Does that observable result complete the requested increment for its real
  consumer, or merely make an internally coherent intermediate artifact?
- Can every new file, field, branch, helper, validator, wrapper, fallback,
  dependency, and output be traced to that call path, an invariant, or an
  evidence-producing claim?
- Can the claimed producer actually emit every handled outcome in a supported
  scenario, and is that shown by installed source or executed output rather than
  asserted?
- Would deletion leave the invariant enforced by an earlier owner or by the
  dependency's natural failure?
- Is support code growing while the literal path remains unexecuted or stuck at
  the same failure?
- Did an observed error lead first to root-cause investigation, or directly to
  another guard?
- Was an unknown resolved by reading the owner, reading installed source, or
  running a probe—or absorbed by a defensive construct?

A test around a new construct establishes its behavior, not its necessity.

### Human-readable code and durable explanation

Human-readable code lets someone unfamiliar with the change reconstruct the
ordinary execution path, domain values, and ownership without an explanation
from its author. Improve readability in this order:

1. use canonical domain names that state each value's role;
2. simplify and order control flow so the code carries the mechanics;
3. use docstrings for a non-obvious callable's purpose and caller-visible
   contract; and
4. use comments only for information the syntax cannot express.

A docstring explains what a callable provides, how it is used, and any
caller-visible side effect, failure, or restriction that is not already clear
from its name, signature, and types. It does not repeat the signature or narrate
the implementation. A comment explains a non-obvious reason, invariant,
ownership boundary, unit, external constraint, or mathematical transformation.
Mathematical comments identify the coordinates, signs, approximation, or
factorisation needed to understand the local computation. Merely naming a
method is insufficient. For a non-obvious numerical derivation, explain enough
of the governing equation-to-code mapping and plain-language intuition to make
the local computation understandable. Define symbols, shapes, signs, or
parameter order when the names and expressions do not already make them clear.
For an update, explain the discrepancy it corrects and why the result moves in
that direction; for another transformation, explain the ambiguity or cost it
removes.
Comments and docstrings are self-contained at that scope: a reader can
understand both the local mechanics and the mental model without following a
link. A link identifies the full owner or derivation and prevents the local
explanation from becoming a second authority; it supplements rather than
replaces the explanation.

A comment is not a repair for indirect code. If prose merely translates the
next statements into English, first rename, reorder, simplify, or contract those
statements. Retained comments use clear complete sentences, sit at the narrowest
scope they explain, and change or disappear with the behavior they describe.
They do not record implementation history, review dialogue, apology, future
architecture, or an unsupported exceptional case. The same standard applies to
tests: an independent oracle may explain why its construction differs from
production, while ordinary setup and assertions remain naming-led.

Callable boundaries must leave the active path visible. For a nested callable
or closure, trace every captured value to its producer and ask whether the
boundary obscures a current dependency, owner, consumer, failure meaning, or
evidence edge. Make the dependency explicit only when that trace shows that the
closure prevents reconstruction of the active path or the callable has a
current independently consumed contract.

Review the resulting file by asking:

- Can a new reader explain the main path and each non-obvious derivation in one
  pass?
- Does every docstring add caller-relevant meaning not already present in the
  signature?
- Does every comment state a durable fact that names and control flow cannot
  carry more directly?
- Is each explanation locally complete, with external links used for authority
  or deeper derivation rather than as a substitute for meaning?
- For mathematical code, can the reviewer explain the computation back in
  plain language—including its purpose and, where applicable, its
  direction—without using the method's name as the explanation?
- Would a behavior change make a nearby explanation visibly require revision,
  or could the prose silently become stale?
- Are comments compensating for a structure that should instead be simplified?

This local standard follows Python's guidance that stale or obvious comments
are harmful and that docstrings describe callable behavior
([PEP 8](https://peps.python.org/pep-0008/),
[PEP 257](https://peps.python.org/pep-0257/)), together with Google's distinction
between readable code, API documentation, and comments that preserve reasoning
the code cannot express
([review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html),
[Python style guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)).

### Scientific and evidence boundaries

- What estimand did the executed sampling, correction, scaling, and aggregation
  actually implement?
- Are target, proposal, source behavior, and current policy kept distinct?
- Can a response affect a prediction or coefficient that was required to be
  one-step ahead of it?
- Are fresh, replay, measurement, validation, audit, and evaluation evidence
  used only by their declared consumers?
- Do experimental comparisons differ only on their declared axis, with shared
  budgets, stopping, partitions, verifier behavior, and evaluation fixed before
  outcomes?
- Are unsuccessful, excluded, restarted, and insufficient-evidence runs still
  visible?

The monograph decides the scientific answers. The audit reconstructs execution
rather than trusting names.

### Representation, identity, ownership, and time

- Does each boundary value have one meaning, or must consumers recover meaning
  from sentinels, optional objects, keys, counts, position, or stale state?
- Who owns and writes each mutable fact and clock? Are shadow copies or
  alternate mutation paths present?
- Is a new representation required by an ambiguity on the current path, or was
  it introduced for future generality?
- Does each file boundary follow a distinct owner, lifecycle, or independently
  consumed result, or was the decomposition chosen to reduce or satisfy process
  steps?
- Would merging neighbouring files collapse production with admission or facts
  with their expected checks? Would removing the boundary leave the same owner,
  consumers, and evidence?
- Does an external-corpus oracle own only its independent judgement and
  provenance while obtaining producer-owned values independently, or can copied
  values and copied fingerprints certify one another?
- Does validation occur once at the earliest live boundary that can observe the
  needed invariant?
- Do stable identity and content lineage survive every transformation that the
  current path actually performs?
- Does each transformation conserve the required meaning, units, cardinality,
  order, grouping, failure, lifetime, topology, and resource effects, with every
  aggregation or discard authorized by the owner or current consumer?
- If a fingerprint is present, which active consumer verifies it and which
  identity claim requires it?
- Are behavior-affecting choices fixed once for the run, or re-derived
  downstream from raw inputs or object presence?
- Are clocks distinct where their events can diverge, and persisted only when
  a named current consumer depends on them?

### Dependency and framework boundary

- Is the active project-owned inter-module graph acyclic when runtime and
  type-only imports, quoted or postponed annotations, local or lazy imports,
  dynamic lookup, registration, callbacks, and state back-references are all
  treated as dependency edges?
- Does each forward reference or postponed annotation express a type relationship
  that independently requires deferred evaluation, or is it making circular
  ownership importable? If an executing dependency inspects annotations, was
  that real consumer traced and run?
- Was a protocol, base class, registry, or shared-types module introduced to
  express a current independently owned boundary, or only to move a dependency
  cycle?
- Has the exact installed dependency path been inspected and executed for the
  behavior on which the project relies, with the consulted `path:line` recorded?
- Before the project changed a base-optimiser-owned boundary, was the relevant
  unmodified base-optimiser behavior inspected and executed?
- Does the base optimiser still own its batching, probabilities, loss
  normalisation, optimisation, reduction, publication, and checkpoint mechanics?
- Is every project seam tied to an observed missing boundary, one current
  caller, and one consumed output—and, when it affects the base-optimiser
  learning path, inactive-path parity?
- Has project code begun shadowing base-optimiser success, clocks, optimisation,
  checkpoint publication, or continuation?
- Does scientific code remain independent of framework representations, device
  layout, and launcher mechanics?
- Is an abstraction justified by a current second consumer and demonstrated
  parity, or only by anticipated portability?

### Numerical, failure, and publication behavior

- What are the applicable probability boundaries, small denominators,
  accumulation precision, conditioning limits, and dtype/device transitions?
- Does a clamp, coercion, retry, or fallback follow from the mathematics or
  merely conceal invalid upstream state?
- Which failures can the current producer emit, and which current consumer
  requires them to have different meanings?
- Does an adequate natural exception already preserve the required failure?
- Can invalid or stale state appear as ordinary success, a neutral value, or a
  reused diagnostic?
- Is candidate state completely checked before its owner publishes it?
- If opaque dependency mutation may have begun, does the attempt stop without
  an unproved success or rollback claim?

### Distributed, device, and hot-path behavior

- What consistency and publication model did the executing path actually use
  for each active state?
- Do all participating ranks enter owned collectives in compatible order,
  shape, and dtype, including empty contributions?
- Can a rank-local observation decide a shared transition?
- Does scientific or measurement code assume policy placement or sharding?
- Are transfers and synchronization visible at owned boundaries?
- Does observability add undeclared host synchronization, collectives, model
  passes, or generation cadence?
- Has each claimed CPU, GPU, multiprocess, and multi-GPU rung actually run?

### Persistence and artifact admissibility

- Which named current consumer needs the artifact, and which observed values
  must it preserve for that consumer?
- Was the saved inventory derived from real produced state and that consumer
  rather than a planned continuation or future component?
- Are all consumer-required parts decoded before use?
- Is publication complete and unambiguous to readers and retention?
- Do save and load preserve the named state mechanically, without inference
  from presence, counts, or timestamps?
- Does a new-process consumer receive the named saved state without mutating the
  source artifact?
- Is same-attempt continuation absent unless a current caller and pre-outcome
  protocol claim it and evidence establishes it?
- After an unexpected confirmatory failure, is the attempt final, with any retry
  visible under a new identity reconstructed from boundary zero?
- Is artifact admission decided independently of creation, readability,
  serialization, or a producer's success label?

### Configuration, observability, and research evidence

- Is every value that the current caller actually chooses supplied, consumed
  without a hidden default or expected-value comparison, and recorded as used?
- Has a fact fixed by the concrete entry point's purpose been exposed as
  configuration despite having no supported caller choice?
- Does each configuration field have a current consumer, invariant, and
  discriminating check?
- Are unsupported choices rejected only by the first current owner able to
  decide, rather than by downstream defensive branches?
- Does each metric state its population, unit, aggregation, window, and
  empty-evidence behavior?
- Can logging or diagnostics mutate training, activate a mechanism, or republish
  a prior success?
- Are evaluation and analysis restricted to their protocol-authorized immutable
  consumers rather than alternate implementations or undeclared training inputs?
- Does the evidence record describe what ran without certifying itself?

### Verification and adversarial review

- For a repair, was the current-caller command run before the change and held
  unchanged?
- Is the oracle independent of the implementation and its artifacts?
- Does the evidence reject the applicable realistic wrong implementations or
  bypasses, including both an underbuilt and an overbuilt shape when scope or
  architecture is being selected?
- Do the requested outcome and every previously admitted observation still pass
  on the resulting system?
- Does each applicable test reach the live boundary it claims to verify?
- Does execution from the real entry point reach every retained production
  construct, or a named evidence consumer reach every retained support
  construct?
- After the evidence first passed, were new files and constructs challenged by
  counterfactual removal and contraction or inlining, retaining each
  simplification that left the frozen outcome, ownership, and prior evidence
  true?
- Are missing dependencies, skips, deselections, setup failures, and unavailable
  hardware reported as `NOT RUN` or `FAIL`?
- Were the complete diff and relevant untracked files reviewed?
- Was the changed-file version independently reviewed before the next executable
  mutation, with the exact hash, governing authority, cumulative call path,
  supported scenarios, and actual evidence?

## Independent review

Every resulting active-repository executable file version is reviewed by someone
who did not author it before any further active executable mutation. This is the
single engineering gate. It applies to source, tests, scripts, runtime
configuration, dependencies, schemas, fixtures, generated evidence, and research
artifacts, with no exemption for size or apparent obviousness.

Depth follows risk. A bounded pure utility receives focused contract, necessity,
and mutation review plus reconstruction of its place in the cumulative system.
Scientific estimators, training or random state, framework adapters, persistence
or continuation, distributed behavior, protocol or admission logic, and research
results receive read-only review of the complete transition and all applicable
lenses.

### Reviewer independence

The reviewer must not have authored any part of the file version under review.
Authorship includes prescribing the representation or decomposition used by a
repair: a reviewer who issues `HOLD` cannot admit the resulting repaired
version. The review occurs in a fresh context that did not produce the change.
It is bound to the exact file hash; any subsequent change invalidates the
verdict and requires the gate again.

### Review model and context

The caller supplies a capable independent reviewer and invocation as operational
inputs. No document selects a vendor, model, version, or command.

Review does not create the specification, and neither do an implementation
plan, test, fixture, or candidate. Before production search, the author
reconstructs the complete active obligation required by
[`AGENTS.md` card rules 2, 6, and 7](../AGENTS.md#the-card): the raw request,
accepted decisions, and corrections; upstream owning sections; real entry point
and terminal consumer; requested observable; prior evidence to preserve; and
independent underbuilt and overbuilt witnesses. Every active clause remains
bound to the current terminal, a named residual obligation and later terminal,
an owner collision, or an explicit supersession. A “non-goal” can limit the
current slice but cannot close or erase an obligation. That record is a trace to
its sources, not an authority that can narrow or broaden them. If the sources
conflict or do not determine a load-bearing boundary, the affected path returns
to the owner; neither author nor reviewer chooses a convenient replacement.

The bounded consumer-transition map records the requested observable; phase or
clock; current caller; actual producer inputs and fixed facts; identity, join,
semantic value and units; cardinality, order, grouping, missing, duplicate, and
failure semantics; owner, lifetime, clock, topology, and material resource
effects where applicable; the literal transformation; output and next consumer;
and owning project or framework seam. The admission criterion is complete
active-obligation and live-edge coverage, conservation of every required
dimension, and zero unmapped executable surface. A missing obligation or edge
is underbuilding. An unauthorized aggregation is semantic loss even when every
edge remains reachable. A construct that maps to no current
owner-to-consumer edge, or whose removal or contraction leaves the frozen
evidence and ownership unchanged, is overbuilding. Tests may witness an edge but
cannot create one.

When the slice selects scientific or data admission, architecture, public
runtime surface, or another load-bearing scope boundary, seeing the proposed
shape can anchor the reviewer's effective requirement. The review therefore has
two stages within the same gate. First, the reviewer receives the complete raw
request, accepted decisions, corrections, upstream owners, unmodified producer,
real terminal consumer, and execution-established facts—but not the
implementation plan, target implementation, tests, fixtures, prior review
rationale, or the author's derived categories—and independently reconstructs
the active-obligation map and bounded consumer-transition map above, including a
realistic underbuild and overbuild. The reviewer may not receive an
author-selected “relevant” request subset. Only then does the reviewer receive
the withheld material and compare it with that result. A reviewer who saw the
target before completing the first stage cannot supply this evidence; use
another fresh reviewer. A mechanical transformation whose boundary is already
fixed by its caller does not require blind staging, but its reviewer still
reconstructs that boundary independently.

Give the fresh reviewer the source trace and independently derived contract, the
complete repository context, the exact resulting file and hash, exact diff,
tests, and verbatim executed evidence. Do not give an author-written rationale
as a substitute for any of them. The reviewer reconstructs the current path
independently and checks the artifact against the already fixed outcome. It may
expose a contract-reality collision, but it may not narrow or broaden the
requested result.

For a slice-completion claim, the candidate must already have passed its outcome
and preservation evidence, reachability trace, and counterfactual removal
search. An intermediate file version instead preserves an expected failing
observation and must be the minimum intelligible step toward the already frozen
consumer-visible outcome. The reviewer checks those claims rather than
accepting their labels. A retained departure from the shortest literal path
needs a current producer, consumer, invariant, and discriminating observation.
The reviewer remains read-only. Missing independence, context, or
discriminating evidence yields `HOLD`.

### Review mandate

The reviewer answers four questions in this order:

1. **Boundary fidelity.** Does the frozen slice still represent the verbatim
   request, named owners, real caller, and terminal consumer? Does the change
   reach that observable without silently narrowing or broadening it?
   Scientific claims are checked against [`MONOGRAPH.md`](MONOGRAPH.md), never
   against implementation artifacts. An intermediate result cannot close the
   requested increment unless the request or an owning authority makes that
   result independently useful.
2. **Discriminating proof.** For a completed slice, did the unchanged evidence
   reject the named wrong behavior, accept the resulting behavior, preserve
   every previously admitted observation, dynamically reach the retained
   surface, and survive a genuine removal and contraction search? For an
   intermediate version, does the expected failure reach the intended boundary
   and make the next owner-level step decisive? A green producer-owned test or
   an unexecuted simplification argument is insufficient.
3. **Engineering integrity.** Independently of whether the code works, check
   that:
   every retained check records a provenance — owner-prescribed with its owning
   section cited, or execution-derived with installed source or executed output
   cited; additions have current callers; scientific facts remain owned by the
   monograph; real caller choices come from callers while fixed entry-point
   purpose does not become configuration; and structural findings are repaired
   at their generative owner.
4. **Lenses and gate verdict.** Apply each relevant lens and issue `ADMIT` only
   when the exact file version is
   structurally coherent in the cumulative system and every finding is repaired.
   Otherwise issue `HOLD`. `ADMIT` permits the next mutation; it does not certify
   a broader unrun claim. `HOLD` permits only the named minimum repair, whose
   resulting file version immediately crosses the gate again.

Findings name the violated invariant, evidence, reachable consequence, root
cause, and testable owner-level repair. Each finding includes either a concrete
producer-to-consumer trace or a counterexample that would distinguish the
proposed repair. Hypothetical extensibility, preference, and "could be cleaner"
are not findings; a clean verdict is valid and is recorded as `CLEAN`.

Use one focused fresh-context review, not an open-ended conversation that
gradually invents new targets. If the verdict is `HOLD`, the named repair
produces a new file hash and receives a new review by a different fresh
reviewer. That reviewer freezes its own consumer-transition map before seeing
the prior `HOLD`, repair rationale, resulting file, or tests; it receives them
only for the second-stage comparison.

Every supplied review item is dispositioned under
[card rule 9](../AGENTS.md#the-card), which owns what each label means and what
closing one requires. A repeated
structural class returns the work to representation and ownership rather than
prompting serial local patches.

A documentation-only set receives one integrated authority, redundancy, link,
and staleness review after its individual document verdicts.

### Cumulative system review

Per-change review is scoped to the changed transition, and that is what makes it
blind to accumulation: every individual change is defensible, so every review
passes while the whole degrades. The predecessor's undoing was not any one of its
changes.

At every executable file gate, the reviewer starts from the complete active
repository, independently derives the claim's
[`active executable system`](DESIGN.md#1-boundary-and-dependency-direction), and
reconstructs how the changed file participates in the **entire current path**
from entry point through admitted inputs, scientific state, the framework edge,
publication, any claimed continuation, and evidence. Repository-wide search
detects omissions; repository colocation does not broaden the frozen claim. This
is a review of the cumulative causal system, not merely the latest diff.

At meaningful integration points—after a subsystem first executes, before it
broadens, and before a research-readiness claim—the same review deepens into a
complete one-pass reconstruction of the subsystem and its interfaces. This is
part of the existing gate, not a second gate.

Within that system, the surface includes every source file, test, script,
configuration surface, dependency, schema, fixture, and generated artifact.
Each must have a current caller, invariant, or evidence purpose. Excluding a
colocated executable requires a producer-to-consumer trace showing an
independently consumed terminal and no project-owned causal or evidence edge to
the claim; a directory or “auxiliary” label proves nothing. Surface in a
completed slice must also have survived that slice's counterfactual removal and
contraction search; an intermediate version must be the named minimum step that
preserves decisive failing evidence. Anything else is an unearned construct and
is removed; “future use,” independent testability, and being outside the
reviewed diff do not dispose of it. The review creates no standing source
inventory. The gate count is not an architectural input: it sequences ownership
boundaries already required by the system, and neither combining owners nor
inventing a seam can be justified by making review more convenient.

The question is not whether each construct was individually justified. It is
whether the whole can still be explained in one pass by someone who was not
there. Where the reviewer cannot reconstruct it — cannot say who owns a fact,
which clock governs a transition, where a value is admitted, or why a branch
exists — that is the finding, whether or not it resembles anything in
[`FAILURE_MODEL.md`](FAILURE_MODEL.md). This is the check that reaches a new
symptom without extending a catalogue, because incomprehension is the shared
downstream consequence of the generative roots.

The review reports, against the previous meaningful integration point, what was
added, what was removed, which owners and clocks now exist, and what it could
not follow. A net addition with nothing removed is not a defect by itself, but
it should remain visible. Create no new standing inventory solely to record the
review.

After clustering findings, close the reconstructed causal system itself. For
every independently consumed terminal and material transition, name the next
consumer's observable and a realistic wrong transition. In the working review
record, map it to independent evidence that actually distinguishes those
outcomes while conserving every dimension the consumer uses, an explicit
residual or `NOT RUN` boundary, or an owner-level finding supported by a
counterexample. A producer label, comment, warning, local guard, successful
parse, file or line count, and compact root label cannot make a path clean. A
root subsumes another consequence only when both have the same earliest repair
owner and that repair would make the consequence unreachable. An unmapped
terminal or transition yields `HOLD`.
