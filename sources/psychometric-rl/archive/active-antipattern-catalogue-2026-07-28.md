# Anti-pattern catalogue

> Retired from the active authority set on 2026-07-28. Preserved as historical
> evidence; [`docs/FAILURE_MODEL.md`](../docs/FAILURE_MODEL.md) owns the active
> structural root-cause model. The body below preserves the former active text:
> its ownership and procedure statements are non-operative, and its relative
> links record its former `docs/` location rather than current navigation.

This catalogue owns the durable failure classes found while reviewing
superseded psychometric-RL implementations: each historical shape, why it
failed, and the evidence-bound implication recorded as “What it teaches.” It is
negative evidence, not a backlog, method authority, executable procedure, or
source of cross-class policy. Each implication is a generalization from one
project's experience—reason from it, do not apply it mechanically. Only
[`AGENTS.md` § The card](../AGENTS.md#the-card) binds. Dated examples remain in
[`archive/`](../archive/). Current implementation steps are owned by
[`coding_protocol.md`](coding_protocol.md); the historical countermeasures here
intentionally avoid library versions and machine assumptions that will go stale.
Cross-class durable lessons and audit consequences are owned by
[`REVIEW.md`](REVIEW.md#durable-lessons-from-superseded-implementations).

Every integrated executable or research slice dispositions every numbered entry
below under [`AGENTS.md` card rule 9](../AGENTS.md#the-card), which owns what
each label means and what closing one requires, grouping non-applicable entries
only under a concrete blast-radius reason. The disposition is exhaustive because
the author's judgement of what a change can reach is exactly what a historical
failure class exists to check. This catalogue supplies the evidence for closure
axis 11 in [`REVIEW.md`](REVIEW.md#the-twelve-closure-axes).

## 1. Feature accretion before core efficacy

**Shape:** baselines, weighting, curricula, replay, multidimensional models,
embedding features, collapse controls, diagnostics, and several estimators land
before the smallest scientific claim works end to end.

**Why it fails:** every added mechanism multiplies lifecycle and experimental
interactions. When results disappoint, the implementation cannot attribute the
failure to method, integration, or interference.

**What it teaches:** complete and validate one vertical research phase before implementing
the next. Deferred equations may remain in the monograph without creating
runtime hooks or flags.

## 2. Peer-mesh state ownership

**Shape:** trainer, callback, sampler, reward wrapper, estimator, and checkpoint
helper hold references to one another and mutate shared state through private
attributes or setters.

**Why it fails:** legal call order exists only in prose. Restore, reset, and
error paths update different subsets, and no component can state the complete
transition invariant.

**What it teaches:** each mutable scientific fact and transition has one current owner and
one mutation path. Other components receive only the values they need. An
aggregate or orchestrator is earned only when the executing path already has
state that requires coordinated ownership.

## 3. Split construction and late cross-wiring

**Shape:** objects are constructed in a temporarily invalid state because a
framework requires callbacks or reward functions before the owning runtime
exists; later calls attach missing references.

**Why it fails:** initialization order becomes an undocumented protocol and
tests often exercise a different assembly path than real runs.

**What it teaches:** contain framework-forced construction at its earliest current owner
and do not expose an invalid intermediate object. The executing caller, not a
future architecture, determines the construction shape.

## 4. God orchestrators and callback applications

**Shape:** a training entry point or callback performs configuration resolution,
dataset validation, estimation, distributed synchronization, diagnostics,
checkpointing, and framework adaptation.

**Why it fails:** large branch-heavy functions conceal temporal coupling and
make narrow tests impossible. Callbacks become a second application lifecycle
rather than passive framework notifications.

**What it teaches:** entry points assemble and start the live path; state owners mutate
their state; computational kernels compute. A callback has only the current
effect or observation its caller requires.

## 5. Scattered private-framework coupling

**Shape:** several components override or reach into private generation, loss,
buffer, and save hooks.

**Why it fails:** correctness depends on undocumented ordering across multiple
library internals. An upgrade can preserve signatures while changing row order,
normalization, or checkpoint timing.

**What it teaches:** the current framework boundary owns only the non-public assumptions
the executing path actually uses and tests them against the implementation
actually installed in the environment the run uses.

## 6. Configuration as an implicit programming language

**Shape:** many booleans and optional fields select estimator families,
fallbacks, caches, samplers, diagnostics, and alternate equations.

**Why it fails:** the reachable state space is far larger than the tested one.
Some settings are inert, some require hidden companions, and the executed method
cannot be inferred reliably from the saved configuration.

**What it teaches:** expose only the caller-supplied choices used by supported runs. One
current owner consumes each choice once; downstream code does not reconstruct
activation, and rejection covers only combinations the live owner can identify
as unsupported.

## 7. Speculative abstractions

**Shape:** registries, strategy hierarchies, compatibility layers, and generic
stores are built for hypothetical backends or future mechanisms.

**Why it fails:** the abstraction encodes guesses rather than shared invariants,
adding indirection without reducing current complexity.

**What it teaches:** the first implementation is concrete. A second real consumer earns a
shared seam only after duplicated invariants are visible.

## 8. Primitive-typed domain state

**Shape:** item identity, missing evidence, invalid reward, disabled behavior,
failed update, and empty data are represented by integers, tensors, booleans,
or `None` without a single meaning.

**Why it fails:** callers reconstruct semantics differently and success-shaped
values leak into estimators and metrics.

**What it teaches:** represent each boundary value with one meaning. Introduce a distinct
representation only when a current producer can emit alternatives that a
current consumer must distinguish.

## 9. Implicit time and incidental ordering

**Shape:** current step, generation count, proposal vintage, sampler cursor,
replay age, and callback cadence are treated as one clock. Correctness depends on
which hook happens to run first.

**Why it fails:** gradient accumulation, prefetch, retries, and resume reorder
events without violating the framework API.

**What it teaches:** model distinct clocks explicitly. Use read/optimize/commit transitions
and persist every clock that affects continuation.

## 10. Stateful sampling hidden behind a generic data loader

**Shape:** drawing an item mutates curriculum statistics or proposal state while
the framework may prefetch, recreate iterators, shard, or fast-forward batches.

**Why it fails:** proposal provenance no longer matches the actual draw, and
resume can double-advance state or redraw under a newer model.

**What it teaches:** the proposal owner preserves the identity and probability of each
actual draw through the current adapter boundary. Exercise only the prefetch,
sharding, grouping, and resume behavior the executing path uses.

## 11. Approximate resume presented as recovery

**Shape:** the code knows that framework buffers or sampler mutations are not
checkpointed but offers warn-and-continue or silent modes.

**Why it fails:** the continued run is a different stochastic experiment while
appearing to share one identity.

**What it teaches:** save at an exact boundary or reject resume. Exploratory approximate
continuation, if ever needed, produces a new run identity and cannot enter
confirmatory evidence.

## 12. Fragmented checkpoint ownership

**Shape:** policy state, measurement state, callback counters, sampler state,
and rank-local stores are written by different hooks with barriers but no single
publication transaction.

**Why it fails:** a directory can look valid while holding artifacts from
different logical times or missing one rank's state.

**What it teaches:** one published recovery identity covers every observed component
needed for the exact next transition. Validate the complete unit before
publication or restore, and expose only complete units to readers and
retention. A particular manifest format is not presumed.

## 13. Silent scientific fallbacks

**Shape:** degenerate importance weights become uniform, failed fits retain stale
parameters, invalid probability mass is renormalized, or unavailable evidence
is logged as zero.

**Why it fails:** the run silently changes estimator or state freshness while
remaining apparently successful.

**What it teaches:** distinguish a mathematically declared fallback from invalid state
only when the current producer and consumer require different behavior. Invalid
state follows its natural or owned failure and cannot publish success.

## 14. Defensive scaffolding instead of invariant repair

**Shape:** the same condition is checked at many consumers; special cases,
clamps, optional branches, capability probes, nested type checks, and warning
flags accumulate around a weak boundary. The code becomes verbose because each
consumer reconstructs which mode or lifecycle state it received.

**Why it fails:** guards interact, obscure the valid path, and preserve the root
cause. Some defenses eventually contradict one another.

**What it teaches:** establish the invariant once at the earliest live trust boundary and
delete downstream reconstruction. Keep only checks required by a genuine
external or numerical boundary; the representation is earned by the ambiguity
the current path must remove.

## 15. Non-transactional or success-shaped numerical recovery

**Shape:** an optimizer skips non-finite iterations, partially rolls back
parameters but not optimizer state, or returns the previous estimate without
making the failed update visible.

**Why it fails:** state may be internally inconsistent and failure rate becomes
invisible selection on the produced results.

**What it teaches:** fitting publication is transactional. Publish only a valid candidate;
otherwise preserve the natural or owned failure required by the current
consumer. Never convert numerical failure into ordinary convergence.

## 16. Rank-local gates before collectives

**Shape:** optional data, local buffer size, logging cadence, or failure status
causes only some ranks to enter a collective.

**Why it fails:** the job hangs or, worse, ranks publish different estimator
state before gradients are averaged.

**What it teaches:** make the collective decision rank-compatible and preserve the declared
statistical unit, including when a participant has no local evidence. Do not
invent a neutral payload unless the actual computation defines one.

## 17. Policy-layout assumptions in measurement code

**Shape:** measurement or diagnostics iterate policy parameters, assume one
device, or call an embedding layer as though it were unsharded.

**Why it fails:** a method that works on one GPU breaks under distributed dense
training even though the measurement state itself is small.

**What it teaches:** policy layout belongs to the current framework boundary. Measurement
consumes only the outputs it needs and remains independent of parameter
placement.

## 18. Hot-path observability

**Shape:** logging computes model-wide diagnostics, moves tensors to the host,
or performs collectives at generation or token cadence.

**Why it fails:** measurement overhead changes the experiment and can create
new synchronization failure modes.

**What it teaches:** collect only the data, transfers, and synchronization the current
metric requires at an owned observation boundary. Measure the overhead.

## 19. Test mass without test architecture

**Shape:** a very large test module concentrates on the newest complex feature,
or file review is postponed until a multi-file slice appears green, while core
equations, state transitions, recovery, and distributed behavior are covered by
scripts or not at all.

**Why it fails:** line count creates a false sense of assurance and discourages
focused execution. Failures are hard to localize to contracts.

**What it teaches:** keep tests independently runnable at each current contract boundary
and give every load-bearing invariant discriminating evidence. Close the
smallest executable slice before adding another production owner, then review
the integration separately.

## 20. Analysis scripts becoming alternate implementations

**Shape:** experiment scripts duplicate estimators, parsing, weighting, or
configuration logic and gradually diverge from training code.

**Why it fails:** offline validation may prove a different implementation than
the one used in the run.

**What it teaches:** shared scientific logic lives in tested library code. Scripts consume
their caller-supplied run choices, call that logic, and emit immutable evidence;
they do not become another algorithm owner.

## 21. Metrics coupled to behavior

**Shape:** diagnostic objects are read through training internals, logging
callbacks influence state, or thresholds quietly activate fallbacks.

**Why it fails:** observing the run changes it, and experiments cannot separate
the mechanism from its monitoring system.

**What it teaches:** metrics consume committed observations and do not own training
behavior. If a diagnostic changes behavior, it is an active mechanism with its
own current owner and tests, not a passive metric.

## 22. Duplicated semantic authority

**Shape:** raw configuration, typed configuration, a run plan, phase policy,
object-presence checks, and local convenience properties each answer the same
question about which method is active.

**Why it fails:** even if defaults are shared, predicates drift as mechanisms
change. Startup may choose one trainer while a deep consumer activates another
path, and checkpoint requirements can disagree with runtime behavior.

**What it teaches:** one current owner decides each scenario fact and one current owner
decides each transition fact. Consumers receive those decisions directly and
never reconstruct them from raw fields or optional objects. No particular plan
or controller representation is presumed.

## 23. Hidden inter-phase batch side channels

**Shape:** sampling metadata is temporarily stashed on a reward wrapper;
generation stores a “last call” object; forward-pass tensors are cached on a
trainer for a later loss hook; replay state waits in another mutable field.

**Why it fails:** correctness assumes exactly one in-flight batch and a specific
hook order. Gradient accumulation, retries, evaluation, nested generation, or a
framework upgrade can pair metadata with the wrong rows.

**What it teaches:** every row-dependent value travels with stable row identity through the
current shuffle, split, and loss path. The concrete carrier is chosen only after
the executing boundary is observed; singleton “last” fields do not own
in-flight scientific state.

## 24. Callback registration order as a state machine

**Shape:** one callback must run first to refresh state, another mutates a shared
log mapping, later callbacks act as sinks, and save ownership changes depending
on which trainer was bound.

**Why it fails:** the real lifecycle is encoded in list order and framework
dispatch rather than in a reviewable transition. Adding an observer can change
method behavior.

**What it teaches:** load-bearing order belongs to the owner of the explicit transition.
Callbacks perform only their current effect or observe committed state; their
registration order is not a hidden lifecycle.

## 25. Mixed consistency models without publication boundaries

**Shape:** some state is reconstructed identically on every rank, some is fit on
one rank and broadcast, some is kept rank-local, and some is replicated by
gathering full rows. The choices emerge component by component.

**Why it fails:** every transition needs bespoke synchronization and recovery,
and cross-rank identity becomes a distributed web of special cases.

**What it teaches:** the observed producer and consumer determine each active state's
consistency and publication model. One owner publishes it; components cannot
invent independent replication, reduction, or coordination protocols.

## 26. A broad public surface that implies unsupported stability

**Shape:** most internal models, estimators, callbacks, helpers, and alternate
strategies are re-exported as public API.

**Why it fails:** callers bypass the intended assembly path, invalid partial
configurations become de facto supported, and refactoring internal ownership
requires compatibility scaffolding.

**What it teaches:** expose only symbols used by a current external consumer. Keep
lifecycle and convenience components private until an independent consumer
establishes a public contract.

## 27. Prose carrying invariants the interface does not

**Shape:** long comments explain required construction order, which callback is
the sole writer in each mode, when a cache must be cleared, and why a private
field is temporarily safe.

**Why it fails:** the explanation may be correct, but neither types nor ownership
prevent a caller from violating it. Maintenance requires rereading a distributed
narrative across files.

**What it teaches:** retain comments that explain rationale, but enforce executable
lifecycle rules through the current owner, observable transitions, and tests.
Introduce a type only when the live boundary needs it. If prose is needed to
make tangled control flow seem safe, simplify the control flow first.

## 28. Stateful fitters and parameter-bag models

**Shape:** the response model exposes raw tensors but not its dimensional and
prediction contracts; estimator objects own fitted state, optimizer settings,
freshness flags, uncertainty variants, and sometimes evidence buffers.

**Why it fails:** shape dispatch leaks across the codebase, alternate estimators
grow nominally identical but semantically different interfaces, and it becomes
unclear whether the run state lives in the model, fitter, or buffer.

**What it teaches:** parameterization, shape, fitted state, and evidence each have one
current owner. Fitting consumes an immutable input and returns a candidate
without retaining a second authoritative parameter bag; concrete owner and
result types are introduced only when the live path needs them.

## 29. Full-row distributed replication for reducible evidence

**Shape:** every rank pads and gathers several variable-length response tensors,
then reconstructs identical full buffers on all ranks.

**Why it fails:** transient memory scales with rank count and the largest rank,
multiple correlated payloads can become inconsistent, and an OOM manifests as a
collective hang.

**What it teaches:** communicate the smallest evidence sufficient for the declared
statistical unit. Move raw rows only when a current consumer needs them and the
executing path has an explicit memory budget.

## 30. Stale diagnostics and absent failure telemetry

**Shape:** a diagnostic fails but its previous result remains cached and is
logged again; a numerical rollback emits a warning but no durable counter;
missing series are interpreted as healthy zeros.

**Why it fails:** a degrading long run appears stable, and failed updates are
silently selected out of the result history.

**What it teaches:** invalidate a failed diagnostic snapshot and record the failure and
empty-evidence behavior required by its current consumers. Do not manufacture a
new status type or durable counter without such a consumer.

## 31. Symptom-first cleanup

**Shape:** reviews enumerate truthiness checks, optional branches, long methods,
and duplicated guards, then fix them one by one while leaving ownership and
dependency boundaries intact.

**Why it fails:** the same symptoms return with the next feature, and the cleanup
can add more wrappers than it removes.

**What it teaches:** audit roots in leverage order: authority and scientific boundary,
state owner, construction, external boundary, publication and persistence,
then mechanical residue. A local guard is the final step, not the starting
point.

## 32. Multiple lineage authorities

**Shape:** calibration, cold start, training, evaluation, and resume independently
derive item order, choose among files, or fingerprint different projections of
the data.

**Why it fails:** the same identifier can index different content or parameter
positions across phases while each local check passes.

**What it teaches:** one ingress owner establishes the identity, content lineage, ordering,
and partitions the current path needs. Downstream phases preserve that authority
and do not independently re-derive it.

## 33. Defensive support for scientifically inert modes

**Shape:** configurations that cannot activate a mechanism are allowed because
deep code can fall back safely—for example, a required update cadence is
disabled, a warmup outlasts the run, or a targeting ratio makes the mechanism
unreachable.

**Why it fails:** compute is spent on a run whose label and executed method
disagree.

**What it teaches:** the current activation owner rejects a run that claims an unreachable
mechanism. A deliberate inactive comparison is explicit; an accidentally inert
mechanism is a construction error.

## 34. Artifact existence mistaken for scientific admissibility

**Shape:** a fitter reports non-convergence or loses required diagnostics, but
the pipeline still writes the same checkpoint type consumed by training.
Serialization success becomes the effective validity gate.

**Why it fails:** a long run can be built on an unidentified or invalid
measurement model while every file and loader appears healthy.

**What it teaches:** creation and admission are separate. Only the independent admission
owner can publish the result accepted by the next research consumer; failed
convergence or missing required evidence cannot produce an accepted artifact.

## 35. Required test skips counted as green

**Shape:** a custom harness records “GPU unavailable,” “dependency missing,” or
“DDP unavailable,” returns without an assertion, and reports the enclosing
check as PASS.

**Why it fails:** the most failure-prone production path disappears from the
run while the headline remains green.

**What it teaches:** declare required and out-of-scope scenarios before execution. Missing,
skipped, or deselected required scenarios fail verification; optional scenarios
remain explicitly outside the claim rather than disappearing from the report.

## 36. Self-certifying evidence and green-by-construction repairs

**Shape:** the implementation, oracle, validator, fixtures, and acceptance
criteria are developed together until they agree. A genuine failure is converted
to a default, guard, warning, narrower assertion, or setup-only test, so the
headline becomes green without establishing the original invariant.

**Why it fails:** every component can be internally consistent while sharing the
same mistake. The verification path rewards making failure unobservable instead
of making the claimed behavior true, and repeated patches accumulate around the
real owner.

**What it teaches:** freeze and run discriminating red evidence before the repair, derive
the oracle independently, keep the acceptance command fixed, and execute a named
wrong implementation or bypass. If the evidence was already green, stays green
under the wrong behavior, or cannot reach the live boundary, it is inadmissible;
report `FAIL` or `NOT RUN` and return to the owning contract or representation.

## 37. Framework-shadowing auxiliary control plane

**Shape:** before the selected native trainer completes one real update, the
project adds trainer hooks, controller clocks, typed lifecycle records,
checkpoint manifests, source validators, or portability interfaces intended to
surround the future method.

**Why it fails:** the project starts reconstructing batching, optimizer success,
save timing, recovery, and distributed behavior already owned by the framework.
The auxiliary layer gains self-generated callers and tests while the scientific
coefficient remains absent, so a green control plane can conceal a nonexistent
or different learning transition. Copying the framework's broad branching and
capability checks into the narrow adapter makes that shadow path unreadable as
well as scientifically ambiguous.

**What it teaches:** first run the unmodified native entry point through generation,
verification, update, save, load, and continuation. Add one project-owned
scientific value and one demonstrated missing seam at a time. The native trainer
continues to own its transition; generic portability and project recovery
machinery activate only after concrete executions establish their boundaries.
At the adapter edge, preserve native conventions for the one selected path
rather than reproducing the framework's unsupported mode matrix.

## 38. Error-driven defensive accretion

**Shape:** an unfamiliar exception or failing check immediately produces a
type check, catch-and-translate block, fallback, wrapper, custom outcome, or
retry. A test written around that response passes and the file is called
closed. Later failures add adjacent protections even though the original
producer could not emit the guarded state in a supported run or the dependency
already failed loudly.

**Why it fails:** the error proves only that the observed path failed, not that
the chosen support construct is necessary. Reactive tests establish what the
new branch does while leaving its current consumer, natural dependency
behavior, root cause, and deletion result unproved. Individually plausible
repairs then recreate the predecessor's guard forest across otherwise green
passes, and a closure verdict detached from the exact file content hides the
accretion.

**What it teaches:** preserve and classify the original failure before editing. Trace the
live caller, producer, consumers, natural failure behavior, and competing
root-cause hypotheses to the earliest invariant owner. Keep support code only
when an actual producer reaches it in a supported scenario, a named production
consumer needs the distinction, deletion violates the active contract, and
unchanged focused evidence rejects a realistic bypass. Any later edit or
changed assumption revokes the file verdict; repeated guard-oriented repairs
require an ownership or representation correction, not another local branch.

## Positive patterns worth retaining

The predecessor also demonstrated several practices that generalize:

- stable identity and content lineage, with a fingerprint only when a current
  consumer verifies it;
- validation of the observed recovery representation before live mutation;
- explicit distributed publication with rank-compatible order;
- reductions that preserve the declared statistical unit;
- transactional publication of project-owned scientific fits;
- distinct failure meanings only where current producers and consumers need
  them; and
- execution of concrete framework behavior rather than trust in surface names.

Retain these invariants in simpler owners. Do not retain the surrounding feature
mesh merely because a local implementation is careful.
