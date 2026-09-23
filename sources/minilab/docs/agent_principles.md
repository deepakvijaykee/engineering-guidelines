# Agent Engineering Principles

This is a repo-agnostic reference for coding agents. It distills principles from
a larger, repo-specific coding protocol into reusable engineering rules.

The document is intentionally about principles, not tool ceremony. Use it to
shape how agents explore, plan, implement, review, test, and hand off work.

## 1. North Star

### Refinement, Not Accretion

The goal of a good change is to move code toward its essential form.

Refinement can mean:

- Deleting a fragile path.
- Naming an implicit state machine.
- Moving logic to the invariant owner.
- Replacing a race with explicit ownership.
- Collapsing duplicate branches.
- Removing an undocumented heuristic.
- Making failure visible instead of silently continuing.

Refinement does not mean:

- Adding guards for scenarios that cannot happen.
- Adding compatibility layers without evidence.
- Wrapping every issue in a new abstraction.
- Preserving old behavior just because it existed.
- Accepting review suggestions without filtering them.

Before adding code, ask:

- Does this scenario actually happen under the real callers and launch model?
- Is it already guaranteed upstream?
- Would a senior engineer starting from a blank file write this line?
- Is this load-bearing for a real failure, or just louder handling for a
  hypothetical one?

When the answer is weak, the principled move is usually deletion, relocation,
or a narrower invariant, not a new defense.

### Concrete Claims Beat Vague Framing

Do not act on vague claims.

Bad: "resume is broken."

Good: "checkpoint X restores optimizer and scheduler state, but not data-loader
RNG state, so the first resumed batch repeats a batch already consumed before
save."

The fix targets the traced claim. If the concrete claim is false, reject the
framing instead of fixing a phantom problem.

### Research-Grade Does Not Mean Sloppy

Research code can reasonably reject enterprise-style ceremony. It cannot rely on
silent corruption, race ownership, vague comments, stale tests, or undocumented
heuristics. The standard is code a strong engineer would write once and trust in
a long-running experiment.

## 2. Exploration Before Planning

No meaningful plan exists until the agent has read the relevant code.

Before drafting a plan:

- Read the named files and the immediate callers and callees.
- Map direct callsites of functions being touched.
- Identify the upstream invariant each caller relies on.
- Walk at least one failing path end to end.
- State the exact input/config/step that triggers the problem.
- Inspect recent history when behavior is surprising.
- Record false positives already checked so they are not re-audited.

The plan is a consequence of exploration. Planning first creates elegant
solutions for problems that may not exist.

## 3. Scope And Gating

### Refactor Only Under Pressure

A structural refactor is justified by one of two things:

- Demonstrated invariant failure: a real bug came from the current structure
  encoding too many invariants inline.
- Clear subsystem boundary: the code is a distinct concern with a stable
  interface, and extraction is mostly mechanical.

File size, aesthetics, and "mixed abstraction levels" are not enough.

### Scope To The Invariant

When a refactor is justified, scope it to the invariant under pressure. Do not
turn "route allocation decides propensity formula" into "rewrite the sampler."
Do not turn "one checkpoint writer" into "redesign persistence."

### Use The Deletion Test

Before extracting a module or helper, imagine deleting it.

- If complexity disappears, the abstraction was pass-through.
- If complexity reappears across multiple callers, the abstraction had depth.

Deep modules earn their interface. Shallow modules just move code around.

### One Adapter Is Not A Seam

A seam needs real variation. One concrete implementation plus a hypothetical
future implementation is not enough. Two real adapters make a seam; one adapter
is usually premature abstraction.

### Reject Scope Expansion Deliberately

A later review pass may propose a better design that is too broad for the
current gate. That can be a valid future direction and still be wrong for the
current pass. Record it as deferred with rationale instead of silently absorbing
scope.

## 4. Planning Discipline

For nontrivial changes, plans should be short but complete enough to prevent
scope drift. Include:

