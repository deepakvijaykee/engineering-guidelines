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

Give each requirement one status: delivered now, deferred to a named later slice (never silently dropped, and gets no placeholder code now), in conflict (take back to the user), or withdrawn by the user. Plans, tests, fixtures, comments, and field names are not sources of truth—trace through them to whoever defines the value.

## 2. Trace the real path

Describe the full execution in plain language before choosing types, helpers, or modules:

```text
real caller → accepted inputs → transformations → candidate state/artifact
  → validation or framework result → commit → result the consumer sees
```

Walk backward from the result and forward from the real entry point until they meet. Scope work to everything that can affect the result, regardless of directory; nearby code with its own independent output is out of scope.

Preserve every property the consumer relies on:
- identity and join keys (an identifier means only what its producer established);
- units, meaning, counts, order, grouping, and allowed aggregations;
- failure semantics, ownership, publication point, lifetimes, clocks, and execution boundaries;
- resource cost at real I/O and collection boundaries.

Classify each piece of state as immutable input, step-local value, committed cross-step state, or derived output. Make cross-step feedback explicit owned state rather than smuggling it through callback order, back-references, "last seen" fields, or optional collaborators.

When a load-bearing detail remains unknown after reading the owner, call path, and installed dependency source—and running a distinguishing probe—**stop and ask**. Never paper over it with a fallback, flag, or guard.

## 3. Choose the simplest structure that fits the path

Move down this list only under present pressure:

1. literal or local variable
2. named pure function: names a coherent transformation or keeps flow flat and readable
3. immutable record: values genuinely cross a boundary together
4. stateful object: real identity, mutable state, or resource lifecycle
5. separate file: distinct owner, lifecycle, or independently consumed result
6. shared interface or port: a second in-process variant runs today, or a single external/remote boundary needs isolation to keep core domain logic pure and testable

Build one complete form first; add variants, flags, or compatibility branches only when a real caller needs them.

Quality words select between designs the path already needs; they never justify extra machinery: **correct** (exact required meaning), **robust** (real trust-boundary failures have owned, typed handling), **scalable** (work, memory, and I/O fit real scale), **simple** (no simpler construct meets the same path and readability bar), and **extensible** (a future variant can be added locally, without dormant branches now).

## 4. Freeze the check before writing code

Before editing production code, write down:
- the outcome the real consumer (a user command, downstream job, or published artifact—not just a test) should see, in the user's words, along with the prior behavior or capability that must stay intact;
- an oracle derived independently of the implementation;
- one realistic **underbuild** (drops a requirement) and one realistic **overbuild** (adds unrequested machinery);
- the exact command, working directory, and environment that will prove it.

Run the existing failing path first when possible. Derive cases from real producer/consumer variation. When evidence and code disagree, find which one is wrong before editing source.

## 5. Implement one complete vertical slice

Change the smallest coherent vertical set of files that delivers a working path end to end, and never leave the tree half-changed between reviews. Exercise the real entry point early, then confirm:
- **required change:** expected result appears, and the underbuild would fail;
- **existing behavior intact:** prior behavior, identity, meaning, state, and resource bounds hold, without weakening or deleting frozen checks or assertions to turn verification green;
- **reachability and scope:** every kept construct runs and the overbuild is absent;
- **deletion pass:** walk every new layer, wrapper, helper, branch, optional default, error handler, and cleanup path against actual callers and value states—deleting, inlining, or merging any unneeded indirection, split ownership, or unreachable state whenever evidence, real boundaries, ownership, meaning, and single-pass readability hold.

Run the repository's linters and typecheckers and inspect the diff for net additions of internal defensive guards, internal optionals, broad exception handlers, or private reach-throughs. Keep scratch experiments outside the repository.

## 6. Independent review

The author never admits their own load-bearing change. Have a fresh read-only non-author reviewer review that exact version—citing the commit SHA, or file hashes such as `git hash-object` for uncommitted edits—using the repository's `independent-reviewer` brief if present (otherwise checking target fidelity, evidence, ownership, and whole-system fit).

For major scope or architecture decisions, run the reviewer's **blind stage** first before sharing your plan, code, tests, or rationale. Point the reviewer at pre-change code via `git show <base>:<path>` or a disposable `git worktree` at `<base>` (removing the worktree afterward), check which files it opened, and only then share the diff and evidence.

- `ADMIT` permits the next step only—it does not certify untested integration, scale, or research claims. Reviewers verify; they do not originate scope, architecture, or the next slice. Never pre-judge findings in a reviewer dispatch (no *"do not flag X"*).
- A `HOLD` becomes repair work when it names a missing load-bearing input, incomprehension, or a violated invariant with a producer-to-consumer trace **or** a distinguishing counterexample; otherwise ask the reviewer to clarify or complete it before editing. Verify each claim against actual code and callers before implementing, pushing back with technical evidence rather than agreeing blindly when a suggestion is wrong or unused.
- When fixing a finding, prefer removing or simplifying over adding machinery. Escalate findings outside the current slice or dependent on an ambiguous product decision to the user instead of patching locally. If the reviewer prescribed exact replacement code, have a *different* fresh reviewer review the repair. If a patch–undo cycle appears or review still uncovers structural or behavioral defects after 2–3 rounds, stop patching locally—record the verified facts learned and rethink the design from the raw requirement.
- After `ADMIT`, run the exact admitted version at the real consumer if code changed since the last real run or consumer execution was deferred (any later edit invalidates admission).

## 7. Report

Hand back: the final admitted and executed versions; exact commands run and literal outputs; oracle and underbuild/overbuild outcomes; evidence that prior behavior held; deletion and inlining attempts; side effects, failures, and `NOT RUN` paths; deferred requirements and where they belong; and the narrow claim this work supports plus its limits.
