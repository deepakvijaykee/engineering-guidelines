---
name: orchestrate-closed-loop-work
description: Keep the user's end goal intact across long, delegated, interrupted, or multi-session work. Maintains a verifiable continuity record, scoped user pauses and authorizations, bounded subagent handoffs, and a strict distinction between discovery, review, integration, and completion. Use when the user asks for this skill or for closed-loop orchestration, when work must resume in a new session from a saved record, when several subagents will change code for one goal, when the user places an explicit pause or hold on part of the work, when progress keeps looking fine locally while the overall goal keeps failing, or when turning a recurring failure into a durable process fix. Not needed for ordinary parallel searches or routine context compaction. Pair with engineer-closed-loop-changes for code changes.
---

# Orchestrate Closed-Loop Work

The user's requested result is the product. A plan, handoff, review, protocol document, or pile of worker outputs is not. Orchestration succeeds only when the real consumer gets that result.

Read the repo's instructions (`AGENTS.md`, any tool-specific instructions file, and docs that own the relevant decisions) before choosing work, agents, files, or where anything durable lives. Where they set a stricter rule, they win.

Stay proportional. For a small bounded task: work directly, respect the repo's rules, check the result, and stop. No subagents or continuity records unless there's a real continuity or independence need.

**Terms.**
- **Real consumer:** whatever actually uses the result (a command, downstream job, or published artifact), not a test written for the change.
- **Oracle:** an expected result derived independently of the implementation.
- **Underbuild / overbuild:** a plausible version that drops a requirement / adds unrequested behavior.
- **Frozen:** recorded before the work and not edited to fit the outcome.
- **Admission:** a non-author reviewer's `ADMIT` (or `HOLD`) verdict on an exact version.
- **Pause:** a user-imposed stop on part of the work (tagged `HOLD_PERMISSION` if short status tags are used). It is distinct from a reviewer's `HOLD` verdict.

## Keep one authoritative thread

Treat the user's original goal statements and their decisions, in order, as fixed history. The **current goal** is that history with explicit corrections and replacements applied. Narrowing to the current slice doesn't change the goal.

Keep one compact **continuity record** in the conversation, or in a task-state location the repo explicitly provides. If the work must survive into a new session and the repo designates no location, ask the user where the record should live (for example a git-ignored notes file); the conversation alone does not survive a new session. It points at sources; it doesn't replace them. It should let someone with no memory of the conversation reconstruct:

- the current goal and what success looks like to the consumer;
- the user's decisions and corrections in order, plus unresolved conflicts;
- active pauses/holds with their exact scope and source, and any valid release;
- current authorization and exactly what it covers;
- the current producer-to-consumer step and the dimensions it must preserve;
- frozen evidence: oracle, realistic underbuild/overbuild, previously accepted results;
- exact versions (commit, file hashes), commands and literal outcomes, failures, side effects, running subagents and background tasks, external publications;
- every unfinished obligation and where it will be delivered;
- the exact stopping point: last command and result, blocker, next step, and why it's next.

When you update it, write a new version that names the previous one. Don't silently rewrite history. Don't create diaries, status databases, or workflow directories in the repo to operate this skill.

**A status question is not a stop.** Answer it right away with the verified state, then continue unless the user pauses or replaces the work, it's done, or a real blocker prevents the next step. A final message must name any objective still open and where it stopped. Never present unfinished work as complete.

## Re-entry after compaction, interruption, or a new session

Don't resume from the latest plan, file, test, or summary alone.

1. Find the current continuity record and check its goal against the user's messages.
2. Verify it against reality: `git status`/`git diff`, file hashes, output files, running processes (`ps`), and external side effects. Background tasks and subagents from an earlier session aren't visible to a new one, so check their observable effects instead.
3. Apply any newer user messages as ordered changes.

After an interruption or a failed or empty tool result, never assume nothing changed. Re-check the files, diff, processes, and side effects before any retry.

If a load-bearing fact is missing, inconsistent, or unverifiable after checking every available source, stop and report the missing or conflicting context (tag: **`HOLD_CONTEXT`**) with exact details. Don't fill the gap from likely intent or the current code's shape. If you simply haven't finished checking, report an incomplete trace (what was examined, what remains) and make that the next step; that is not a context hold.

