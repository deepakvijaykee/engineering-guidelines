---
name: engineer-closed-loop-changes
description: Heavyweight build/repair/refactor loop that traces the real caller-to-result path before writing code, then implements the smallest faithful slice with independent subagent review and evidence from the real entry point. Use when the user asks for closed-loop engineering or this skill by name, or after earlier fixes have already failed in ways local patching did not solve. Signs of that include a defect that keeps coming back, a patch-undo cycle, tests passing while the real pipeline fails, or architecture drifting from the goal. Not for routine edits, features, or refactors that are going fine.
---

# Engineer Closed-Loop Changes

Work out the path the result actually takes before choosing any code structure. Code is justified only when it is the smallest faithful implementation of the user's complete request along the real producer-to-consumer path.

Scale the ceremony to the risk. For a small, bounded change: understand the path, make the change, run it for real, and stop; independent review (step 6) is then optional unless the repo requires it. Use the full loop below for load-bearing work (where getting it wrong breaks something downstream) and for recurring or cross-cutting problems.

Keep working notes in the conversation (or in a location the repo already designates). Do not create checklists, inventories, validators, or scaffolding in the repo just to run this process. Put scratch experiments outside the repo: a scratch directory outside the workspace, `/tmp`, or a separate `git worktree`.

**Terms.**
- **Real consumer:** whatever actually uses the result—a user-facing command, a downstream job, or a published artifact—not a test written for the change.
- **Oracle:** an expected result derived independently of the implementation.
- **Underbuild:** a plausible version that silently drops a requirement.
- **Overbuild:** a version that produces the result but adds behavior or structure nobody asked for.
- **Frozen:** written down before implementation and not edited afterward to fit the result.
- **Executable file:** source, script, or config that changes what runs.
- **Approval (`ADMIT` / `HOLD`):** a non-author reviewer's verdict on an exact version.

For work spanning subagents, interruptions, context compaction, or sessions, also use `orchestrate-closed-loop-work` if it is available. It owns continuity records, handoffs, and pauses; this skill owns the engineering.

## 1. Pin down the whole request

Before picking files, collect every active requirement from:

- the user's request plus every later decision and correction (a later correction replaces the earlier choice; silence does not);
- governing docs and instructions in the repo (`AGENTS.md`, any tool-specific instructions file, design docs);
- the real callers and consumers of the code;
- the original producer of each value, including installed dependency source when behavior depends on it;
- facts established by actually running the code.

Give every requirement one of four statuses: delivered by this slice, deferred to a named later slice, in conflict with another stated requirement (take that back to the user), or explicitly withdrawn by the user. "Not in this slice" defers a requirement; it never deletes it. A deferred requirement gets no placeholder code now.

Plans, tests, fixtures, comments, field names, and earlier reviews are not the source of truth. Trace through them to whoever actually defines the value and what it means. Data that looks right does not prove what it is for.

## 2. Trace the real path

Describe the full execution in plain language before choosing types, helpers, or modules:

```text
real caller → accepted inputs → transformations → candidate state/artifact
  → validation or framework result → commit → result the consumer sees
```

Walk backward from the result and forward from the real entry point until the two meet. Scope the work to everything that can affect the result, regardless of directory or whether something is labeled "auxiliary". Nearby code with its own independent output is out of scope.

For each important value or transformation, keep every property the consumer relies on:

- identity and join keys
- units, meaning, and counts
- order, grouping, and allowed aggregations
- what failure means
- who owns it and where it is published
- lifetime, clock, and where it runs (process, device, host)
- resource cost at real I/O, device, and collection boundaries

Drop or aggregate a property only when its owner or consumer permits it. This catches code that reaches the right output shape while quietly losing detail—for example, grouping records by a coarser key than the consumer needs, or rebuilding a full column inside a per-row loop.

An identifier means only what its producer established. Do not let a field name or incidental uniqueness promote a narrow key into a broad identity.

Classify each piece of state: immutable input, value local to one step, state committed across steps, or derived output/evidence. When a value must feed back into a later iteration, make that an explicit saved state with a clear owner. Do not smuggle it through hidden channels like callback order, back-references between objects, "last seen" fields, or optional collaborators; those create feedback loops nobody can see.

When a load-bearing detail is still unknown after reading the owner, the call path, and installed dependency source—and running a distinguishing probe—**stop and ask**. Do not paper over it with a fallback, flag, or guard.

Before calling the trace complete, check each consumed output once more. Name what the next consumer sees and a realistic way it could be wrong. Map that to evidence that separates the two, or mark it explicitly as untested.

## 3. Choose the simplest structure that fits the path

Use the simplest construct that expresses the proven path, moving down this list only under present pressure:

1. literal or local variable
2. named pure function: names a coherent transformation or makes the flow easier to read
3. immutable record: values genuinely cross a boundary together
4. stateful object: real identity, mutable state, or resource lifecycle
5. separate file: distinct owner, lifecycle, or independently consumed result
6. shared interface or registry: a second implementation actually runs today

