---
name: orchestrate-closed-loop-work
description: Preserve and advance the complete user terminal across complex, interrupted, delegated, or multi-session work without confusing discovery, admission, integration, and completion. Use when Codex is asked to coordinate subagents or parallel work, resume after compaction or handoff, recover from recurring local-progress/global-failure cycles, make orchestration lessons durable, replay a protocol against historical failures, or apply, preserve, verify, or release a scoped user pause or authorization hold, including for non-code or read-only work. Pair it with engineer-closed-loop-changes for executable implementation, repair, refactor, or engineering re-entry.
---

# Orchestrate Closed-Loop Work

Keep the user's requested result sovereign. Orchestration succeeds only when the
real consumer receives that result; a plan, handoff, review, protocol artifact,
or collection of worker outputs is not the product.

Read repository instructions and owning authorities before selecting work,
agents, files, commands, or durable artifact locations. Let those authorities
override this skill wherever they own a stricter transition.

## Keep one authoritative work thread

Keep raw product-goal statements and ordered user decisions immutable as
provenance. Derive one current authoritative product-goal terminal by applying
explicit corrections and supersessions, including an explicit goal replacement;
ordinary task-cursor movement or a narrower current slice does not replace an
unchanged product goal. Publish exactly one current, compact continuity record in
the conversation or in an existing task-state owner when authority explicitly
supplies one. Treat it as a provenance-bearing view of source-owned facts, never
as a second owner of scientific meaning, product state, authorization, or
progress. Give each successor its own identity, its predecessor's identity, and
issuing provenance; make it the sole current publication instead of rewriting
prior state.

Preserve at least:

- the complete raw terminal and consumer-visible success observables;
- ordered user decisions, corrections, supersessions, and unresolved owner
  collisions;
- every active user hold, its exact scope and provenance, and any valid release;
- current authorization and the exact action it covers;
- the current producer-to-consumer edge and the dimensions it must conserve;
- frozen independent evidence, realistic underbuild and overbuild, and prior
  admitted evidence;
- exact versions, commands and literal outcomes, failures, side effects,
  workers, and external publications;
- every unfinished obligation and its named later terminal; and
- the exact stopped state, blocker, next legal transition, and why it is next.

Bind facts to their owners or raw evidence instead of restating their contracts.
Do not resume from the latest cursor, plan, test, file, or worker summary alone.
A status question is an observation, never an implicit stop, replacement, or
permission to abandon the active terminal. Answer it immediately—normally in
commentary while work remains active—with the verified state, then reapply the
newest user deltas and continue unless the user explicitly pauses or replaces
the work, the terminal is complete, or a real blocker prevents the next legal
transition. A final response must name any still-active objective and stopped
edge; it must not silently convert them into completion.

On re-entry, prove which successor is current from its identity, predecessor
lineage, and issuing provenance, and match its terminal to the resolved current
product-goal terminal. Return `HOLD_CONTEXT` when the sole current publication cannot be
proved. Then verify identities, diffs, side effects, workers, holds, corrections,
and cited evidence against reality. After an interruption or failed tool report,
reacquire worker status, exact hashes, complete diff, processes, side effects,
and the literal tool outcome; never infer no mutation from interruption or
failure. Apply later user messages only as ordered deltas. Return
`HOLD_CONTEXT` when a load-bearing field is missing, inconsistent, or
unverifiable; never fill the gap from likely intent or implementation shape.

Do not create a repository diary, checklist, inventory, status database,
validator, or workflow directory solely to operate this skill. Persistence
follows the authority that owns the durable fact.

## Preserve holds and authorization

Treat an explicit user pause as an authorization hold over its exact causal
edge, phases, and capabilities. Record the literal instruction and provenance.
Apply the hold before selecting work, immediately before dispatch or action,
after any interruption, and on re-entry. In-scope read-only tracing, planning,
review, validation, preparation, and execution are held unless the user scoped
them out. Outside-scope status and protocol work may proceed but may not prepare
or reroute the held edge.

Release only the matching scope when either:

- the user explicitly releases it, with that statement preserved; or
- the user declared an objective release condition before the hold and an
  independent source now verifies it literally.

Never invent a release condition after the fact. Skill or protocol success,
replay success, `PASS`, `ADMIT`, a green test, plan order, goal continuation, or
orchestrator confidence cannot release a hold. A valid release restores only
eligibility for ordinary permission, evidence, mutation, and admission gates.
Use `HOLD_PERMISSION` for a verified active matching hold and `HOLD_CONTEXT` for
unverifiable hold or release state.

