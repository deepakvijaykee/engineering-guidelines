---
name: orchestrate-closed-loop-work
description: Keep one end goal intact across long, interrupted, multi-session, or multi-subagent work using a compact continuity record, scoped user pauses, bounded handoffs, and strict separation between discovery, admission, integration, and completion. Not for routine parallel searches or ordinary compaction; pair with engineer-closed-loop-changes for code edits.
---

# Orchestrate Closed-Loop Work

The user's requested result is the product—not plans, handoffs, reviews, or piles of worker output. Orchestration succeeds only when the real consumer receives that result.

Read the repository's instructions (`AGENTS.md`, tool instructions, and governing docs) first; where they set a stricter rule, they win. Stay proportional: for a small bounded task, work directly, verify the result, and stop—skip subagents and continuity records unless there is a genuine continuity or independence need.

## Keep one authoritative thread

Treat the user's original goal and later decisions, in order, as fixed history; the **current goal** applies explicit corrections and replacements in order. Narrowing to the current slice never changes the goal.

Maintain one compact **continuity record** in the conversation or where the repository designates. If work must survive into a new session and no location is designated, ask the user where to store it (such as a gitignored notes file); never invent workflow directories or diaries in the repository. Point at sources instead of duplicating them so a fresh session can reconstruct:
- the current goal, consumer success bar, ordered corrections, key decisions with rationale, approaches already ruled out, and open conflicts;
- active user pauses (exact scope, user's words, release condition) and current permissions;
- the current producer-to-consumer step, frozen checks (oracle, underbuild/overbuild), and verified results;
- exact versions (commit, file hashes), literal commands and outputs, failures, side effects, and active subagents or background tasks;
- every unfinished requirement (and where it belongs) plus the exact stopping point and next step.

**A status question is not a stop.** Answer right away with verified state, then continue unless the user pauses or redirects the work, it finishes, or a real blocker stops the next step. Never present unfinished work as complete; name any open objective and exact stopping point.

## Resume from reality, not memory

After compaction, interruption, a failed or empty tool call, or a new session:
1. Check the continuity record against the user's messages and apply newer corrections in order.
2. Verify reality on disk and in the environment (`git status`, `git diff`, file hashes, outputs, running processes, external side effects); prior-session subagents and background tasks are gone, so check their observable effects.
3. Never assume nothing changed after a failed or interrupted tool call.

If a load-bearing fact stays missing, conflicting, or unverifiable after checking all sources, stop and report `HOLD_CONTEXT` with exact details (do not guess from code shape). Simply having more checking left to do is a next step, not a context hold.

## Pauses and permissions

An explicit user pause holds its exact scope (part, phases, actions); record the user's exact words and check active holds before choosing work, dispatching, or resuming. Unless scoped otherwise, a hold covers tracing, planning, and review of the held part too; unrelated work may continue without preparing or rerouting the held part.

A hold lifts only when the user explicitly releases it, or an objective release condition the user stated *before* the hold is independently met. Passing tests, review approval, or confidence never release a hold. Report a matching pause as `HOLD_PERMISSION` (distinct from a reviewer `HOLD`, and distinct from a tool limitation such as a read-only subagent saying it cannot write).

Ask before hard-to-reverse or out-of-task actions unless already authorized: deleting or overwriting work, rewriting history, publishing or deploying, installing or upgrading dependencies, touching credentials or production data, or launching unusually expensive compute.

## Delegate only when it earns its cost

Prefer direct execution. Delegate to a subagent or fresh session only for: (1) independent non-author review; (2) disjoint parallel read-only work or bulky searches that would crowd context; or (3) blind testing of genuinely incompatible hypotheses. Use the fewest agents needed, keep one author or reviewer per step, and never run parallel writers on the same file or state owner.

- **Blind work:** when independence matters, pass only the raw goal and evidence boundary—never your plan, favored answer, tests, or other proposals. List forbidden paths, verify every file the subagent opened, and use read-only modes and a pre-change `git worktree` where available (removing the worktree once done). If contaminated, discard and start fresh.
- **Self-contained handoffs:** never rely on inherited context for load-bearing constraints. State the goal, active corrections and holds, exact objective and permissions (`read`, `run`, `write`, `publish`, `delegate`), governing docs, starting commit/hashes, allowed targets and side effects, stop conditions, and required literal outputs (hand over artifact/file paths rather than pasting bulky session history).
- **Bounded delegation and review discipline:** the kickoff bar is the whole bar—workers never invent extra gates or spawn duplicate reviewers, and report pre-existing unrelated base issues in one line rather than blocking on them. Coordinators never pre-judge findings in a reviewer dispatch (no *"do not flag X"*). For uncertain or high-risk delegated code edits, split into read-only discovery first, then a bounded write grant for the full coherent unit.
- **Protect control files and uncommitted edits:** before editing skills, `AGENTS.md`, or instruction docs, confirm prior bytes are recoverable (committed in git or backed up outside the target). Never run `git checkout -- <file>` or `git restore` on a file with uncommitted edits just to undo a probe—re-edit back, or commit/stash first.
- **Safe integration:** before accepting worker output, reapply user corrections and governing facts, check `git status` on disk, and compare test and assertion counts before and after so a worker cannot turn checks green by deleting or weakening assertions. When a handoff goes stale (user correction, hold, state drift, unexpected side effect), stop affected workers, confirm exit, inspect targets for partial edits, and update the continuity record before resuming.

## Keep stages distinct and close root causes

Keep **discovery**, **permission**, **worker output**, **non-author admission (`ADMIT`/`HOLD`)**, **integration** (exact admitted version executed at the real consumer), and **completion** distinct—each requires its own evidence. Count product progress only at integration with literal command output, keep unexecuted checks marked `NOT RUN`, and adopt execution evidence from `engineer-closed-loop-changes` rather than re-running non-idempotent consumers.

- **Findings and root causes:** act on a finding once it has a concrete basis (missing load-bearing input, incomprehension, or a violated invariant backed by a trace or counterexample); escalate findings that change meaning or scope to the user. Close a finding only after verified owner-level repair, deletion pass, required admission, and real-consumer regression check—a label, `PASS`, `ADMIT`, or green author test never closes a finding by itself.
- **Stop loops and prevent repeats:** group failed attempts by shared root assumption rather than rewording the same disproven premise. When a mistake class repeats, pair with `harden-repo` to fix it structurally rather than adding prose.

## Be honest about tool limits

Current tools do not strictly enforce permission boundaries, atomic stopping, true reviewer independence, or external side-effect blocks. Compensate with narrow grants, before/after file hashes, literal command outputs, fresh subagents, and explicit holds—never claim guarantees the tools did not enforce.
