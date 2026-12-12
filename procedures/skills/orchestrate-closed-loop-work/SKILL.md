---
name: orchestrate-closed-loop-work
description: Keep the user's end goal intact across long, delegated, interrupted, or multi-session work. Maintains a verifiable continuity record, scoped user pauses and authorizations, bounded subagent handoffs, and a strict distinction between discovery, review, integration, and completion. Use when the user asks for this skill or for closed-loop orchestration, when work must resume in a new session from a saved record, when several subagents will change code for one goal, when the user places an explicit pause or hold on part of the work, when progress keeps looking fine locally while the overall goal keeps failing, or when turning a recurring failure into a durable process fix. Not needed for ordinary parallel searches or routine context compaction. Pair with engineer-closed-loop-changes for code changes.
---

# Orchestrate Closed-Loop Work

The user's requested result is the product. A plan, handoff, review, protocol document, or pile of worker outputs is not. Orchestration succeeds only when the real consumer gets that result.

Read the repo's instructions (`AGENTS.md`, any tool-specific instructions file, and docs that own the relevant decisions) before choosing work, agents, files, or where anything durable lives. Where they set a stricter rule, they win.

Stay proportional. For a small bounded task: work directly, follow the repo's rules, verify the result, and stop. Skip subagents and continuity records unless there is a real continuity or independence need.

**Terms.**
- **Real consumer:** whatever actually uses the result (a command, downstream job, or published artifact), not a test written for the change.
- **Oracle:** an expected result derived independently of the implementation.
- **Underbuild / overbuild:** a plausible version that drops a requirement / adds unrequested behavior.
- **Frozen:** recorded before the work and not edited afterward to fit the outcome.
- **Approval (`ADMIT` / `HOLD`):** a non-author reviewer's verdict on an exact version.
- **User pause (`HOLD_PERMISSION`):** a stop placed by the user on part of the work; distinct from a reviewer's `HOLD`.

## Keep one authoritative thread

Treat the user's original goal and later decisions, in order, as fixed history. The **current goal** is that history with explicit corrections and replacements applied. Narrowing to the current slice never changes the goal.

Keep one compact **continuity record** in the conversation, or in a task-state location the repo explicitly provides. If the work must survive into a new session and the repo designates no location, ask the user where the record should live (for example a gitignored notes file); chat history alone does not survive a new session. The record points at sources rather than duplicating them, and should let someone with no memory of the conversation reconstruct:

- the current goal and what success looks like to the consumer;
- the user's decisions and corrections in order, plus unresolved conflicts;
- active pauses/holds with their exact scope and source, and any valid release;
- current permissions and exactly what they cover;
- the current producer-to-consumer step and the properties it must keep intact;
- frozen checks: oracle, realistic underbuild/overbuild, and previously verified results;
- exact versions (commit, file hashes), commands and literal outcomes, failures, side effects, running subagents and background tasks, and external publications;
- every unfinished requirement and where it will be delivered;
- the exact stopping point: last command and result, blocker, next step, and why it is next.

When updating the record, write a new version that names the previous one rather than silently rewriting history. Do not create diaries, status databases, or workflow directories in the repo to run this skill.

**A status question is not a stop.** Answer right away with the verified state, then continue unless the user pauses or redirects the work, it is done, or a real blocker stops the next step. A final message must name any objective still open and where it stopped. Never present unfinished work as complete.

## Resuming after compaction, interruption, or a new session

Do not resume from the latest plan, file, test, or summary alone.

1. Find the current continuity record and check its goal against the user's messages.
2. Verify it against reality: `git status`/`git diff`, file hashes, output files, running processes (`ps`), and external side effects. Background tasks and subagents from an earlier session are not visible to a new one, so check their observable effects instead.
3. Apply any newer user messages in order.

After an interruption or a failed or empty tool result, never assume nothing changed. Re-check the files, diff, processes, and side effects before retrying.

If a load-bearing fact is missing, conflicting, or unverifiable after checking every available source, stop and report the gap (`HOLD_CONTEXT`) with exact details. Do not fill it from likely intent or the current code's shape. If you simply have not finished checking, report what you checked and what remains, and make checking the next step—that is not a context hold.

