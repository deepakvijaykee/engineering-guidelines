# Transactional Handoffs

Use these templates when executable work, cross-session continuation, recurring
failure, or strict repository gates make broad delegation unsafe. Adapt content
to repository authority; do not weaken the separation of capabilities.

## Blind Boundary Reconstruction

Give this packet before the reviewer sees proposed code, tests, fixtures,
decomposition, or author rationale.

~~~text
CAPSULE: <id; terminal and corrections are immutable inputs>
PACKET: <id>
PHASE: TRACE
CAPABILITY: read-only inspection and distinguishing probes only

OBJECTIVE
Independently reconstruct <real producer> -> <real consumer> -> <observable>.

AUTHORITIES
<owner routing and complete relevant sources>

VERIFIED FACTS
<literal commands, outputs, hashes, installed versions>

MUST RETURN
- active-obligation map;
- complete caller-to-observable transition;
- owner of every semantic edge;
- dimensions conserved at every boundary;
- residuals and their later terminals;
- realistic underbuild and overbuild;
- independent oracle and preservation evidence;
- packet disposition DONE with readiness recorded as an observation, or
  HOLD_CONTEXT.

FORBIDDEN
- inspecting proposed implementation, tests, fixtures, or decomposition;
- filling missing facts by inference;
- originating architecture, scope, or scientific/product meaning;
- writing files, installing, publishing, or delegating.

STOP
Return HOLD_CONTEXT when a load-bearing fact remains unavailable.
~~~

## Conditional Pre-dispatch Check

Use this read-only packet before dispatching IMPLEMENT for recurring-failure
work, PROTOCOL_LEARNING, or strict executable-gate work. The checker is a fresh
non-author. It verifies the selected transition; it does not choose sequencing,
scope, or implementation representation.

~~~text
EXACT PREDECESSOR CAPSULE
- capsule ID: <id>
- complete immutable capsule text: <verbatim text>

CANDIDATE IMPLEMENT PACKET
- packet ID: <id>
- complete proposed packet text: <verbatim text>

PHASE: PRE_DISPATCH_CHECK
CAPABILITY: read-only check of this exact proposed IMPLEMENT dispatch

CHECK ONLY
- the already-selected causal edge;
- IMPLEMENT phase and granted capability;
- declared prerequisites; and
- holds applicable to this dispatch.

MUST NOT
- choose or revise sequencing, scope, science/product meaning, evidence, or
  implementation representation;
- write, execute, publish, repair, delegate, or dispatch the packet.

RETURN
- packet disposition: DONE;
- readiness observation: PACKET_READY or PACKET_HOLD, bound to the exact
  predecessor capsule ID and complete text plus the exact candidate packet ID
  and complete text; and
- the failed prerequisite or applicable hold for PACKET_HOLD.

STOP
Missing required material, a changed capsule or packet, or an applicable hold
records PACKET_HOLD. The orchestrator must obtain a fresh check before dispatch
after any change.
~~~

## Implementer

The implementer owns representation inside the frozen boundary. The
orchestrator does not silently rewrite its result.

~~~text
CAPSULE: <id; immutable terminal, current transition, evidence boundary>
PACKET: <id>
PHASE: IMPLEMENT
CAPABILITY: exactly one authorized active executable file mutation

PREIMAGE
- allowed target: <one exact active executable file>
- exact identity: <hash>
- status/diff: <literal pre-state>
- caller and consumer: <real path>

REQUIRED RESULT
<smallest complete behavior this mutation must add or repair>

PRESERVE
<semantic dimensions and prior admitted evidence>

NON-GOALS
<future mechanisms and tempting adjacent work>

MAY
- select the simplest representation required by this boundary;
- edit directly inside the allowlist with the required edit mechanism.

MAY NOT
- change terminal, science/product meaning, scope, evidence, or admission;
- edit outside the allowlist;
- add future-only surface or a disconnected helper/test;
- run later-phase tests, repair after an unexpected failure, publish, install,
  stage, commit, or delegate unless separately granted;
- continue after the first authorized mutation.

RETURN
- packet disposition;
- exact resulting identities and complete diff;
- literal edit result and any failure;
- known processes and side effects;
- unresolved facts, without repairing them.

STOP
On user interruption, preimage mismatch, patch rejection, unexpected mutation,
dependency/environment failure, or owner collision.
~~~

Use one active executable file per IMPLEMENT packet. If the complete behavior
requires another executable file, authorize it only after the first exact version
has crossed its independent gate.

## Exact Transcriber

Use only when another authorized owner has frozen the patch bytes.

~~~text
CAPSULE: <id>
PACKET: <id>
PHASE: TRANSCRIBE
CAPABILITY: apply one exact patch to one exact preimage

TARGET: <path>
PREIMAGE: <hash>
PATCH DIGEST: <hash>
EXPECTED POSTIMAGE: <hash>

Apply the supplied patch once. Do not reinterpret, reformat, repair, test, or
touch another file. Return the edit command result, postimage hash, status/diff,
and side effects. A rejected patch is PATCH_REJECTED only after the orchestrator
verifies zero write.
~~~

## Independent Reviewer

The reviewer verifies a frozen claim. It is not an architect, next-step planner,
or authority.

~~~text
CAPSULE: <id>
PACKET: <id>
PHASE: REVIEW
CAPABILITY: read-only adversarial verification of one exact version

REVIEW TARGET
- exact file/version: <path and hash>
- complete relevant file: <provided or named>
- cumulative active system: <real caller-to-observable path>
- frozen observable/oracle/underbuild/overbuild/prior evidence
- exact diff, commands, literal outcomes, failures, skips, NOT RUN paths

VERIFY
- the file is necessary and currently consumed;
- meaning and all conserved dimensions survive its boundaries;
- ownership/dependency direction remains acyclic;
- evidence rejects both wrong implementations;
- no simpler contraction preserves the claim;
- the exact version, not a moving target, is under review.

MUST NOT
- change science/product meaning, scope, architecture, or next increment;
- admit unrun integration, scale, hardware, or publication claims;
- treat producer labels or tests as authority;
- write or repair files.

RETURN
ADMIT <exact hash>
or
HOLD <exact hash> with, for every finding:
  violated invariant;
  observed producer-to-consumer path;
  reachable consequence;
  generative root;
  earliest repair owner;
  discriminating counterexample;
  minimum repair envelope.
~~~

Where repository or user policy requires it, a reviewer that prescribed a repair
cannot admit the repaired version; use a different fresh reviewer.

## Interruption And Fencing

~~~text
1. Record the incoming user correction or stop request verbatim.
2. Interrupt each affected worker.
3. Wait for terminal worker status; do not rely on message delivery.
4. Inspect exact target identities, status/diff, running processes, external
   publications, and known side effects.
5. Classify PATCH_REJECTED, ACTIVE_UNADMITTED_DRIFT,
   SIDE_EFFECTS_UNRECONCILED, or another named hold.
6. Preserve literal failures and partial effects.
7. Issue a successor capsule with the correction and sole next transition.
~~~

## Return Envelope

Keep completion namespaces distinct:

~~~json
{
  "capsule_id": "string",
  "packet_id": "string",
  "packet_disposition": "DONE|HOLD_CONTEXT|FAILED|INTERRUPTED|STALE",
  "preimage": ["exact identity"],
  "postimage": ["exact identity"],
  "diff": "complete diff or none",
  "commands": [{"command": "literal", "result": "literal"}],
  "side_effects": [],
  "observations": [],
  "unresolved": []
}
~~~

Only a reviewer emits ADMIT or HOLD. Only the orchestrator changes terminal or
integration state.