- Problem: the concrete, code-cited issue and triggering input/config when
  applicable.
- Invariant: the one-sentence rule the fix enforces.
- Shape: the files touched, the intended code structure, and affected callsites.
- Compatibility: behavior changes, assumptions, and upstream contracts.
- Verification: executable gates plus observable acceptance criteria.
- Deferrals: out-of-scope items with location, severity, and reason.

Add heavier planning artifacts only when they earn their keep: scope tables for
multi-file work, KEEP/SKIP/SUBSUMED disposition lists for audits, and durable
briefs for work that will outlive one session.

### Use KEEP / SKIP / SUBSUMED

When a review or audit supplies many findings, every item needs a disposition.

- KEEP: will be implemented.
- SKIP: not implemented, with category such as hypothetical, intentional,
  defensive, premature, low-value, or out of charter.
- SUBSUMED: handled by another fix.

Silent drops create rediscovery work.

### Acceptance Criteria Are Behaviors

Good acceptance criteria:

- Resuming from checkpoint continues with the next unseen batch.
- All ranks participate in the same collective sequence.
- Pending staged state survives save/load round-trip.

Weak acceptance criteria:

- Add helper X.
- Refactor class Y.
- Tests pass.

Verification commands are gates. Acceptance criteria are behaviors those gates
should prove.

## 5. Durable Specs And Work Slicing

Long-lived specs should survive refactors. Prefer behavior and contracts over
brittle file tours.

A durable brief names:

- Current behavior and desired behavior.
- The caller, interface, or user workflow affected.
- Acceptance criteria and explicit non-goals.
- Domain terms that must be used consistently.
- Rejected ideas by concept and reason, not only by file path.

Keep briefs small. They should prevent rediscovery, not become transcripts of
the investigation.

### Prefer Vertical Slices

For large changes, start with one behavior exercised end to end through a real
call path. A thin vertical slice exposes integration risk earlier than a
horizontal rewrite.

Each slice should leave the system in a coherent state:

- One visible behavior changed.
- One contract tightened or preserved.
- One verification path proves the behavior.
- Remaining work is explicitly deferred.

### Keep Domain Language Stable

Names are part of the design. Use the project's terms instead of inventing
near-synonyms. When a term is vague, define it by behavior, ownership, and
lifetime before encoding it in APIs or tests.

Record durable vocabulary only when it affects interfaces, tests, docs, or
handoff. Avoid glossary churn for local variable names.

### Zoom Out Before Drilling Deeper

When local edits feel tangled, stop and map the surrounding shape:

- Module boundaries.
- Callers and callees.
- Data ownership.
- State transitions.
- Existing extension points.

Then return to the smallest failing path. Zooming out is a recovery move, not a
license for broad redesign.

### Ask Only Load-Bearing Questions

Ask the user one focused question at a time only when the answer cannot be
found in code, tests, logs, docs, or history, and a wrong assumption would be
costly. Answer discoverable questions by exploring.

## 6. Design Option Discipline

For design-heavy changes, generate multiple materially different options before
coding. Do not produce four siblings that only vary naming.

Useful option constraints:

- Option A: minimize public surface.
- Option B: maximize flexibility.
- Option C: optimize the most common callsite.
- Option D: use a specific paradigm, such as state machine, value object,
  capability token, visitor, or transaction.

Each option should name:

- Signature or interface sketch.
- Typical usage.
- What it hides from callers.
- Tradeoffs.

If none of the options is satisfactory, create an option E instead of forcing a
bad choice. Record why the chosen option beats the others.

Use written alternatives only when the design space is genuinely large:
subsystem extraction, public API design, or when all local options sit on one
axis. For small fixes, state the invariant and move.

## 7. Ownership And Invariants

### Find The Owner Before Writing Code

Before adding validation, state mutation, cache invalidation, or logging, find
who owns the invariant. Extend the owner. Do not shadow the invariant
downstream.