## Pauses and authorization

An explicit user pause is a hold over its exact scope: which part of the work, which phases, and which actions. Record the user's literal words. Check holds before choosing work, right before acting or dispatching, and after any interruption or re-entry. Unless the user scoped it otherwise, a hold covers read-only tracing, planning, and review of the held part too. Unrelated work can continue, but must not prepare or reroute the held part.

A hold is released only when:
- the user explicitly releases it, or
- the user stated an objective release condition *before* the hold, and an independent source now shows it's met.

Never invent a release condition afterwards. A passing test, `ADMIT`, a completed plan step, or your own confidence cannot release a hold. A valid release only restores normal eligibility; the usual permission and review gates still apply. Report a matching active hold plainly (tag: **`HOLD_PERMISSION`**).

Keep three things separate: what a subagent is technically able to do, what the user has authorized, and what the next legal step is. A read-only subagent reporting "I can't write" is not a user hold.

Ask before actions that are hard to reverse or reach outside the task, unless the user has already authorized that kind of action: deleting or overwriting work, rewriting history, publishing or deploying, installing or upgrading dependencies, touching credentials or production data, or launching unusually expensive compute.

Match holds by exact scope and source. A pause on "implementing X" does not cover unrelated implementation elsewhere just because the words overlap.

## Delegate only when it earns its cost

Prefer doing the work directly. Delegate to a subagent (or a separate fresh session) only when one of these outweighs the handoff overhead:

- an independent, non-author review is needed;
- there is disjoint read-only work that benefits from running in parallel, or a bulky search whose raw output would crowd the main context;
- two or more genuinely incompatible hypotheses need to be tested blind.

Use the fewest agents that give that benefit. Don't set up standing monitors, swarms, or role ceremonies unless the project explicitly adopts a multi-role workflow (such as `process/`). Keep one author or reviewer per step. Never run parallel writers on the same file or owner.

**Blind work.** When independence matters, give the subagent the raw goal and the evidence boundary without your plan, favored answer, tests, or other agents' proposals. Let it expand into raw sources (owner, caller, producer, consumer, dependency code), and list the paths it must not read. Nothing enforces that list, so require the subagent to report every file it opened, and check the report. Where your coding tool provides them, use read-only subagent modes for no-write work and an isolated checkout (such as an isolated workspace or `git worktree` at the pre-change commit) to separate pre-change reads. A subagent that saw contaminating material isn't blind anymore; telling it to ignore it doesn't help, so start a fresh one.

## Build each handoff from the current step

A self-contained handoff states:

- the full goal, applicable corrections and holds, and one objective;
- the phase and exact capability granted: read, run, write, publish, delegate. Anything not granted is not permitted. This is enforced only by instruction, so enforce it with a read-only agent type where you can, and check the post-state;
- governing docs and the frozen evidence boundary;
- starting state (commit, hashes), allowed targets, and the environment (interpreter, dependencies, device) when it matters;
- allowed and forbidden side effects;
- stop conditions;
- what to return: literal commands and outputs, diffs, versions, failures, side effects, and open questions.

Never rely on inherited context or defaults to carry a constraint that matters. If the exact command or environment isn't known, ask or stop; don't let the worker guess.

**Delegated code changes happen in two grants.** First grant read-only discovery, which returns:
- the exact fact to change, traced through every reader, writer, and consumer;
- the complete one-file end state;
- the command that will exercise it;
- any conflict that prevents it.

Check that against the sources, then issue a separate write grant bound to that end state. If files must change together, state the full set as one unit. A partial version is never a valid return.

**Protect the pre-change version.** Before changing process-control files (skills, `AGENTS.md` or tool instructions, protocol docs), make sure the exact prior bytes are recoverable: committed in git, or copied outside the target with a recorded hash. A path and hash alone don't preserve the bytes.

**Before integrating a worker's result**, reapply the user's corrections and the facts that govern that step. A conclusion that contradicts them is rejected even if the worker says `DONE` or a reviewer said `ADMIT`.