Every construct must map to a step in the path, a state owner, a boundary, or an evidence consumer; anything else is leftover from exploration. Challenge the finished code by trying to delete, inline, or merge layers in a scratch copy, and keep the smaller version whenever ownership, meaning, evidence, and readability hold. A pass-through layer can have callers and still be unearned.

Do not encode anticipated needs as flags, optional objects, config fields, persisted state, or compatibility branches. Build one complete form first. Add a variant when a real caller needs it.

Quality words select between designs the path already needs; they do not justify extra machinery:

| Word | Means only |
|---|---|
| correct | the result has the exact required meaning |
| robust | failures actually observed at trust boundaries have owned handling |
| scalable | work, memory, and I/O fit the real data sizes and runtime layout |
| simple | no simpler construct satisfies the same path |
| extensible | a real future variant can be added locally, without dormant branches now |

## 4. Freeze the check before writing code

Write down, before production code:

- the outcome the consumer should see, in the user's words;
- an oracle derived independently of the implementation;
- a realistic **underbuild**: a plausible version that silently drops a requirement;
- a realistic **overbuild**: a version that gets the result through unrequested behavior or machinery;
- the exact command, working directory, and environment that will prove it.

Run the existing failing path first when possible so you have seen it fail. Derive test cases from how real producers and consumers vary, not from made-up examples. Compare what the consumer actually uses, not internal structure or formatting. The oracle can be wrong too: when evidence and code disagree, find which one is at fault before changing source. Run every new check at least once, and report which of its cases actually executed (for example, which assertions ran before a failure).

## 5. Implement one complete slice

Change one executable file at a time, and get each version reviewed (step 6) before the next change. When several files must change together to stay coherent (an interface and its callers, say), treat that set as one unit and review it as one diff. Do not leave the tree in a half-changed state between reviews. Exercise the real entry point early, then confirm:

- **required change:** the expected result now appears, and the underbuild would fail;
- **existing behavior preserved:** previously working behavior still works;
- **consumer properties intact:** identity, meaning, state, and resource limits survive every step;
- **reachability:** every construct you kept actually runs;
- **scope:** the overbuild is absent;
- **deletion pass:** nothing can be deleted, inlined, or merged without losing a real distinction.

Run the repository's linter/typechecker (for example `ruff`, `pyright`, `eslint`, or `clippy`) and review the diff for net structural drift; any increase in optionals, `None`-checks, broad exception handlers, or private reach-throughs needs a traced justification or a restructure.

Use scratch copies for "what if I remove this" experiments; never let them become part of the codebase.

## 6. Independent review

The author never approves their own change. After each executable change (one file or one coherent unit), have a reviewer who did not write it check that exact version (cite the diff or `git hash-object`). Use a fresh non-author subagent (with the `independent-reviewer` or `code-reviewer` role brief) or, if your coding tool does not support subagents, a fresh session.

For a load-bearing scope or architecture decision, review in two stages:

1. **Blind reconstruction.** Give the reviewer the raw request and corrections, governing docs, the unmodified producer and real consumer, and observed facts—*not* your plan, code, tests, or rationale. Point it at the pre-change code (`git show <base>:path`, or a separate read-only checkout / `git worktree` created before your edits). Tell it which paths it must not read, and ask it to list every file it opened. Nothing enforces this, so check the list. It returns its own path trace, requirement list, underbuild, and overbuild.
2. **Comparison.** Then show it the full diff, tests, and evidence. It compares the two constructions and checks that consumer properties hold and nothing extra remains.

The reviewer returns `ADMIT` or `HOLD` for that exact version. `ADMIT` permits the next step only. It does not certify untested integration, scale, or scientific validity, and a later whole-system review can still `HOLD` for missed requirements.

Reviewers verify; they do not originate scope, architecture, or the next slice. A `HOLD` becomes repair work only once it names:

- the violated requirement, with its owner;
- a consequence the consumer can reach;
- the cause;
- the earliest place it can be fixed;
- a counterexample that separates the fixed path from the broken one.

A `HOLD` missing any of these is a hypothesis: send it back to the reviewer to complete, or investigate it yourself, before changing code. If the fix belongs outside the current file or unit, return it to the user (or whoever is coordinating the work) instead of patching locally. A repair the reviewer prescribed must be reviewed by a *different* fresh reviewer.

After approval, run the exact approved version at the real consumer. Any later edit invalidates the approval.

If the user or a reviewer points out a patch–undo cycle, stop editing. Go back to the raw requirement and the earliest step where the path diverged. Do not add a rule for the symptom or swing to the opposite extreme.

## 7. Report

Hand back:

- the final approved and executed versions;
- the commands you ran and their literal results;
- the oracle and underbuild/overbuild outcomes;
- evidence that prior behavior and consumer properties held;
- deletion and inlining attempts;
- side effects, failures, and anything skipped (`NOT RUN`);
- deferred requirements and where they will be delivered;
- the narrow claim this work supports, and its limits.

Local completion is not global completion; say plainly what remains.