Keep three facts separate: a worker's granted capability, the user's
authorization and holds, and a finding's global next legal transition. The
orchestrator determines that transition from the user's scoped decisions; a
worker reports its own action limit (including no mutation) and observations,
but must not turn an otherwise authorized repair into `HOLD_PERMISSION` merely
because its handoff is read-only. Omission still grants the worker nothing,
while genuinely absent user authorization or a verified matching hold remains
`HOLD_PERMISSION`.

Match a hold or release by its exact terminal or causal edge and recorded
provenance, never lexical overlap such as “implementation”, “mutation”, a
repository, or a file. Later explicit authorization for a distinct disposable
predecessor protocol replay permits that replay without releasing a held product
edge; replay success cannot release that product hold.

## Work directly unless a handoff earns itself

Prefer direct work. Delegate only when the current causal transition needs an
independently consumable result and at least one of these benefits exceeds the
handoff cost:

- independence is required for admission or to avoid author-shaped evidence;
- disjoint read-only work has material latency benefit; or
- genuinely incompatible, load-bearing causal hypotheses need blind
  discrimination.

Use the fewest agents that preserve those benefits. Do not create a standing
monitor, swarm, meta-agent, automatic pre-dispatch checker, or role ceremony.
Do not delegate merely because tools allow it or the task is large. Preserve a
non-author reviewer whenever an applicable authority requires one. Keep one
active author or reviewer per causal transition; add a concurrent worker only
for a genuine disjoint independence benefit.

For a genuine hypothesis portfolio, give a small number of read-only workers
the same raw terminal and evidence boundary without the favored route or one
another's proposals. Require each to return a concrete discriminator, literal
result, or exact blocker before synthesis. Never use a portfolio for mutation.

When cognitive independence matters, sanitize dispatch material before blind
handoff: owner pages can embed proposals, tests, or expected outcomes. Provide
the raw terminal and evidence boundary without that contaminating material;
also grant an admissible discovery capability rather than a filename allowlist:
the worker may obtain controlled expansion to the raw owner, caller, producer,
consumer, and dependency sources needed to reconstruct the causal edge. That
capability must not retrieve explicitly excluded implementation-shaped material.
Do not grant a broad repository or workspace search across mixed raw, proposal,
test, review, or rationale surfaces; that is exposure, not discovery. When a
needed source is mixed, the orchestrator supplies an admissible raw extract or
performs the expansion outside the blind handoff.
exposure returns `HOLD_CONTEXT` and requires a fresh context. Telling an exposed
worker to ignore it does not restore blindness. Exclude shared lifecycle and
result surfaces until terminal return. Let only the orchestrator check capacity
or lifecycle. This restriction does not apply to ordinary collaboration without
an independence claim and does not delay immediate status reporting.

## Derive each handoff from the current edge

Grant one bounded capability only after selecting the next legal transition.
Construct the handoff from that edge rather than choosing a reusable packet
type first. Include:

- the complete terminal, applicable corrections and holds, and one objective;
- the phase and exact capability granted;
- the selected worker identity and model, tier, or reasoning constraint when the
  user or owning authority makes any of them load-bearing, plus required
  reviewer non-authorship, uniqueness, or freshness;
- owning authorities and frozen consumer/evidence boundary;
- input and pre-state identities, mutable owner, and allowed targets;
- dependency authority, exact interpreter or execution environment, relevant
  installed-source identities, and required device or topology;
- whether writing, execution, publication, repair, or further delegation is
  permitted;
- allowed and forbidden side effects;
- stop conditions; and
- required literal observations, identities, diffs, commands, failures, side
  effects, unresolved facts, and load-bearing actor or reviewer identities on
  return.

Before any direct or delegated mutation of a durable workflow control or
continuity publication, bind its exact preimage to a recoverable source. A
verified version-control object qualifies; otherwise preserve and rehash the
exact bytes outside the mutable target at a non-disposable location whose
retention covers independent review and re-entry/recovery. Record its identity
and location. A hash and path alone, including `/tmp`, do not bind the bytes.
At review and re-entry, reverify that source; if it is absent, return
`HOLD_CONTEXT` rather than reconstructing it from the successor or reverse diff.

For delegated executable mutation, discovery and writing are separate grants.
First grant the selected author only a read-only author-closure pass. Before any
write, require it to return:

- the exact fact to change traced through every current reader, writer,
  persistence boundary, and admission consumer;
- the next one-file complete gateable end-state and the smallest real command
  that will execute that complete version; and
- any owner or boundary collision that prevents producing that version inside
  the allowed file.