Questions to answer:

- What exact quantity or state is being maintained?
- Which layer naturally has the right data at the right time?
- Does an existing pipeline already receive this information?
- Must the result be local, global, deterministic, or identical across ranks?

The update point follows from the quantity definition.

### Single Writer Beats Arbitration

If two paths can produce the same side effect, exactly one path owns it.
Ownership should be assigned by a static property: type, rank, lifecycle phase,
or call contract.

Avoid:

- `if not path.exists(): write(path)` as arbitration.
- Two writers checking whether the other already acted.
- First-past-the-post flags.
- Cleanup or checkpoint writes with multiple possible owners.

The ownership rule should be explainable in one sentence.

### Setters Store One Thing

A setter should not secretly wire another object as a side effect.

If two references must be paired, either:

- Pair the two setter calls explicitly at the callsite.
- Pass both references during construction.

Hidden bidirectional wiring makes the API lie.

### Persist Named State Verbatim

If a state has a semantic name, save the name and load the name directly.

Do not infer named state during load from:

- Field presence.
- Counts.
- Optional payloads.
- Timestamps.
- Whether another field is `None`.

Save and load should be mechanical inverses. If load has clever conditional
logic to rederive state, fix the save format instead.

### Transactional Mutation

If a function can fail after mutating state, either make failure impossible
before mutation or make the mutation transactional.

For optimizer/refit/calibration-style code:

- Snapshot the actual mutation surface, not the whole world.
- Restore on the failure path before broadcasting or saving state.
- Clear stale gradients if they can leak into the next attempt.
- Use byte-identical checks when the invariant is exact rollback.

Do not return "failed" while leaving partially mutated state for a later sync or
save path to spread.

## 8. State And Control Flow

### Name State Machines

Cooperating booleans signal an unnamed state machine.

Replace:

- Multiple booleans where only some combinations are legal.
- Matched-pair updates.
- Boolean names that imply hidden transitions.
- Repeated phase inequalities across callsites.

With:

- An enum for mutually exclusive states.
- Explicit transition methods.
- A value object for repeated phase decisions.
- Predicate helpers for operational questions.

Illegal state combinations should be unrepresentable, not merely unlikely.

### State Names Should Be Operational

Enum names should make callsite behavior clear. Prefer names that answer "what
can I safely do now?"

If one enum state supports several operational questions, expose predicate
helpers so callsites ask the question directly.

### Gate Every Side Channel

When a gate protects an invariant, search for indirect paths that can re-enter
the gated behavior.

Audit:

- Cached fallback paths.
- Diagnostic paths.
- Auxiliary metric paths.
- Side-channel updates.
- Helpers that recompute when passed `None`.

The invariant is only protected when every path is gated.

### Collapse Redundant Guards

Every guard should have a distinct axis: math validity, statistical sufficiency,
feature flag, caller contract, or environment contract.

Delete caller-contract guards when the caller already guarantees the condition.
Merge sequential masks that filter the same logical subset. If a function has
many early returns, label each axis and collapse duplicates.

### Lift Common Operations Out Of Branches

Branches should contain only what differs. If both branches validate, log,
close, sync, save, or update the same thing, lift that operation outside the
branch.

Watch for hidden duplication where one branch calls a helper that performs the
same operation the other branch performs inline.

## 9. Boundaries, Imports, And Adapters

### Check Import Direction Before Extracting

Before moving a shared helper into a "central" module, inspect current import
direction. If the target already imports from the source, moving the helper
there creates a cycle. Use a neutral module or keep the helper local.

### Adapt At The Correct Boundary

Adapt data where the adapted object is actually constructed or consumed. Avoid
lower-level hooks that only happen to run nearby, especially if another layer
has already snapshotted the state being changed.

### Be Skeptical Of Canonicalization Layers

Do not add normalize/sanitize/canonicalize layers between stable typed callers
and libraries that already handle those inputs.

