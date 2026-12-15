---
name: engineer-closed-loop-changes
description: Heavyweight build and repair loop for load-bearing features, multi-module slices, or recurring pipeline failures—traces the real caller-to-result path, builds the smallest complete slice, proves behavior at the real entry point, and gates on independent review. Use for load-bearing changes or when local patching fails and tests pass while the real pipeline fails; not for routine edits.
---

# Engineer Closed-Loop Changes

Work out the path the result actually takes before choosing any code structure. Code earns its place only when it is the smallest faithful implementation of the user's complete request along the real producer-to-consumer path.

Scale ceremony to risk. For a small, bounded, reversible edit: trace the path, make the change, run it for real, do a deletion pass, and stop (independent review is optional unless the repository requires it). Use the full loop below for load-bearing changes and recurring or cross-cutting defects.

Keep working notes in the conversation (or where the repository already designates). Do not create checklists, inventories, validators, or process files in the repository just to run this workflow. Put scratch probes outside the repository (`/tmp`, an external scratch folder, or a separate `git worktree`).

For work spanning subagents, interruptions, compaction, or sessions, pair with `orchestrate-closed-loop-work` if available.

## 1. Pin down the whole request

Before picking files, collect every active requirement from:
- the user's request plus later decisions and corrections (a correction replaces an earlier choice; silence does not);
- governing repository docs (`AGENTS.md`, tool instructions, design docs);
- real callers and consumers, the original producer of each value (including installed dependency source), and facts observed by running the code.

Account for every requirement: deliver it now, name where deferred work belongs (never silently dropping it or scaffolding placeholders now), take conflicts back to the user, or note anything the user withdrew. Plans, tests, fixtures, comments, and field names are not sources of truth—trace through them to whoever defines the value.

## 2. Trace the real path

Describe the full execution in plain language before choosing types, helpers, or modules:

```text
real caller → accepted inputs → transformations → candidate state/artifact
  → validation or framework result → commit → result the consumer sees
```

Walk backward from the result and forward from the real entry point until they meet. Scope work to everything that can affect the result, regardless of directory; nearby code with its own independent output is out of scope.

Before choosing a shape, check the repository's ownership map, existing helpers and idioms, and recent `git log` history on touched files. Reuse sound established patterns rather than inventing parallel ones (never copy broken workarounds or legacy rot into new code). If the seam has accumulated repeated recent fixes or fitting the requirement onto the current model forces mode flags, special cases, or cross-module glue, land a pinned preparatory reshape (or redesign the owning abstraction) first instead of bolting on.

Preserve every property the consumer relies on:
- identity and join keys (an identifier means only what its producer established);
- units, meaning, counts, order, grouping, and allowed aggregations;
- failure semantics, ownership, publication point, lifetimes, clocks, and execution boundaries;
- resource cost at real I/O and collection boundaries.

Make cross-step state and feedback explicit owned state rather than smuggling it through callback order, back-references, "last seen" fields, or optional collaborators.

When a genuine gap or load-bearing detail remains unknown after reading the owner, call path, and installed dependency source—and running a distinguishing probe—**stop and ask** to resolve it rather than filling the gap with imagined complexity, fallback branches, or guards. Resolve unrealistic or out-of-envelope scenarios with a stated operating assumption (adding one loud fail-fast boundary check only if crossing it fails silently or breaches trust), not speculative handling code.

## 3. Choose the simplest structure that fits the path

Move down this list only under present pressure:

1. literal or local variable
2. named pure function: names a coherent transformation or keeps flow flat and readable
3. immutable record: values genuinely cross a boundary together
4. stateful object: real identity, mutable state, or resource lifecycle
5. separate file: distinct owner, lifecycle, or independently consumed result
6. shared interface or port: a second in-process variant runs today, or a single external/remote boundary needs isolation to keep core domain logic pure and testable