This closure is neither mutation permission nor engineering evidence or
admission. Reconcile it against current sources and owner facts. If the complete
end-state does not fit the file boundary, return the collision without mutation.

Only after that reconciliation and preimage binding, issue a new explicit
mutation authorization. The discovery grant never carries forward. Bind the new
grant to the promised complete resulting file version; it may require multiple
hunks, but a partial intermediate is only in-flight, never a legal return, gate
candidate, or basis for a further patch. An interrupted or ambiguous mutation
uses the existing fencing and identity reacquisition above.

Apply this split only to delegated executable mutation. Read-only,
non-executable, and documentation handoffs retain the proportional closure their
own authority requires.

Render those fields explicitly in the task-specific handoff whenever omission
could change the legal transition. Do not rely on inherited conversation,
worker defaults, a repository path, or a familiar environment name to carry a
load-bearing constraint. If an exact environment or dependency boundary is not
recoverable, grant no execution or installed-source claim and return to the
continuity owner before dispatch.

Make handoff closure operationally executable: name the exact command, real
node or artifact, cwd and environment, preidentity, expected setup and subject
result, one-shot or failure rule, and mandatory closure observations separately
from optional depth. If the exact command is unavailable, ask or stop; do not
infer it. Declare and verify the side-effect boundary before invoking a command:
read-only describes effects, not command names, and partial clones or external
tools can lazily reach a network. Avoid unavailable-object queries and preserve
an unexpected attempt literally. When inline evidence has setup risk, have a
non-source author materialize one bounded disposable evidence artifact before
review; it cannot admit itself. Take the first decisive observation after
authority and identity checks and before broad review.

Before integrating a worker conclusion, reapply the ordered user corrections
and owner facts that govern its edge. Reject or reclassify a conclusion that
contradicts them even when the worker reports `READY`, `PASS`, or `ADMIT`; an
omitted correction makes the affected handoff evidence inadmissible rather than
authorizing a compensating guard or source change.

Let time, token, latency, or status pressure bound only the next operation;
never let it change the evidence state. Send one bounded receipt that states
the completed mandatory closure observations, exact still-running command,
open issue, and remaining work. Do not repeatedly nudge, spawn redundant
agents, or demand a verdict before mandatory observations finish; that creates
procedural `HOLD` without information. Once closure observations finish, stop
expansion and request the verdict. An evidence-incomplete `HOLD` without a
repair resumes with the same reviewer; use a fresh reviewer only after a
reviewer-prescribed mutation or loss of independence. Do not convert unfinished
tracing into `HOLD_CONTEXT`, `NOT RUN`, or completion. Before returning
`HOLD_CONTEXT` for a load-bearing fact, exhaust every authorized and available
owner, producer, consumer, and required probe material to that fact. If work
stops earlier, return an incomplete stopped trace that distinguishes what was
examined from what remains, names the exact available sources and probes still
unexamined, and makes that unfinished edge the next legal transition. Record an
execution inside that trace as `NOT RUN` only when it literally remains
unexecuted; never use that label as the disposition of unfinished tracing. Use
`HOLD_CONTEXT` only when exhaustive retrieval cannot establish the load-bearing
fact.

Omission grants no capability. A handoff becomes stale after a relevant user
correction, hold, authorization change, pre-state drift, owner collision, or
unreconciled side effect. Interrupt affected workers, wait for terminal status,
inspect targets, processes and effects read-only, classify the stopped state,
and issue a successor continuity record before resuming. Sending a message is
not evidence that a worker stopped. Every newly introduced evidence mechanism
must execute once. A subject-red result may stop later evidence, but handoff and
monitoring must expose reached and unreached partitions rather than imply a
complete run.

The orchestrator owns sequencing and integration. A worker owns only the
representation or investigation inside its boundary. A reviewer adversarially
verifies an exact claim and version; it does not originate meaning,
architecture, scope, repair representation, or the next increment.

## Keep transitions and claims distinct

Do not collapse these events:

1. discovery establishes a literal fact or rejects a hypothesis;
2. authorization permits one action;
3. a worker completes its granted capability;
4. independent admission accepts an exact version for a frozen claim;
5. real-consumer integration executes that exact version at the owned boundary;
6. terminal completion closes every active obligation.

A later event requires its own evidence. Worker completion cannot advance
orchestration state by itself. `ADMIT` permits continuation where authority says
so; it does not certify an unrun integration, scale, publication, or terminal.