Before adding an adapter:

- Try the raw library call with actual caller-shaped inputs.
- Confirm the failure is real.
- Prefer fixing the caller's input contract over wrapping the library.

Adapter layers drift as libraries evolve.

### Private API Dependencies Need Containment

If code overrides or depends on a third-party private method, pin or validate
the tested version range. A clean version-resolution failure is better than a
silent semantic change.

## 10. Data, Metrics, And Merging

### Define Quantities Precisely

Before tracking a metric or counter, define:

- What it counts.
- Local or global view.
- Pre- or post-sync timing.
- Windowed or cumulative scope.
- Whether all workers must agree.

This definition determines the update point.

### Scheduler State Tracks Transitions

Counters such as `last_update_step` should advance only when the operation
actually changed state. Attempts that fail admission gates should not reset the
schedule.

Separate:

- Due: frequency says it is time to try.
- Eligible: admission gates allow it.
- Executed: state actually changed.

Only executed advances scheduler state.

### Merge Sentinels Monotonically

When combining data from multiple sources, never let a "missing" sentinel
overwrite a real value.

Avoid blind `dict.update` when values can be `None`, `"unknown"`, `NaN`, `-1`,
or empty dictionaries that mean "no data." Merge per key and preserve known
values unless the new value is also real.

### Fail Closed For Experiment Inputs

Offline scripts and calibration pipelines should not continue with different
data than the user requested.

If filtering removes every row, a checkpoint is compromised, or an optimizer
produces non-finite state, raise a clear error or restore state. Warnings plus
continuing are appropriate only for truly optional diagnostics.

## 11. Numerical And Distributed Code

These principles apply whenever correctness depends on parity across devices,
processes, machines, or resumed runs.

### Cast Before Arithmetic

If a calculation must happen in higher precision, cast operands first. Casting
the final result cannot recover bits already lost to lower-precision arithmetic.

### Reduce Sums And Counts

For distributed means, reduce sufficient statistics: sums and counts. Do not
reduce pre-averaged per-rank means unless equal local counts are a documented
invariant.

### Collectives Cannot Be Rank-Locally Gated

Every rank must execute the same collectives in the same order. Empty local data
is represented in the collective, not used to skip the collective.

Global empty checks happen after all ranks participate and agree.

### Cross-Rank Config Must Include Behavior-Affecting Fields

If a config field changes sampling, routing, loss semantics, or data selection,
it belongs in the distributed consistency fingerprint or equivalent startup
validation. Otherwise ranks can silently optimize different objectives.

Prefer full-coverage mechanisms, such as hashing a complete config dict, over
curated field lists when the whole config is relevant.

### Objective-Changing Fixes Need The Right Parity Test

If a distributed fix intentionally changes the multi-rank objective from
rank-dependent to rank-invariant, cross-version multi-rank metric parity is not
the right invariant. The expected checks are:

- Single-rank behavior is unchanged.
- Post-fix multi-rank values are identical across ranks where required.

For pure refactors, cross-version behavior should remain unchanged unless a
deliberate behavior change is documented.

### Hot-Path Cost Is A Correctness Concern At Scale

In per-step or per-token code, watch for:

- Unnecessary collectives.
- CPU/GPU syncs such as `.item()`.
- Repeated tensor allocations.
- O(rank squared) gather patterns.
- Device-less tensor construction.
- Duplicate expensive model calls on identical inputs.

Small overhead becomes experiment risk in long runs.

### Keep Execution Paths Literal

The main execution path should express the actual contract directly:

- Keep imports at module scope. An inline import used to evade dependency
  structure is a design defect; fix the dependency direction instead.
- Enforce an invariant once, at the boundary or owner that establishes it.
  Downstream hot paths should rely on that contract rather than revalidating it.
- Give stable typed inputs one parser. Do not add fallback parsing,
  compatibility branches, or permissive coercion without a demonstrated second
  input contract.