Keep pure domain logic separate from outer I/O and orchestration from the first slice, translating storage or third-party SDK records into domain types at the boundary. Build one complete form first, skipping backward compatibility unless explicitly requested or declared in project contracts; add variants, flags, or extra behaviors only when a real caller or agreed requirement needs them (note useful extra ideas at handoff instead of slipping them into the diff).

Quality words select between designs the path already needs; they never justify extra machinery—never invoke "robust", "scalable", or "extensible" to add unrequested hooks, flags, or layers.

## 4. Freeze the check before writing code

Before editing production code, write down:
- the outcome the real consumer (a user command, downstream job, or published artifact—not just a test) should see, in the user's words, along with the prior behavior or capability that must stay intact;
- an oracle derived independently of the implementation, plus one realistic wrong implementation the check must reject (for scope or design decisions, also name a realistic underbuild and overbuild);
- the exact command, working directory, and environment that will prove it.

Run the existing failing path first when possible. Derive cases from real producer/consumer variation. When evidence and code disagree, find which one is wrong before editing source.

## 5. Implement one complete vertical slice

Change the smallest coherent vertical set of files that delivers a working path end to end, and never leave the tree half-changed between reviews. Exercise the real entry point early, then confirm:
- **required change:** expected result appears, and the named wrong implementation would fail;
- **existing behavior intact:** prior behavior, identity, meaning, state, and resource bounds hold, without weakening or deleting frozen checks or assertions to turn verification green;
- **reachability and scope:** every kept construct runs and nothing was built beyond the agreed scope or stated operating assumptions (no unrequested extras or compatibility shims);
- **deletion pass:** walk every new layer, wrapper, helper, branch, edge-case handler, optional default, error handler, and cleanup path against actual callers, agreed scope, and value states. Keep hard external and security boundary checks, and delete, inline, or merge speculative internal guards, out-of-envelope branches, unneeded indirection, split ownership, or unreachable state whenever evidence, real boundaries, ownership, meaning, and single-pass readability hold.

Run the repository's linters and typecheckers, inspect the diff for net additions of internal defensive guards, internal optionals, broad exception handlers, or private reach-throughs, and update the repository's architecture or ownership map when owners or boundaries move. Keep scratch experiments outside the repository.

## 6. Independent review

The author never admits their own load-bearing change. Dispatch a fresh read-only non-author reviewer on the exact code (commit SHA when committed, or the reviewed diff/files; any later edit invalidates admission)—using the repository's `independent-reviewer` brief if present, and otherwise checking target fidelity, symmetrical overbuild and operating-assumption discipline, failing evidence, ownership, and whole-system fit for an explicit `ADMIT` or `HOLD` verdict. Never pre-judge findings in the dispatch (no *"do not flag X"*).

For major scope or architecture decisions, run the reviewer's **blind stage** first—giving it only the raw request, governing docs, and pre-change code while withholding your plan, diff, tests, and rationale—and only then share the change and evidence.

- Verify every finding against actual code and callers before editing, pushing back with technical evidence rather than agreeing blindly when a suggestion is wrong or out of scope. Across repair rounds, hold all agreed requirements, prior constraints, and rejected approaches intact—never silently drop working substance or over-correct 180° to satisfy the latest comment.
- Prefer removing or simplifying over adding machinery, and escalate out-of-slice or product-decision findings to the user instead of patching locally. A reviewer who drafted exact replacement code for a repair cannot review that fix—dispatch a different fresh reviewer. If a patch–undo cycle appears or review still uncovers structural or behavioral defects after 2–3 rounds, stop patching locally—record the verified facts learned and rethink the design from the raw requirement.
- `ADMIT` permits the next step only (it never certifies untested integration, scale, or research claims). After `ADMIT`, run the exact admitted code at the real consumer if code changed since the last real run or consumer execution was deferred.

## 7. Report

Hand back: what changed (citing the commit SHA or reviewed diff), exact commands run and literal outputs, evidence that prior behavior held, what was deleted or simplified, failures and `NOT RUN` paths, explicit deferrals, and the claim this work supports plus its limits.