Record product progress only when the real caller executes the exact admitted
identity and the real consumer receives the frozen observable. Bind the literal
command and result, exact identities actually loaded, independent oracle and
wrong-behavior result, preservation evidence, minimization result, and
non-producer admission. An externally named and versioned consumer may establish
the live path. Producer-shaped tests, serialization, finite output, review
labels, and a record that merely joins an admission to a different execution do
not establish progress. If this evidence did not change, report zero product
progress even when discovery advanced. Keep progress and removal claims scoped
to the frozen terminal and run; surface owned by another current run is neither
progress nor removable merely because this run leaves it inactive.

Keep exact evidence scoped to its demonstrated retrieval boundary. Before
promoting it to a portable, reproducible, external, or publication claim,
independently demonstrate that the named terminal can retrieve and consume it;
exact identity is necessary but insufficient. Evidence available only locally
remains valid local evidence or diagnostics.

## Invoke the engineering loop at its boundary

For executable implementation, repair, refactor, or engineering re-entry, use
`engineer-closed-loop-changes`. Supply the complete terminal, corrections,
holds, current causal edge, frozen evidence, exact pre-state, residuals, and
stop conditions. That skill remains the sole owner of causal reconstruction,
representation choice, implementation, failure investigation, minimization,
and per-file engineering review mechanics.

Do not rewrite an implementer's result silently or duplicate the engineering
loop in orchestration state. The engineering handoff owns authorized
real-consumer execution unless that capability is explicitly withheld. After it
returns, independently reconcile and adopt its exact execution evidence and
required verdicts at the frozen consumer boundary, then choose the next legal
transition. Execute there only when the handoff withheld execution; never rerun
a non-idempotent consumer merely to integrate its evidence.

## Close findings through their cause

Treat detection as the start of work. Qualify a finding by establishing, in
order:

1. the literal observation;
2. the observed producer-to-consumer path;
3. the violated owner-supplied invariant;
4. the reachable consumer consequence;
5. the generative causal mechanism;
6. the earliest owner capable of removing that mechanism; and
7. a counterexample or independent oracle that discriminates the repaired path.

An observation missing these fields is a hypothesis and creates no repair work.
A reviewer finding is not repair authority: before authorizing action, the
orchestrator independently traces its invariant to a pre-existing owner. Absence
from examples or tests is not owner exclusion; negative scope needs explicit
owner exclusion or a proved unreachable path. If the finding changes meaning or
scope, return an owner collision rather than implement it. After qualification,
obtain authority for the smallest owner-level repair. For an executable repair,
enter `engineer-closed-loop-changes`. Then require:

- the consumer-visible delta;
- preservation of admitted behavior;
- conservation of required identity, meaning, order, grouping, time,
  ownership, failure, topology, and resource dimensions;
- reachability of every retained construct;
- counterfactual deletion and contraction of removable surface;
- non-author admission bound to the exact version where required; and
- literal closure evidence plus a regression discriminator at the real
  consumer.

Detection, a label, task entry, issue disposition, `PASS`, `ADMIT`, green test,
serialization, or producer success never closes a finding. Follow the owning
authority's closure vocabulary. Without a stricter owner, close only after the
repair and full evidence chain above; otherwise keep the finding open, prove
its causal path unreachable, or record an explicitly authorized deferral and
the later terminal that will repair it.

## Group attempts by causal premise

Treat differently worded prompts, agents, files, wrappers, and datastores as one
attempt family when they share the same causal premise. Preserve the exact
blocker, evidence, and a mechanism that could falsify or remove it. A new agent
or representation does not reopen a disproven family. Reopen only when the
recorded mechanism changes; otherwise enter the applicable hold.

Remove a stale control only after its original premise has disappeared, no
active authority still requires it, and contraction preserves every supported
legal and illegal transition. Retain an authority-required control even when a
small validation corpus does not exercise it, and report that path as untested.

## Make recurring lessons durable

When recurrence shows a control failure, freeze dependent work and fence active
effects. Mine the bounded raw failures and relevant negative witnesses without
letting a draft protocol shape the evidence. Separate the stable causal
mechanism from occurrence-specific symptoms. Update the existing durable owner;
create a new owner only when none exists, the new responsibility is distinct,
and the user authorizes it.

If the durable owner needs permission to change, stop dependent work at
`HOLD_PERMISSION`. Do not defer persistence and continue when durability is the
user's predecessor safety condition.

Forward-test the proposed control with fresh contexts and raw decision-point
inputs that omit the later diagnosis, expected answer, and intended repair.
Require a different legal transition at the historical failure point, not a
restatement of the new rule. Challenge the control and neighboring protocol by
removal and contraction, then obtain independent exact-version admission. Keep
dependent product holds active until their own valid release; durable-learning
success never supplies it.

## Replay and validate without certifying the protocol

Keep three distinct scopes when the claim needs them:

- the **coverage corpus**, derived from the tested terminal's causal closure;
- the **closure sample**, whose selected subjects will actually traverse repair,
  admission, integration, and contraction; and
- the **withheld set**, which cannot influence control refinement and is later
  given to fresh actors with the frozen control identity.

Freeze the coverage corpus and withheld set before diagnosis. Freeze the
closure sample after blind qualification when causal strata are known, but
before any repair representation, expected result, or author rationale is
shown to its implementers or reviewers.

An exhaustive coverage claim does not authorize repairing every subject. A
representative closure claim does not establish corpus coverage. Select the
closure sample by distinct causal edges, owners, transitions, environments, and
failure consequences rather than by filenames or already named symptoms. Keep
the withheld set free of expected outcomes, diagnoses, proposed repairs, and
author rationale. If no withheld set is feasible, say that generalization is
untested.

Treat unseen provenance, not file visibility, as the boundary. Material from a
repository, session, historical corpus, generator, or author whose failures
informed the control is seen validation evidence even when particular files or
diagnoses were hidden during one pass. Claim unseen generalization only for an
independently sourced corpus or generation process that did not contribute to
the control, with that provenance frozen before inspection; otherwise name the
evidence diagnosis-hidden or seen.

Record each scope's identity at its freeze point. Cover raw historical decision
points, clean legal cases, realistic underbuilds, and realistic overbuilds. Keep
expected outcomes and later analysis hidden from the agent whose decision is
being tested.

Freeze owner-defined semantic or metamorphic classes and transformations, not an
example inventory. Require at least one independently derived class member or
neighbor from an actor who did not author the control. At meaningful post-ADMIT
integration, reconstruct the cumulative owner path. If a withheld maintained
reference exists, reveal it only then as a behavioral challenge, never code
authority. A local `ADMIT` may remain a narrow subclaim while cumulative
integration returns `HOLD` for underbuild.

For an exhaustive corpus claim:

- enumerate every in-scope item without turning that inventory into a product
  artifact;
- read textual items completely and report unreadable, binary, generated, or
  unexecuted material honestly;
- tie opaque artifacts to their producer, consumer, identity, and lifecycle
  rather than pretending line-by-line inspection applies;
- map every item to a reconstructed causal edge or a supported exclusion; and
  verify that the union of coverage matches the frozen corpus.

File coverage alone is not whole-system reconstruction. For every qualified
failure, test whether the workflow selects the earliest-owner repair, reaches
the real consumer, preserves prior behavior and semantic dimensions, contracts
unneeded surface, obtains required independent admission, and produces literal
closure evidence. A protocol that catches but cannot drive or honestly block
that loop has not handled the failure.

Give each closure subject a frozen claim and exit before work begins. Once that
claim has crossed its required repair, review, real-consumer integration, and
contraction boundaries, stop work on the subject. A newly discovered issue may
enter the coverage lifecycle, but it may expand the active repair only when it
shares the same earliest owner and its repair is required to make the frozen
subject claim true. Otherwise return it to orchestration for separate selection;
do not let a useful specimen silently replace the protocol-validation terminal.

Before the actor decides, independently record the complete identity of the
durable control it actually loaded. Attribute a replay result to that control
only when the loaded identity matches exactly; no load, failed load, or a stale
or wrong identity is a baseline, diagnostic, or `NOT RUN` even if the decision
is correct. Require at least one raw case to show a changed legal transition.
Apply this binding only to durable-control replay or validation, not ordinary
direct work; loading cannot authorize product work or release a hold.

Map each replay result to the control that changed the legal transition. Record
clean passes, false positives, missed failures, ambiguous evidence, required
hardware or permission, and `NOT RUN` paths separately. Iterate only on a
qualified control defect; do not grow a symptom catalogue or tune rules to
memorize the corpus.

A replay/control verdict and its subject finding's lifecycle are orthogonal:
replay may show the control selects the next transition while the finding stays
open, held, or unreachable. Repairing a disposable subject copy proves only
that copy's path, never protocol completion or closure of the historical
finding.

## Stay proportional and honest

Use only the controls material to the current task. For a small bounded change,
work directly, respect authority, inspect the result, and stop; do not create
agents or continuity artifacts without an actual continuity or independence
need. Let closure conditions govern monitoring so time pressure never replaces
evidence.

Current tools may not enforce capability isolation, durable state loading,
atomic interruption, cognitive independence, or external side-effect fencing.
Compensate with narrow grants, pre/post identities, literal evidence, fresh
contexts where independence matters, and named holds. Never claim guarantees
the tools cannot supply.