**Time pressure bounds the next action, never the evidence.** Give one concise status: done, still running, open issue. Don't spawn redundant agents or demand a verdict before the required checks finish. Interrupting a worker requires explicitly stopping or canceling it with your tool's task control, confirming it has terminated, and then inspecting its targets for changes. Sending it a message isn't evidence that it stopped.

A handoff goes stale after a relevant user correction, hold, authorization change, pre-state drift, or unexplained side effect. When that happens, stop the affected workers, inspect state, and issue a new continuity record before resuming.

## Keep these events distinct

1. **Discovery**: a fact is established or a hypothesis rejected.
2. **Authorization**: permission for one action.
3. **Worker completion**: a subagent finished its grant.
4. **Admission**: an independent reviewer accepted an exact version for a frozen claim (`ADMIT`/`HOLD`).
5. **Integration**: that exact version ran at the real consumer.
6. **Completion**: every active obligation is closed.

Each needs its own evidence. Count **product progress** only when the real caller runs the exact admitted version and the consumer receives the frozen result, backed by the literal command and output. If that didn't change, report zero product progress even if discovery advanced. Keep claims scoped: evidence gathered locally is local evidence until the named consumer is shown to retrieve and use it.

For executable changes, hand off to `engineer-closed-loop-changes` with the goal, corrections, holds, current step, frozen evidence, pre-state, and stop conditions. Don't silently rewrite its results. Adopt its execution evidence rather than re-running a non-idempotent consumer.

## Close findings through their cause

Detecting a problem starts work; it doesn't finish it. Treat a finding as a hypothesis until it has:

1. the literal observation;
2. the observed producer-to-consumer path;
3. the violated requirement and who owns it;
4. a consequence the consumer can reach;
5. the causal mechanism;
6. the earliest owner who can remove it;
7. a counterexample or oracle that distinguishes the fixed path.

Absence from tests or examples doesn't prove something is out of scope. If a finding would change meaning or scope, take it to the user. Close it only after the smallest owner-level repair shows the consumer-visible delta, preservation of prior behavior, conservation of required dimensions, reachability, contraction, independent admission where required, and a regression check at the real consumer. A label, `PASS`, `ADMIT`, or green test never closes a finding by itself.

Group attempts by their causal premise. Different wording, agents, or wrappers built on the same disproven premise count as the same attempt. Reopen a blocked approach only when something changes the mechanism that blocked it. Otherwise, stop and say so.

## Making lessons durable

When the same failure recurs:

1. Pause dependent work and stop active workers.
2. Study the raw failures, not a summary shaped by a draft fix.
3. Separate the stable mechanism from incidental symptoms.
4. Fix recurring coding mistakes at the highest structural level that works (architecture, types, linter/CI check, or behavior test; pair with `harden-repo` when auditing a repo's rules) before adding prose. For process rules, update the existing owner (such as the relevant skill, `AGENTS.md`, or protocol doc); create a new one only with the user's approval. If that owner needs permission to change, stop and ask for permission (`HOLD_PERMISSION`) rather than continuing without the fix.
5. Forward-test the change: give fresh subagents the raw decision point, without the diagnosis or intended answer. The change passes only if they now choose a different, correct action at the historical failure point; restating the rule doesn't count.
6. Try removing or shrinking the change and its neighboring rules, and keep only what's needed.
7. Get an independent review of the exact new version.

When validating a process change against past cases, keep three sets apart:
- the full **coverage** set;
- a **closure sample** taken all the way through repair and integration;
- a **withheld** set that never influences the change.

Material from sessions or repos whose failures shaped the change is not unseen evidence. If there's no withheld set, say generalization is untested.

## Honesty about limits

Current tools don't enforce capability isolation, atomic interruption, cognitive independence, or external side-effect fencing. Compensate with narrow grants, before/after identities, literal evidence, fresh subagents where independence matters, and explicit holds. Never claim a guarantee the tools didn't provide.

Status vocabulary: worker `DONE` / `FAILED` / `INTERRUPTED` / `STALE`; review `ADMIT` / `HOLD`; stops `HOLD_CONTEXT` / `HOLD_PERMISSION`; unexecuted checks `NOT RUN`.