## Pauses and permissions

An explicit user pause holds its exact scope: which part of the work, which phases, and which actions. Record the user's exact words. Check holds before choosing work, right before acting or dispatching, and after any interruption or resume. Unless the user scoped it otherwise, a hold covers read-only tracing, planning, and review of the held part too. Unrelated work can continue, but must not prepare or reroute the held part.

A hold lifts only when:
- the user explicitly releases it, or
- the user stated an objective release condition *before* the hold, and an independent source now shows it is met.

Never invent a release condition afterward. A passing test, `ADMIT`, a completed plan step, or your own confidence cannot release a hold. A valid release only restores normal eligibility; normal permission and review gates still apply. Report a matching active hold plainly (`HOLD_PERMISSION`).

Keep three things separate: what a subagent is technically able to do, what the user has allowed, and what the next valid step is. A read-only subagent reporting "I can't write" is not a user hold.

Ask before actions that are hard to reverse or reach outside the task, unless the user has already allowed that kind of action: deleting or overwriting work, rewriting history, publishing or deploying, installing or upgrading dependencies, touching credentials or production data, or launching unusually expensive compute.

Match holds by exact scope and source. A pause on "implementing X" does not cover unrelated implementation elsewhere just because the words overlap.

## Delegate only when it earns its cost

Prefer doing the work directly. Delegate to a subagent (or a separate fresh session) only when one of these outweighs the handoff cost:

- an independent, non-author review is needed;
- disjoint read-only work benefits from running in parallel, or a bulky search would crowd the main context;
- two or more genuinely incompatible hypotheses need to be tested blind.

Use the fewest agents that deliver that benefit. Do not set up standing monitors, swarms, or role ceremonies unless the project explicitly adopts a multi-role workflow (such as `process/`). Keep one author or reviewer per step. Never run parallel writers on the same file or state owner.

**Blind work.** When independence matters, give the subagent the raw goal and evidence boundary without your plan, favored answer, tests, or other agents' proposals. Let it read raw sources directly (owner, caller, producer, consumer, dependency code), and list the paths it must not open. Nothing enforces that list, so require the subagent to report every file it opened, and check the report. Where your coding tool supports them, use read-only subagent modes for no-write work and an isolated checkout (such as an isolated workspace or `git worktree` at the pre-change commit) to separate pre-change reads. A subagent that saw contaminating material is not blind anymore; telling it to ignore it does not help, so start a fresh one.

## Build self-contained handoffs from the current step

A self-contained handoff states:

- the full goal, applicable corrections and holds, and one clear objective;
- the phase and exact permissions granted: read, run, write, publish, delegate. Anything not granted is not permitted. Because instructions alone are soft enforcement, pair them with read-only modes where available and verify the resulting state;
- governing docs and the frozen evidence boundary;
- starting state (commit, hashes), allowed targets, and the environment (interpreter, dependencies, device) when it matters;
- allowed and forbidden side effects;
- stop conditions;
- what to return: literal commands and outputs, diffs, versions, failures, side effects, and open questions.

Never rely on inherited context or defaults to carry a constraint that matters. If the exact command or environment is not known, ask or stop rather than letting the worker guess.

**Delegated code changes happen in two steps.** First grant read-only discovery, returning:
- the exact fact to change, traced through every reader, writer, and consumer;
- the complete one-file end state;
- the command that will verify it;
- any conflict blocking it.

Check that against the sources, then issue a separate write grant bound to that end state. If files must change together, name the full set as one unit. A partial version is never a valid return.

**Protect control files before editing them.** Before changing skills, `AGENTS.md` or tool instructions, or protocol docs, make sure the exact prior bytes are recoverable—committed in git, or copied outside the target with a recorded hash. A path and hash alone do not preserve the bytes.

**Before integrating a worker's result**, reapply the user's corrections and the governing facts for that step. Reject any conclusion that contradicts them, even if the worker says `DONE` or a reviewer said `ADMIT`.

