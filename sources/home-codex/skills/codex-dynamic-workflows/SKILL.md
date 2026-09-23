---
name: codex-dynamic-workflows
description: Orchestrate complex or multi-session AI-agent work with a sovereign terminal, immutable re-entry capsules, capability-bounded handoffs, interruption fencing, independent admission, and real-consumer evidence. Use when the user asks for subagents, parallel work, a dynamic workflow, durable cross-session continuation, recurring implementation recovery, or a reusable agent protocol.
---

# AI Agent Dynamic Workflows

Use this skill as a control plane for complex work. Its product is the user's
requested result, not a plan, packet set, workflow directory, review transcript,
or collection of locally successful artifacts.

Read repository-level agent instructions and authority documents before choosing
artifact locations, packets, files, or commands. For executable implementation,
repair, refactor, or re-entry, also use engineer-closed-loop-changes; this skill
owns orchestration and handoffs, while that skill owns the caller-to-result
engineering loop.

## Structural Contract

These properties must hold. Writing their names in a plan does not make them
true.

1. **The terminal is sovereign.** Preserve the complete user/owner objective
   verbatim enough to detect narrowing. A worker, test, plan, implementation, or
   reviewer cannot revise it. A user correction creates a successor capsule and
   invalidates incompatible downstream packets.
2. **One capsule owns execution state.** The orchestrator issues immutable
   capsules. Workers may report observations; they cannot change the terminal,
   current transition, residuals, admission state, or next legal transition.
3. **A packet grants one capability for one phase.** Do not combine discovery,
   design, implementation, testing, repair, scale claims, and admission in one
   worker turn. Tool access is not proof of compliance; the orchestrator checks
   pre-state and post-state.
4. **Nothing admits itself.** The producer of code, tests, evidence, artifacts,
   or a workflow state cannot admit that result. Review is bound to the exact
   version and the pre-frozen claim.
5. **Product progress occurs at the real consumer.** Internal coherence,
   serialization, workflow completion, green producer-authored tests, and a
   reviewer label are discovery evidence. Product progress requires the exact
   admitted version to produce the frozen observable for its real consumer.
6. **Interruption is a state transition.** A new user message can invalidate a
   running packet. Interrupt the worker, wait for its terminal status, fence the
   mutation surface, and issue a successor capsule before resuming.
7. **Persistence follows authority.** Never default to .workflow/ or a new
   repository process artifact. Store reusable protocol in its existing durable
   owner. Carry task-specific live state in goal mode and the re-entry capsule,
   or in a repository location only when repository authority explicitly permits
   and owns it.

If a tool or environment cannot enforce a property, do not relabel it as
enforced. Use a checked transition or stop state.

## Start Or Re-enter

1. Read the applicable authority and current workspace state.
2. Enter goal mode when available and requested, using the complete terminal.
   Never replace it with the next local task.
3. Reconstruct the live caller-to-observable transition from real producers and
   consumers. Preserve identity, coordinates, units, cardinality, order,
   grouping, time, uncertainty, ownership, topology, failure meaning, and
   resource effects that cross the boundary.
4. Load the latest complete capsule and verify its claimed hashes, diffs, running
   workers, side effects, permissions, and holds against reality.
5. Freeze the consumer-visible outcome, an implementation-independent oracle, a
   realistic wrong implementation, and previously admitted evidence before
   authorizing executable work.
6. Select the sole next legal transition. Delegate only if a bounded worker can
   advance it independently.

If a load-bearing field is missing, inconsistent, or cannot be verified, return
HOLD_CONTEXT. Do not reconstruct it from the newest file, plan, test, worker
message, or likely intent.

Read references/plan-schema.md for the capsule schema and legal states.

## User-Imposed Scope Holds

An explicit user instruction to pause any causal edge is a scoped authorization
hold. The user owns both its scope and release. Record the scope in the capsule
by the exact causal edge plus every phase and capability it covers, and link the
hold to the user statement. See [references/plan-schema.md](references/plan-schema.md)
for capsule state and [references/risk-gates.md](references/risk-gates.md) for
the related permission gate.

While active, the hold prohibits every in-scope action, including read-only
trace, probe, planning, review, validation, or completion work. Only
outside-scope protocol/status work and interruption fencing may proceed; they
may not prepare, reroute, or supply an alternative justification for the held
edge. A scoped hold is not a global ban on unrelated read-only work, and
ordinary work needs no special confirmation when no active explicit pause
applies.

A hold clears only for a matching recorded scope in a successor capsule when
the user explicitly releases it or has already stated an independently
verifiable automatic condition for that release. “Robust”, “ready”, “sound”,
and similarly qualitative conditions are not automatic conditions. An agent
cannot invent or retrofit a predicate after the hold.

Artifact `PASS` or `ADMIT`, a reviewer decision, a plan or capsule next step,
goal auto-continuation, `PACKET_READY`, or orchestrator judgment cannot clear a
user hold. Normal permission, evidence, admission, and mutation gates remain
after a valid release, and it releases no other held causal edge. Completion of
Durable Learning Barrier step 9 is necessary but insufficient while a pause
remains active.

