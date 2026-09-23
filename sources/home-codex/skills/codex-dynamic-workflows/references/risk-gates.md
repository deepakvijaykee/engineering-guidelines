# Risk And Stop Gates

Read repository authority before creating artifacts, delegating, or mutating.
The safest-looking local action can still violate ownership or make later
reconstruction harder.

## Ask For Approval

Ask one clear approval question before work that may:

- delete, overwrite, mass-rename, force-push, or rewrite history;
- deploy, publish, email, post, create public resources, or mutate external
  systems;
- run database migrations, broad codemods, dependency upgrades, or installs;
- touch credentials, secrets, billing, production data, user accounts, or
  private customer data;
- spawn many agents or consume unusual time, compute, or paid resources;
- change files outside the authorized workspace or repository; or
- broaden the task beyond the user's terminal.

If required permission is a predecessor to the safe next transition, enter
HOLD_PERMISSION. Do not call it a later residual and continue dependent work.

## User-Scope Hold Gate

Before selecting or dispatching any capability, apply the owning
[User-Imposed Scope Holds](../SKILL.md#user-imposed-scope-holds) policy and the
[capsule hold and re-entry schema](plan-schema.md#re-entry-check). Verify each
applicable hold's provenance and state against the predecessor capsule chain,
then match its causal edge, phase, and capability to the proposed work.

- Missing or unverifiable applicable hold state is `HOLD_CONTEXT`.
- A matching active hold is `HOLD_PERMISSION`, including for read-only TRACE,
  PROBE, DESIGN, VERIFY, or REVIEW work and regardless of workflow success.
- A released record is usable only when its matching release evidence and
  provenance verify against the predecessor chain. It clears only that scope;
  all ordinary gates still apply.
- Outside the held scope, protocol/status work and interruption fencing remain
  legal but cannot prepare or reroute the held work. When no active pause
  matches, apply the existing gates without an additional confirmation.

## Artifact Placement Gate

Do not assume .workflow/ is safe or useful.

1. Read repository agent instructions and documentation ownership.
2. Find an existing owner for reusable protocol or task state.
3. Prefer goal mode plus an immutable conversation capsule for live state.
4. Create a repository artifact only when the repository permits it, a current
   consumer needs it, and its update/retirement owner is named.
5. Never create process scaffolding merely to prove the process was followed.

## Delegation Gate

Before spawning a worker, confirm:

- one current transition requires its output;
- the packet grants one phase and bounded capability;
- pre-state and stop conditions are observable;
- no other worker shares its mutable owner or target;
- the orchestrator can fence the post-state;
- a producer-independent admission path exists.

If not, keep the work local and read-only, narrow the packet, or stop.

## Mutation Gate

Before mutation, freeze the consumer observable, independent oracle, realistic
wrong implementation, prior evidence, target set, preimage identities, and
required review. An allowlist is derived from the causal path; it does not choose
the architecture.

Unexpected failure or preimage drift stops mutation. It does not authorize a
guard, fallback, retry, broader edit, or repair packet.

## Interruption Gate

An incoming user correction, stop, or scope change invalidates affected packets.
Interrupt, wait, fence, classify, and issue a successor capsule. Sending a
message without stopping and checking the worker is insufficient.

## Safe Read-only Work

Subject to the User-Scope Hold Gate, read-only work is usually safe when within
user scope and repository authority:

- reading local active sources and bounded historical witnesses;
- checking status, diffs, hashes, processes, and installed source;
- running unchanged read-only probes;
- drafting an exact proposed action without applying it.

Read-only does not mean evidentially sufficient. Record the claim, exact command,
literal outcome, and limits.

## Stop Rather Than Infer

Use a named hold when:

- a load-bearing owner or input is unavailable;
- active authorities collide;
- the latest complete capsule is missing or contradicts reality;
- an active mutation cannot be fenced;
- required permission is unavailable;
- evidence cannot distinguish the active claim;
- a worker crossed its capability or mutation boundary; or
- dependent implementation is frozen by PROTOCOL_LEARNING.