**Time pressure bounds the next action, never the evidence.** Give one concise status: done, still running, open issue. Do not spawn redundant agents or demand a verdict before required checks finish. Interrupting a worker means explicitly stopping or canceling it with your tool's task control, confirming it exited, and inspecting its targets for partial edits. Sending a message is not proof it stopped.

A handoff goes stale after a relevant user correction, hold, permission change, unexpected change in starting state, or unexplained side effect. When that happens, stop the affected workers, inspect state, and issue a new continuity record before resuming.

## Keep these milestones distinct

1. **Discovery:** a fact is confirmed or a hypothesis ruled out.
2. **Permission:** user authorization for one action.
3. **Worker completion:** a subagent finished its grant.
4. **Approval:** an independent reviewer accepted an exact version for a frozen claim (`ADMIT`/`HOLD`).
5. **Integration:** that exact version ran at the real consumer.
6. **Completion:** every active requirement is closed.

Each milestone needs its own evidence. Count **product progress** only when the real caller runs the exact approved version and the consumer receives the expected result, backed by the literal command and output. If that did not change, report zero product progress even if discovery advanced. Keep claims scoped: evidence gathered locally stays local until the named consumer actually retrieves and uses it.

For executable changes, hand off to `engineer-closed-loop-changes` with the goal, corrections, holds, current step, frozen checks, starting state, and stop conditions. Do not silently rewrite its results, and adopt its execution evidence rather than re-running a non-idempotent consumer.

## Close findings at their root cause

Spotting a problem starts work; it does not finish it. Treat a finding as a hypothesis until it has:

1. the literal observation;
2. the traced producer-to-consumer path;
3. the violated requirement and who owns it;
4. a consequence the consumer can reach;
5. the underlying cause;
6. the earliest owner who can remove it;
7. a counterexample or oracle that separates the fixed path from the broken one.

Absence from tests or examples does not prove something is out of scope. If a finding would change meaning or scope, take it to the user. Close a finding only after the smallest owner-level repair demonstrates the required consumer change, preservation of prior behavior, intact consumer properties, reachability, a deletion/inlining pass, independent approval where required, and a regression check at the real consumer. A label, `PASS`, `ADMIT`, or green author test never closes a finding by itself.

Group attempts by their shared root assumption. Different wording, agents, or wrappers built on the same disproven assumption count as the same attempt. Reopen a blocked approach only when something changes the mechanism that blocked it; otherwise stop and say so.

## Making recurring lessons durable

When the same failure repeats:

1. Pause dependent work and stop active workers.
2. Study the raw failures, not a summary shaped by a draft fix.
3. Separate the underlying cause from incidental symptoms.
4. Fix recurring coding mistakes at the highest structural level that works (architecture, types, linter/CI check, or behavior test; pair with `harden-repo` when auditing a repo's rules) before adding prose. For process rules, update the existing owner (such as the relevant skill, `AGENTS.md`, or protocol doc); create a new one only with the user's approval. If that owner needs permission to change, stop and ask (`HOLD_PERMISSION`) rather than continuing without the fix.
5. Forward-test the change: give fresh subagents the raw decision point without the diagnosis or intended answer. The change passes only if they now choose the right action at the historical failure point; restating the rule does not count.
6. Try deleting or shrinking the change and its neighboring rules, keeping only what is needed.
7. Get an independent review of the exact new version.

When validating a process change against past cases, keep three sets separate:
- the full **coverage** set;
- an **end-to-end repair sample** taken all the way through repair and integration;
- an **unseen withheld set** that never influenced the change.

Cases from sessions or repos whose failures shaped the change are not unseen evidence. If there is no withheld set, state plainly that generalization is untested.

## Be honest about tool limits

Current tools do not strictly enforce permission boundaries, atomic stopping, true reviewer independence, or blocking external side effects. Compensate with narrow grants, before/after file hashes, literal command outputs, fresh subagents where independence matters, and explicit holds. Never claim a guarantee the tools did not actually enforce.

Status tags: worker `DONE` / `FAILED` / `INTERRUPTED` / `STALE`; review `ADMIT` / `HOLD`; stops `HOLD_CONTEXT` / `HOLD_PERMISSION`; unexecuted checks `NOT RUN`.