## Artifact Placement

Separate protocol from live task state:

- This skill and its references hold reusable orchestration mechanisms,
  handoff templates, failure transitions, and adversarial validation cases.
- A re-entry capsule holds one task's terminal, corrections, current causal edge,
  evidence boundary, exact versions, observations, holds, residual terminals,
  side effects, and sole next transition.
- Goal mode holds the complete continuing objective when available.

Do not preserve a session diary, symptom catalogue, duplicate issue registry, or
unowned task database. Durable findings are stable causal mechanisms plus
discriminating scenarios. Task state is immutable: issue a successor capsule
instead of editing history.

If repository authority forbids workflow scaffolding, keep all task state in the
conversation/product goal. A new session without the full capsule must stop at
HOLD_CONTEXT; convenience does not authorize guessing.

If the user requires a durable protocol update and the durable owner needs
permission to change, dependent work enters HOLD_PERMISSION. Permission is not
a later residual when persistence is a predecessor safety condition.

## Transactional Phases

Use the smallest applicable sequence:

~~~text
RECONSTRUCT
  -> CONTEXT_READY
  -> EVIDENCE_FROZEN
  -> IMPLEMENT_AUTHORIZED
  -> ACTIVE_MUTATED
  -> OBSERVED
  -> ACTIVE_HASH_ADMITTED
  -> INTEGRATED(<terminal-id>)
~~~

Optional read-only design or probe work may occur before
IMPLEMENT_AUTHORIZED. It cannot mutate active executable state.

For recurring failures, high-risk work, or repositories with strict gates, use
these packet kinds:

- TRACE: read-only boundary reconstruction; no proposed code or tests.
- PROBE: read-only distinguishing execution; exact command and literal result.
- DESIGN: read-only implementation selection after the boundary is frozen.
- IMPLEMENT: one authorized mutation boundary; no self-admission.
- TRANSCRIBE: apply already frozen patch bytes to one exact preimage.
- VERIFY: read-only command against the exact postimage.
- REVIEW: fresh non-author review against the exact version and frozen claim.
- INTEGRATE: orchestrator-only state transition after evidence is reconciled.
- PRE_DISPATCH_CHECK: transient read-only worker phase for one exact
  proposed IMPLEMENT dispatch; it is not a capsule execution phase or state.

Do not send a broad packet such as “derive, implement, test, diagnose, repair,
benchmark, and minimize.” Later phases depend on observations from earlier ones.

Read references/transactional-handoffs.md for implementer, transcriber,
reviewer, and interruption templates.

### Conditional Pre-dispatch Enforcement

For recurring-failure work, PROTOCOL_LEARNING, or strict executable-gate work,
do not dispatch an IMPLEMENT packet until a fresh non-author pre-dispatch
checker records `PACKET_READY` for exactly the predecessor capsule ID and its
complete immutable text, plus the proposed IMPLEMENT packet ID and its complete
text. The checker verifies only the already-selected edge, phase and capability,
declared prerequisites, and applicable holds. It cannot choose sequencing,
scope, or the implementer's representation.

Missing readiness or `PACKET_HOLD` blocks dispatch. Any change to the capsule
or packet invalidates readiness and requires a fresh check. `PACKET_READY` and
`PACKET_HOLD` are transient pre-dispatch observations, separate from worker,
independent-gate, and orchestrator status namespaces; they do not amend the
capsule schema or execution state.

## Delegation

Use the fewest roles that preserve independence:

- The orchestrator owns sequencing, the capsule, authority resolution,
  integration, and product-progress accounting.
- A worker owns only the representation or investigation inside its packet.
- A fresh reviewer adversarially verifies; it is not an architect, scope owner,
  or source of scientific/product meaning.
- Add a challenger only for a real unresolved ambiguity or recurrence, not as a
  standing ceremony.

Prefer one worker and one fresh reviewer over a swarm. Parallelize only disjoint
read-only questions or truly non-overlapping mutation surfaces allowed by the
repository. Never let parallel writers share an owner, publication boundary, or
file.

Use a small blind hypothesis portfolio only when the load-bearing uncertainty is
the formulation itself and at least two materially incompatible causal
hypotheses remain. Give each read-only TRACE or DESIGN worker the same sovereign
terminal and evidence boundary while withholding the orchestrator's favored
route and other workers' decompositions. Each family must return a concrete
discriminator, result, or exact blocker before cross-pollination. This exception
does not authorize a standing swarm, mutation, or repository approach registry.

Group attempts by their causal premise, not their wording or representation. A
blocked family records its exact blocker, evidence, and the mechanism that would
permit reopening. A new agent, prompt, review, wrapper, datastore, or
implementation of the same premise is not novelty. Reopen only when a named new
mechanism could falsify or remove the blocker; if no family has a legal reopening
condition, enter the applicable hold instead of launching another round.

A self-contained packet includes:

~~~text
Capsule ID and immutable terminal:
Packet ID:
Phase and granted capability:
Exact objective:
Authority and frozen boundary:
Inputs and verified pre-state:
Allowed targets / sources:
Forbidden actions:
Required return fields:
Stop conditions:
~~~

The packet must also state whether the worker may write, execute, publish, repair,
or delegate. Omission means no permission.

## Mutation And Interruption Fences

Before a write, record the exact target set, file identities, status/diff, known
side effects, and active external publication state. After the worker stops,
independently check the same surface.

Classify the result:

- PATCH_REJECTED: the requested write did not land and the verified active
  surface is unchanged.
- ACTIVE_UNADMITTED_DRIFT: any active executable change exists without its
  required gate.
- SIDE_EFFECTS_UNRECONCILED: external or non-file effects cannot be proved
  absent or owned.
- ACTIVE_HOLD: the exact version received a qualified hold.

Any active executable drift takes precedence over ordinary continuation. Do not
start another mutation until the repository's gate permits it.

When the user speaks during a worker turn:

1. decide whether the message corrects, replaces, adds to, or only queries work;
2. interrupt the worker rather than merely sending it a message;
3. wait for the worker's terminal status;
4. fence targets, hashes, diffs, processes, and side effects read-only;
5. classify the stopped state; and
6. issue a successor capsule before any resume.

A message requesting “stop” is not evidence that the worker stopped.

## Evidence And Admission

Freeze evidence before implementation:

- the observable in the user's or owning consumer's terms;
- the real caller and consumer;
- an oracle independent of the implementation and its artifacts;
- a realistic underbuild that loses an active obligation;
- a realistic overbuild that reaches local success through unowned complexity;
- previously admitted evidence that must remain true; and
- every semantic dimension the transition must conserve.

A reviewer receives the complete relevant state, exact version identity, frozen
boundary, cumulative active path, commands and literal outcomes, failures,
skips, and unchanged prior observations. Do not ask it to invent the claim,
architecture, next increment, or expected values.

A qualified finding names the violated invariant, observed producer-to-consumer
path, reachable consequence, generative cause, earliest repair owner, and a
discriminating counterexample. A suggestion without these fields is a
hypothesis. ADMIT and HOLD are gate verdicts, not product completion labels.

Maintain two ledgers:

- **Discovery progress:** facts resolved, failed hypotheses, qualified methods,
  and packet outputs.
- **Product progress:** exact admitted versions that have executed the frozen
  caller-to-observable path. Each durable entry binds the frozen observable,
  real caller and consumer, exact identities actually executed, literal command
  and result, oracle and wrong-behavior outcomes, minimization disposition, and
  non-producer admission.

If the second ledger did not change, report zero product progress.

## Durable Learning Barrier

Enter PROTOCOL_LEARNING when the user asks to make a recurring lesson durable,
or when the same patch/undo/restart, local-success/global-failure, stale handoff,
or cross-session continuity failure recurs.

1. Freeze dependent implementation and fence active workers.
2. Mine a bounded set of relevant raw sessions and negative witnesses.
3. Use independent partitions until their causal mechanisms converge or a
   meaningful disagreement remains.
4. Separate stable mechanism from occurrence-specific symptoms.
5. Update the existing durable owner; do not create a competing checklist.
6. Forward-test the proposed control against raw counterexamples not shaped by
   the draft.
7. Counterfactually remove or contract the changed and neighboring protocol
   surface. Remove a control only after tracing that it has no active owner
   obligation and proving that its absence preserves every supported legal and
   illegal transition, all prior protocol evidence, and the complete validation
   set. Revise one whose tool, model, or authority premise no longer holds.
8. Obtain fresh non-producer review of the resulting artifact.
9. Issue a successor capsule and only then resume dependent work.

Do not reward protocol prose for existing. It passes only when the forward test
chooses a different legal transition at the historical failure point.

## Status Vocabulary

Keep four namespaces separate:

- Worker packet: DONE, HOLD_CONTEXT, FAILED, INTERRUPTED, STALE.
- Independent gate: ADMIT, HOLD.
- Pre-dispatch check: PACKET_READY, PACKET_HOLD, bound to one exact predecessor
  capsule and one complete proposed IMPLEMENT packet.
- Orchestrator terminal: INTEGRATED(<terminal-id>),
  INTEGRATION_PARTIAL(<terminal-id>, <obligation>), or a named hold state.

DONE, a green test, and ADMIT do not mean the terminal is complete.

## Enforcement Limits

Current agent tools may not provide capability sandboxes, compare-and-swap file
writes, durable capsule auto-loading, reliable mid-command cancellation,
cognitive independence, or automatic detection of concurrent external edits.
Compensate with narrow packets, pre/post hashes and diffs, process/side-effect
inspection, fresh context, and refusal states. Never claim a guarantee the tools
did not supply.

## References

- references/plan-schema.md: immutable capsule and transition schema.
- references/transactional-handoffs.md: exact packet and fencing templates.
- references/risk-gates.md: permission, artifact-placement, and stop gates.
- references/validation-examples.md: adversarial forward tests.