- Place tensors on their execution device when they are created or loaded.
  Do not repeat device transfers or introduce host synchronizations inside
  rollout and update loops.
- Emit one complete, stable result schema at every measurement step, including
  the final step. Missing fields conceal phase mismatches and complicate later
  analysis.

These rules do not prohibit validation. They locate it: untrusted data is
validated once when it enters the system; experiment code then runs against the
resulting explicit invariant.

## 12. Review Discipline

Use a distinct self-review pass for nontrivial changes. Treat it as a
deliberately skeptical pass, not as authority.

Scope the review to the intended diff and supporting context. Scratch files and
unrelated local changes usually dilute the review.

### Whole-Diff Structural Gate

Do not begin broad verification, launch an expensive experiment, or declare a
vertical slice complete until the entire new diff has passed a structural
audit. Reviewing only the last edited function is not sufficient. Re-read the
slice as if none of its current classes, helpers, fields, or output columns had
yet earned the right to exist.

The gate must answer all of the following:

- Representation: Does the in-memory and persisted shape match the domain, or
  is nested/stateful data being forced into duplicated rows, sentinels, or
  serialized side columns?
- Source of truth: Is each fact stored once, with counters, booleans, status,
  and summary metrics derived from that source instead of maintained in
  parallel?
- Ownership: Is there exactly one writer for every mutable state transition,
  and does validation live at the boundary that establishes the invariant?
- Execution: Are tensors created on their execution device, with only the
  required device transfer or host synchronization at an explicit boundary?
- Surface area: Can any helper, adapter, compatibility branch, field,
  dependency, or output column be deleted without moving real complexity to a
  second caller?
- Experiment contract: Are all behavior-affecting inputs recorded, are all
  emitted records complete, and can the requested measurements be derived
  without trusting duplicated state?

Negation, type, optional-value, and sentinel scans are diagnostics for this
gate, not a cosmetic rewrite target. Rejection checks at an untrusted boundary
are legitimate. Repeated `is None`, `not A`, type probing, or cooperating
booleans inside the execution path usually indicate a missing sum type, an
unnamed state machine, duplicate ownership, or a permissive input contract.
Fix that structure rather than spelling the same condition positively.

If a review round starts producing serial local patches, stop. Restate the
slice's natural representation, invariant owners, and state transitions from a
blank-file perspective, then rewrite the slice around those decisions. If the
next full-diff review finds another structural issue of the same class, do not
resume verification; return to design again.

In that pass, assess:

- Goal alignment: did the change solve the stated issue without scope drift?
- Refinement: is any added code defensive accretion?
- Functional regression risk: what behavior changed, deliberately or not?
- Scale readiness: distributed, batched, resumed, and large-run behavior.
- Comprehensiveness: side channels and edge cases.
- Merge readiness: would this land into an active experiment?

For each finding, classify before editing:

- REAL BUG: accept and fix minimally.
- HYPOTHETICAL: reject with the upstream invariant.
- ALREADY GUARANTEED: document the guarantee if useful.
- OVER-ENGINEERED: amend to the simpler root-cause fix.
- OUT OF SCOPE: record location, severity, and deferral reason.

Do not run broad verification while high- or medium-severity review findings are
still open. Review first, test after the diff has been reshaped.

If repeated review rounds keep surfacing the same severity class, stop and
return to design. More patching is unlikely to converge.

When consulting an external implementation, treat it as evidence about the
behavioral contract, not as a quality template. Trace which parts implement the
paper or specification and which parts are local scaffolding. Do not copy TODO
paths, debug branches, compatibility patches, or historical workarounds into a
new codebase.

## 13. Testing And Verification

### Test The Failure Line

Failure-path tests should inject the failure at the exact check the fix protects.

Avoid:

- Step-1 failures when testing rollback after mutation.
- Extreme hyperparameters to cause numerical blow-up.
- Tests that pass even if no mutation happened before failure.

Prefer:

- Monkeypatched methods.
- Call counters that fail after at least one successful mutation.
- Direct stubs that return NaN/Inf at the checked boundary.
- Assertions that the stub was actually reached.

### Update Wrong Tests

If an existing test encoded old wrong behavior, update the test to encode the
corrected behavior. Do not rewrite the fix to preserve a bad test.

### Never Weaken Tests To Pass

Tolerance widening, removing assertions, or marking deterministic failures as
flaky are not fixes. If the test is wrong, fix the test. If the test is right,
fix the code.

### Three-Fail Rule

If the same verification gate fails three times after fix attempts, stop. The
problem is probably design-stage or missing context.

## 14. Comments And Documentation

### Claims Must Name The Invariant

A correctness comment must say why the claim is true.

Avoid unsupported words like:

- safe
- robust
- handles
- acceptable
- precision
- cannot happen

Unless the comment also names the invariant, upstream guarantee, or test that
makes it true.

If you cannot complete "safe because ...", either strengthen the code or
downgrade the comment to a neutral description.

### Document Intentional Behavior Changes

When behavior changes deliberately, say so:

- What path changes.
- Why the old behavior was wrong or undocumented.
- Which happy path remains unchanged, if any.
- Which tests verify the new behavior.

Do not bury behavior changes inside "refactor" wording.

## 15. Anti-Pattern Catalog

Hard no unless there is a concrete, documented reason:

- Band-aids that patch symptoms instead of root cause.
- `assert` for runtime invariants in production or experiment code.
- Broad `try/except` that swallows experiment-defining failures.
- Inline imports to dodge dependency structure.
- Loose `hasattr` / `getattr` / duck-typing dispatch where an explicit contract
  exists.
- Regex-based completeness tests for registries.
- Canonicalization layers for stable typed inputs.
- Helpers or modules with one caller and no depth.
- Interfaces with one adapter.
- Sibling design options that only vary naming.
- Race-based ownership.
- Re-derived persisted state.
- Result-side precision casts in parity-sensitive code.
- Distributed reduction of pre-averaged means.
- Rank-local guards around collectives.
- Blind merge that lets sentinels overwrite real values.
- Undocumented heuristics preserved only because they existed.
- Comments that paraphrase intent instead of behavior.
- Durable specs that are brittle file tours or investigation transcripts.
- Horizontal rewrites with no end-to-end behavior slice.
- Asking the user questions that local context can answer.
- Deferring small residual sites after a multi-site refactor.
- Dismissing surfaced issues as "pre-existing" without fixing or documenting.

## 16. Handoff Discipline

For substantial work, leave enough context that the next reader does not need to
rediscover the same facts.

Record:

- The concrete issue fixed.
- The invariant now owning the behavior.
- The design options considered when non-obvious.
- What was intentionally skipped and why.
- What verification ran.
- What behavior changed on the happy path, if any.
- Remaining risks or future candidates.
- Domain terms, contracts, or rejected concepts that should survive refactors.

"Pre-existing" is not a dismissal. If an issue surfaces while context is loaded,
fix it or document an explicit deferral with severity and reason.

## 17. Short Checklist For Agents

Before coding:

- Have I read callers and callees?
- Can I state the failing path concretely?
- Do I know who owns the invariant?
- Is this change gated by a real bug or clear subsystem boundary?
- Have I considered deletion or relocation?
- Do I need a durable brief, or is that ceremony for this change?

While coding:

- Am I adding only load-bearing code?
- Are state transitions named?
- Is there one writer?
- Are side channels gated?
- Are comments verifiable?

Before verification:

- Has the tracked diff had a focused self-review pass?
- Did I classify findings before editing?
- Are behavior changes explicit?
- Do tests target the failure line?

Before handoff:

- Are acceptance criteria observable?
- Are skipped issues documented?
- Are durable non-goals or rejected ideas recorded by concept?
- Is the next reader able to understand why this shape exists?
