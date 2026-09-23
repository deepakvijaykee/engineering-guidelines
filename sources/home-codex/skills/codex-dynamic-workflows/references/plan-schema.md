# Immutable Re-entry Capsule

Use a capsule when work spans agents, interruptions, or sessions. It is an
orchestrator-issued input, not a shared status file. Never edit a capsule in
place; issue a successor with a new capsule_id.

The raw user request and upstream authorities remain the source of truth. The
capsule preserves their operational consequence without transferring ownership.

~~~json
{
  "capsule_id": "task-name:0007",
  "predecessor_capsule_id": "task-name:0006",
  "issued_by": "orchestrator",
  "terminal": {
    "raw_objective": "complete objective, not the next task",
    "success_observables": ["consumer-visible result"],
    "forbidden_narrowings": ["known local endpoint that is not the terminal"]
  },
  "corrections": [
    {
      "sequence": 3,
      "owner": "user or named authority",
      "statement": "exact correction",
      "supersedes": "specific prior interpretation"
    }
  ],
  "authority": {
    "routing": ["owner -> consumer"],
    "applicable_sources": ["path, section, caller input, installed source"],
    "collisions": []
  },
  "current_transition": {
    "producer": "real producer",
    "transformation": "one current causal edge",
    "consumer": "real next consumer",
    "observable": "what the consumer receives",
    "conserved_dimensions": [
      "identity",
      "coordinates",
      "units",
      "cardinality",
      "order",
      "grouping",
      "time",
      "uncertainty",
      "ownership",
      "failure meaning",
      "topology",
      "resource effects"
    ]
  },
  "evidence_boundary": {
    "oracle": "independent oracle",
    "underbuild": "realistic implementation that loses an obligation",
    "overbuild": "realistic implementation that succeeds through unowned surface",
    "prior_admitted_evidence": ["exact prior claim and version"]
  },
  "approach_families": [
    {
      "family_id": "causal-premise-not-file-or-agent",
      "distinguishing_mechanism": "why this family differs causally",
      "packet_ids": ["trace-03"],
      "status": "active, blocked, rejected, or selected",
      "concrete_result": "result or null",
      "exact_blocker": "blocker or null",
      "evidence": ["literal observation"],
      "reopen_condition": "new mechanism that could remove or falsify blocker"
    }
  ],
  "execution_state": {
    "phase": "EVIDENCE_FROZEN",
    "active_targets": [
      {
        "path": "exact path",
        "identity": "hash or immutable external version",
        "diff": "none or exact recorded diff",
        "gate": "not-required, pending, ADMIT, or HOLD"
      }
    ],
    "commands": [
      {
        "command": "literal command",
        "result": "PASS, FAIL, NOT RUN, setup error, skip, or deselection",
        "literal_observation": "verbatim material output"
      }
    ],
    "workers": [],
    "side_effects": [],
    "holds": [
      {
        "user_statement": "literal user pause instruction",
        "user_statement_provenance": "conversation message or other user-owned record",
        "scope": {
          "causal_edge": "exact producer -> transformation -> consumer edge",
          "phases": ["held execution phases"],
          "capabilities": ["held actions"]
        },
        "release_rule": {
          "mode": "explicit_user_action"
        },
        "state": "active"
      }
    ]
  },
  "progress": {
    "discovery": [
      {
        "claim": "fact or failed hypothesis",
        "provenance": "owner, command, or source",
        "observation": "literal result"
      }
    ],
    "product": [
      {
        "terminal_id": "named consumer terminal",
        "frozen_observable": "consumer-visible claim fixed before execution",
        "real_caller": "literal entry point and caller inputs",
        "real_consumer": "named consumer boundary",
        "command": "literal executed command",
        "literal_result": "verbatim material output",
        "executed_system_identities": ["path or component at exact identity"],
        "oracle_provenance": "independent derivation or source",
        "underbuild_result": "literal discriminating outcome",
        "overbuild_result": "literal discriminating or contraction outcome",
        "minimization": "result or NOT RUN with limit",
        "admission": {
          "verdict": "ADMIT",
          "exact_versions": ["path at reviewed identity"],
          "reviewer": "non-producer identity"
        }
      }
    ]
  },
  "residuals": [
    {
      "obligation": "unfinished terminal obligation",
      "later_terminal": "named terminal that owns it",
      "reason_not_current": "why it is not required by the present edge"
    }
  ],
  "next_legal_transition": {
    "phase": "IMPLEMENT",
    "owner": "one named role",
    "capability": "one bounded action",
    "preconditions": ["facts that must still be true"],
    "stop_conditions": ["events that invalidate the packet"]
  }
}
~~~

