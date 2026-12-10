---
name: engineer-closed-loop-changes
description: Heavyweight build/repair/refactor loop that traces the real caller-to-result path before writing code, then implements the smallest faithful slice with independent subagent review and evidence from the real entry point. Use when the user asks for closed-loop engineering or this skill by name, or after earlier fixes have already failed in ways local patching didn't solve. Signs of that include a defect that keeps coming back, a patch-undo cycle, tests passing while the real pipeline fails, or architecture drifting from the goal. Not for routine edits, features, or refactors that are going fine.
---

# Engineer Closed-Loop Changes

Work out the path the result actually takes before choosing any code structure. Code is justified only when it is the smallest faithful implementation of the user's complete request along the real producer-to-consumer path.

Scale the ceremony to the risk. For a small, bounded change: understand the path, make the change, run it for real, and stop; independent review (step 6) is then optional unless the repo requires it. The full loop below is for load-bearing work, where getting it wrong breaks something downstream, and for recurring or cross-cutting work.

Keep your working notes in the conversation (or a project location the repo already designates). Don't create checklists, inventories, validators, or scaffolding in the repo just to run this process. Put scratch experiments outside the repo: a scratch directory outside the workspace, `/tmp`, or a separate `git worktree`.

**Terms.**
- **Real consumer:** whatever actually uses the result, such as a user-facing command, a downstream job, or a published artifact. It is not a test written for the change.
- **Oracle:** an expected result derived independently of the implementation.
- **Underbuild:** a plausible version that silently drops a requirement.
- **Overbuild:** a version that produces the result but adds behavior or structure nobody asked for.
- **Frozen:** written down before implementation and not edited afterward to fit the result.
- **Executable file:** source, script, or config that changes what runs.
- **Admission:** a non-author reviewer's `ADMIT` verdict on an exact version.

For work spanning subagents, interruptions, context compaction, or sessions, also use the `orchestrate-closed-loop-work` skill if it's available. It owns continuity records, handoffs, and pauses; this skill owns the engineering.

## 1. Pin down the whole request

Before picking files, collect every active obligation from:

- the user's request plus every later decision and correction (a later correction replaces the earlier choice; silence does not);
- governing docs and instructions in the repo (`AGENTS.md`, any tool-specific instructions file, design docs);
- the real callers and consumers of the code;
- the original producer of each value, including installed dependency source when behavior depends on it;
- facts established by actually running things.

Give every obligation one of four statuses: delivered by this slice, deferred to a named later slice, in conflict with another stated requirement (take that back to the user), or explicitly withdrawn by the user. "Not in this slice" defers an obligation; it never deletes it. A deferred obligation gets no placeholder code now.

Plans, tests, fixtures, comments, field names, and earlier reviews are not the source of meaning. Trace through them to whoever actually defines the value and what it means. Data that looks right doesn't prove what it's for.

## 2. Trace the causal path

Describe the full execution in plain language before choosing types, helpers, or modules:

```text
real caller → accepted inputs → transformations → candidate state/artifact
  → validation or framework result → commit → result the consumer sees
```

Walk backward from the result and forward from the real entry point until the two meet. Scope the work to everything that can affect the result, regardless of directory or whether something is labeled "auxiliary". Nearby code with its own independent output is out of scope.

For each important value or transformation, keep every dimension the consumer relies on:

- identity and join keys
- units, meaning, and cardinality
- order, grouping, and which aggregations are allowed
- what failure means
- who owns it and where it is published
- lifetime, clock, and topology (process, device, host)
- resource cost at real I/O, device, and collection boundaries

Drop or aggregate a dimension only when its owner or consumer permits it. This rule catches implementations that reach the right place but lose information, e.g. grouping records by one key when the consumer needs a finer key, or rebuilding a full column inside a per-row loop.

An identifier means only what its producer established. Don't let a field name or a uniqueness property promote a narrow key into a broad identity.

Classify each piece of state: immutable input, value local to one step, state committed across steps, or derived output/evidence. When a value must feed back into a later iteration, make that an explicit saved state with a clear owner. Don't smuggle it through hidden channels such as callback order, back-references between objects, "last seen" fields, or optional collaborators; those create feedback loops nobody can see.

When the meaning of a load-bearing edge is still unknown after reading the owner, the call path, the installed source, and running a distinguishing probe, **stop and ask**. Don't paper over it with a fallback, flag, or guard.

Before calling the trace complete, go over each consumed output once more. Name what the next consumer observes and a realistic way it could be wrong. Then map that to evidence that would tell the two apart, or mark it explicitly as untested.

## 3. Derive the representation from the path

Use the least powerful construct that expresses the proven path, and move down this list only under present pressure:

1. literal or local variable
2. named pure function: it names a coherent transformation or makes the flow easier to follow
3. immutable record: values really cross a boundary together
4. stateful object: there is real identity, mutable state, or lifecycle
5. separate file: distinct owner, lifecycle, or independently consumed result
6. shared interface or registry: a second implementation actually runs today

