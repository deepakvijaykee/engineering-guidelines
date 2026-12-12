---
name: engineer-closed-loop-changes
description: Heavyweight build, repair, and refactor loop for load-bearing or recurring changes—traces the real caller-to-result path, builds the smallest complete slice, proves behavior at the real entry point, and gates on independent review. Use when local patching has failed, defects recur, or tests pass while the real pipeline fails; not for routine edits.
---

# Engineer Closed-Loop Changes

Work out the path the result actually takes before choosing any code structure. Code is justified only when it is the smallest faithful implementation of the user's complete request along the real producer-to-consumer path.

Scale the ceremony to the risk. For a small, bounded, reversible change: understand the path, make the change, run it for real, do a deletion pass, and stop; independent review (step 6) is optional unless the repository requires it. Use the full loop below for load-bearing work (where getting it wrong breaks something downstream) and for recurring or cross-cutting problems.

Keep working notes in the conversation (or in a location the repository already designates). Do not create checklists, inventories, validators, or scaffolding in the repository just to run this process. Put scratch experiments outside the repository (`/tmp`, an external scratch directory, or a separate `git worktree`).

**Key terms:** **real consumer** = whatever actually uses the result (a user command, downstream job, or published artifact, not a test); **oracle** = expected result derived independently of the implementation; **underbuild / overbuild** = a plausible version that drops a requirement / adds unrequested machinery; **frozen** = recorded before coding and not edited to fit results; **admission (`ADMIT` / `HOLD`)** = a non-author reviewer's verdict on an exact version.

For work spanning subagents, interruptions, compaction, or sessions, pair with `orchestrate-closed-loop-work` if available.

## 1. Pin down the whole request

Before picking files, collect every active requirement from:
- the user's request plus later decisions and corrections (a correction replaces an earlier choice; silence does not);
- governing repository docs (`AGENTS.md`, tool instructions, design docs);
- the real callers and consumers, the original producer of each value (including installed dependency source), and facts observed by running the code.

Give every requirement one status: delivered by this slice, deferred to a named later slice (never deleted, and gets no placeholder code now), in conflict (take back to the user), or withdrawn by the user. Plans, tests, fixtures, comments, and field names are not sources of truth—trace through them to whoever defines the value.

## 2. Trace the real path

Describe the full execution in plain language before choosing types, helpers, or modules:

```text
real caller → accepted inputs → transformations → candidate state/artifact
  → validation or framework result → commit → result the consumer sees
```

Walk backward from the result and forward from the real entry point until they meet. Scope the work to everything that can affect the result, regardless of directory; nearby code with its own independent output is out of scope.

Preserve every property the consumer relies on—identity and join keys; units, meaning, and counts; order, grouping, and allowed aggregations; failure semantics; ownership and publication point; lifetime, clock, and execution boundary; and resource cost at real I/O and collection boundaries. Drop or aggregate a property only when its owner or consumer permits it. An identifier means only what its producer established.

Classify each piece of state: immutable input, value local to one step, state committed across steps, or derived output. Make cross-step feedback an explicit owned state rather than smuggling it through callback order, back-references, "last seen" fields, or optional collaborators.

When a load-bearing detail remains unknown after reading the owner, call path, and installed dependency source—and running a distinguishing probe—**stop and ask**. Never paper over it with a fallback, flag, or guard. Before closing the trace, name what the next consumer sees, one realistic way it could be wrong, and the check that separates them (or mark it untested).

## 3. Choose the simplest structure that fits the path

Move down this list only under present pressure:

1. literal or local variable
2. named pure function: names a coherent transformation or keeps flow flat and readable
3. immutable record: values genuinely cross a boundary together
4. stateful object: real identity, mutable state, or resource lifecycle
5. separate file: distinct owner, lifecycle, or independently consumed result
6. shared interface or port: a second in-process variant runs today, or a single external/remote/I/O boundary needs isolation to keep core domain logic pure and testable

Challenge the finished code by trying to delete, inline, or merge layers in a scratch copy, and keep the smaller version whenever ownership, meaning, evidence, and single-pass human readability hold. Build one complete form first; add variants, flags, or compatibility branches only when a real caller needs them.

Quality words select between designs the path already needs; they never justify extra machinery:
- **correct:** result has the exact required meaning
- **robust:** real trust-boundary failures have owned, typed handling
- **scalable:** work, memory, and I/O fit real data sizes and runtime layout
- **simple:** no simpler construct satisfies the same path and readability bar
- **extensible:** a future variant can be added locally, without dormant branches now

## 4. Freeze the check before writing code

Record before production code: the outcome the consumer should see (in the user's words), an independent oracle, a realistic **underbuild** and **overbuild**, and the exact command, working directory, and environment that will prove it.

Run the existing failing path first when possible. Derive cases from real producer/consumer variation and compare what the consumer actually uses. When evidence and code disagree, find which one is wrong before editing source. Run every new check and report which cases actually executed.

## 5. Implement one complete slice

Change one coherent unit at a time (one file, or the minimal set of files that must change together to stay coherent) and never leave the tree half-changed between reviews. Exercise the real entry point early, then confirm:
- **required change:** expected result appears, and the underbuild would fail;
- **existing behavior and consumer properties intact:** prior behavior, identity, meaning, state, and resource bounds hold;
- **reachability and scope:** every kept construct runs and the overbuild is absent;
- **deletion pass:** nothing can be deleted, inlined, or merged without losing a real distinction or readability.

Run the repository's linters and typecheckers and inspect the diff for net structural drift (internal defensive guards/optionals, broad exception handlers, or private reach-throughs). Keep "what if I remove this" experiments in scratch copies outside the codebase.

## 6. Independent review

The author never admits their own load-bearing change. Have a fresh non-author reviewer (using the `independent-reviewer` brief in a subagent or fresh session) review that exact version (cite diff or `git hash-object`).

For major scope or architecture decisions, run the reviewer's **blind stage** first (pointing it at pre-change code via a disposable `git worktree` at `<base>` or `git show <base>:path`, withholding your plan, code, tests, and rationale, and verifying the list of files it opened), then share the diff and evidence for comparison.

`ADMIT` permits the next step only—it does not certify untested integration, scale, or scientific validity, and a later whole-system review can still `HOLD` for missed requirements. Reviewers verify; they do not originate scope, architecture, or the next slice. A `HOLD` becomes repair work only when it names the violated requirement and owner, a reachable consumer consequence, the root cause, the earliest owner-level repair, and a distinguishing counterexample; otherwise send it back to complete or investigate before editing. If the fix belongs outside the current unit, escalate to the user or coordinator instead of patching locally. If the reviewer prescribed exact replacement code, have a *different* fresh reviewer review the repair.

After `ADMIT`, run the exact admitted version at the real consumer (any later edit invalidates admission). If a patch–undo cycle appears, stop editing and return to the raw requirement and earliest divergence.

## 7. Report

Hand back: the final admitted and executed versions; exact commands run and literal results; oracle and underbuild/overbuild outcomes; evidence that prior behavior and consumer properties held; deletion and inlining attempts; side effects, failures, and `NOT RUN` paths; deferred requirements and where they belong; and the narrow claim this work supports plus its limits.