## Legal Phases

~~~text
RECONSTRUCT
CONTEXT_READY
EVIDENCE_FROZEN
IMPLEMENT_AUTHORIZED
ACTIVE_MUTATED
OBSERVED
ACTIVE_HASH_ADMITTED
INTEGRATED(<terminal-id>)
PROTOCOL_LEARNING
~~~

Named stop states:

~~~text
INTERRUPTING_FENCING
HOLD_CONTEXT
HOLD_AUTHORITY
HOLD_PERMISSION
PATCH_REJECTED
ACTIVE_UNADMITTED_DRIFT
ACTIVE_HOLD
INTEGRATION_FAILED
BLOCKED_ENVIRONMENT
SIDE_EFFECTS_UNRECONCILED
INTEGRATION_PARTIAL(<terminal-id>, <obligation>)
~~~

A worker result never changes phase by itself. The orchestrator checks its
preconditions and issues the successor capsule.

Keep product empty when no exact admitted version has executed its frozen
consumer observable. Discovery entries cannot be promoted by a green test,
review label, artifact, or packet completion.

Omit approach_families when no genuine formulation-level portfolio is active.
It is task-local search state, not a durable registry. A blocked family is
reopened only by its recorded causal novelty condition, never by rewording or a
new worker.

Each `holds` entry is the immutable successor-carried record of one user-imposed
authorization hold. Its literal user statement and provenance establish the
hold's authority; its scope names the exact causal edge and all covered phases
and capabilities. A release rule with `mode: "explicit_user_action"` has no
unstated predicate. For `mode: "objective_condition"`, include the literal
user-declared condition and its provenance in `release_rule` before the hold is
active. When a successor records `state: "released"`, it retains the release
rule and adds `release_evidence` containing the literal evidence and its exact
provenance. For `explicit_user_action`, bind the literal matching release to a
conversation message or other user-owned record. For `objective_condition`,
bind the literal satisfaction result to its independent source or command.
Carry the complete hold record unchanged through later successors. Do not add a
release-evidence field to an active hold. A plan, packet, reviewer verdict,
artifact result, goal continuation, or orchestrator judgment is never release
evidence. See the owning
[User-Imposed Scope Holds](../SKILL.md#user-imposed-scope-holds) policy for
scope and release meaning.

## Re-entry Check

Before acting in a new session:

1. Match the goal-mode objective to terminal.raw_objective.
2. Replay corrections in sequence and reject incompatible descendants.
3. Verify every active target identity and current diff.
4. Confirm no worker or external publication remains active.
5. Reconcile literal command outcomes, including failures and NOT RUN paths.
6. Re-verify every product entry's real caller, consumer, executed identities,
   literal result, evidence boundary, minimization, and exact-version admission
   against its cited sources.
7. Confirm every unfinished request clause appears in the current transition,
   a residual with a named later terminal, a collision, or an explicit
   supersession.
8. Verify every hold record's provenance, exact scope, declared release rule,
   state, and, when released, release evidence against the predecessor capsule
   chain before considering `next_legal_transition`. Missing or unverifiable
   state is `HOLD_CONTEXT`. If the next transition matches an active hold's
   scope, enter `HOLD_PERMISSION` unconditionally. When a previously declared
   objective condition is newly satisfied, first issue a successor that marks
   only that hold released and records the verified evidence, then apply the
   ordinary gates. A released record clears only its matching scope and only
   after every field and its release evidence are verified.
9. Execute only next_legal_transition.

Missing or unverifiable state is HOLD_CONTEXT, not permission to infer.