Every construct must map to a step in the path, a state owner, a boundary, or an evidence consumer; anything else is leftover from exploration. Challenge the finished result by contraction: try inlining or merging layers in a scratch copy, and keep the smaller version if ownership, meaning, evidence, and readability survive. A pass-through layer can have callers and still be unearned.

Don't encode anticipated needs as flags, optional objects, config fields, persisted state, or compatibility branches. Build one complete form first. Add a variant when a real caller needs it.

Quality words select between implementations the path already needs; they don't justify extra machinery:

| Word | Means only |
|------|------------|
| correct | the result has the exact required meaning |
| robust | failures actually observed at trust boundaries have owned handling |
| scalable | work/memory/I/O fit the real cardinality and topology |
| simple | no weaker construct satisfies the same path |
| extensible | a real future variant can be added locally, without dormant branches now |

## 4. Freeze evidence before writing code

Write down, before production code:

- the outcome the consumer should see, in the user's words;
- an oracle derived independently of the implementation;
- a realistic **underbuild**: a plausible version that loses an obligation;
- a realistic **overbuild**: a version that gets the result but adds behavior or structure nobody owns;
- the exact command, working directory, and environment that will demonstrate it.

Run the existing failing path first when possible, so you've seen it fail. Derive test cases from how the real producers and consumers vary, not from a list of made-up examples. Compare what the consumer actually uses, not internal structure or formatting. The oracle can be wrong too: when evidence and code disagree, find which one is at fault before changing source. Run every new check at least once, and report which of its cases actually executed (e.g., which assertions were reached before a failure).

## 5. Implement one complete slice

Change one executable file at a time, and get each version reviewed (step 6) before the next change. When several files must change together to stay coherent (an interface and its callers, say), treat that set as one unit: review it as one diff. Don't leave the tree in a half-changed state between reviews. Exercise the real entry point early. Then confirm:

- **delta**: the required result now appears, and the underbuild would fail;
- **preservation**: previously working behavior still works;
- **conservation**: identity, meaning, state, and resource dimensions survive each step;
- **reachability**: every construct you kept actually runs;
- **scope**: the overbuild is absent;
- **contraction**: nothing can be inlined or merged without losing a real distinction.

Run the repository's linter/typechecker (for example `ruff`, `pyright`, `eslint`, or `clippy`) and review the diff for net structural drift; any increase in optionals, `None`-comparisons, broad exception handlers, or private reach-throughs needs a traced justification or a restructure.

Use scratch copies for "what if I remove this" experiments; never let them become part of the codebase.

## 6. Independent review

The author never approves their own change. After each executable change (one file or one coherent unit), have a reviewer who didn't write it check that exact version (cite the diff or `git hash-object`). Use a fresh non-author subagent (with the `independent-reviewer` or `code-reviewer` role brief) or, if your coding tool does not support subagents, a fresh session.

For a load-bearing scope or architecture decision, review in two stages:

1. **Blind reconstruction.** Give the reviewer the raw request and corrections, governing docs, the unmodified producer and real consumer, and observed facts, but *not* your plan, code, tests, or rationale. Point it at the pre-change code (`git show <base>:path`, or a separate read-only checkout / `git worktree` created before your edits). Tell it which paths it must not read, and ask it to list the files it read. Nothing enforces this, so check the list. It returns its own causal path, obligation map, underbuild, and overbuild.
2. **Comparison.** Then show it the full diff, tests, and evidence. It compares the two constructions and checks conservation and contraction.

The reviewer returns `ADMIT` or `HOLD` for that exact version. `ADMIT` permits the next step only. It doesn't certify untested integration, scale, or scientific validity, and a later cumulative review can still `HOLD` for underbuild.

Reviewers verify; they don't originate scope, architecture, or the next increment. A `HOLD` becomes repair work only once it names:

- the violated requirement, with its owner;
- a consequence the consumer can reach;
- the cause;
- the earliest place it can be fixed;
- a counterexample that distinguishes the fixed path.

A `HOLD` missing any of these is a hypothesis: send it back to the reviewer to complete, or investigate it yourself, but don't change code for it yet. If the fix belongs outside the current file or unit, return it to the user (or to whoever is coordinating the work) instead of patching locally. A repair the reviewer prescribed is reviewed by a *different* reviewer.

After admission, run the exact admitted version at the real consumer. Any later edit invalidates the admission.

If the user or a reviewer points out a patch–undo cycle, stop editing. Go back to the raw obligation and the earliest step where the path diverged. Don't add a rule for the symptom or swing to the opposite extreme.

## 7. Report

Hand back:

- the final admitted and executed versions;
- the commands you ran and their literal results;
- the oracle and underbuild/overbuild outcomes;
- preservation and conservation evidence;
- contraction attempts;
- side effects, failures, and anything skipped (`NOT RUN`);
- deferred obligations and where they'll be delivered;
- the narrow claim this work supports, and its limits.

Local completion is not global completion; say what remains.
