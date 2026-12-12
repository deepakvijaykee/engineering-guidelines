---
name: orchestrate-closed-loop-work
description: Keep one end goal intact across long, interrupted, multi-session, or multi-subagent work using a compact continuity record, scoped user pauses, bounded handoffs, and strict separation between discovery, admission, integration, and completion. Not for routine parallel searches or ordinary compaction; pair with engineer-closed-loop-changes for code edits.
---

# Orchestrate Closed-Loop Work

The user's requested result is the product—not plans, handoffs, reviews, or piles of worker output. Orchestration succeeds only when the real consumer receives that result.

Read the repository's instructions (`AGENTS.md`, tool instructions, and governing docs) first; where they set a stricter rule, they win. Stay proportional: for a small bounded task, work directly, verify the result, and stop—skip subagents and continuity records unless there is a genuine continuity or independence need.

**Status tags:** worker `DONE` / `FAILED` / `INTERRUPTED` / `STALE`; non-author review `ADMIT` / `HOLD`; stops `HOLD_CONTEXT` (missing/conflicting load-bearing fact) / `HOLD_PERMISSION` (explicit user pause—distinct from reviewer `HOLD`); unexecuted checks `NOT RUN`.

## Keep one authoritative thread

Treat the user's original goal and later decisions, in order, as fixed history; the **current goal** applies explicit corrections and replacements in order. Narrowing to the current slice never changes the goal.

Maintain one compact **continuity record** in the conversation or in a location the repository designates (if work must survive into a new session and no location is designated, ask the user where to store it, such as a gitignored notes file—never create workflow directories or diaries in the repository). Point at sources rather than duplicating them so a fresh session can reconstruct:
- the current goal, consumer success bar, decisions/corrections in order, and unresolved conflicts;
- active pauses/holds with exact scope, source, and release conditions, plus current permissions;
- the current producer-to-consumer step, preserved properties, frozen checks (oracle, underbuild/overbuild), and previously verified results;
- exact versions (commit, file hashes), literal commands and outcomes, failures, side effects, active subagents/background tasks, and external publications;
- every unfinished requirement (and where it belongs) plus the exact stopping point and next step.

**A status question is not a stop.** Answer right away with verified state, then continue unless the user pauses or redirects the work, it finishes, or a real blocker stops the next step. A final message must name any objective still open and where it stopped; never present unfinished work as complete.

## Resume from reality, not memory

After compaction, interruption, a failed/empty tool call, or a new session:
1. Check the continuity record against the user's messages and apply newer corrections in order.
2. Verify reality on disk and in the environment (`git status`/`git diff`, file hashes, outputs, `ps`, external side effects); prior-session subagents and background tasks are gone, so check their observable effects.
3. Never assume nothing changed after a failed or interrupted tool call.

If a load-bearing fact stays missing, conflicting, or unverifiable after checking all sources, stop and report `HOLD_CONTEXT` with exact details (do not guess from code shape). Simply having more checking left to do is a next step, not a context hold.

## Pauses and permissions

An explicit user pause holds its exact scope (part, phases, actions); record the user's exact words and check active holds before choosing work, dispatching, or resuming. Unless scoped otherwise, a hold covers tracing, planning, and review of the held part too; unrelated work may continue without preparing or rerouting the held part.

A hold lifts only when the user explicitly releases it, or an objective release condition the user stated *before* the hold is independently met. Passing tests, `ADMIT`, or confidence never release a hold. Report a matching pause as `HOLD_PERMISSION`. Keep tool capability, user permission, and next valid step separate (a read-only subagent saying "I can't write" is not a user pause).

Ask before hard-to-reverse or out-of-task actions unless already authorized: deleting or overwriting work, rewriting history, publishing/deploying, installing/upgrading dependencies, touching credentials or production data, or launching unusually expensive compute.

## Delegate only when it earns its cost

Prefer direct execution. Delegate to a subagent or fresh session only for: (1) independent non-author review; (2) disjoint parallel read-only work or bulky searches that would crowd context; or (3) blind testing of genuinely incompatible hypotheses. Use the fewest agents needed, keep one author or reviewer per step, and never run parallel writers on the same file or state owner.

**Blind work:** when independence matters, pass only the raw goal and evidence boundary—never your plan, favored answer, tests, or other proposals. List forbidden paths and verify every file the subagent opened; use read-only modes and an isolated checkout (`git worktree` at the pre-change commit) where available. If a subagent sees contaminating material, discard it and start fresh.

## Self-contained handoffs and safe integration

Every handoff states: the full goal, applicable corrections/holds, and one clear objective; exact phase and permissions (`read`, `run`, `write`, `publish`, `delegate`); governing docs and frozen evidence boundary; starting state (commit, hashes), allowed targets, environment, allowed/forbidden side effects, stop conditions, and required literal outputs. Never rely on inherited context for load-bearing constraints.

For uncertain or high-risk delegated code edits, split into two steps: read-only discovery returning the traced change, full unit end state, verification command, and blockers, followed by a write grant bound to that unit (partial versions are never valid returns).

**Protect control files and uncommitted edits:** before editing skills, `AGENTS.md`, or protocol docs, confirm prior bytes are recoverable (committed in git or copied outside the target with a hash). Never run `git checkout -- <file>` or `git restore` on a file with uncommitted edits just to undo a probe—re-edit back, or commit/stash first.

**Before integrating worker output:** reapply user corrections and governing facts, check `git status` on disk, and compare test and assertion counts before and after so a worker cannot turn checks green by deleting or weakening assertions. Reject conclusions contradicting governing facts even if labeled `DONE` or `ADMIT`.

**Time pressure bounds the next action, never the evidence.** Report concise status (`done`, `running`, `open issue`) without spawning redundant workers. Stopping a worker requires canceling it via task control, confirming exit, and inspecting targets for partial edits. When a handoff goes stale (user correction, hold, state drift, unexpected side effect), stop affected workers, inspect reality, and update the continuity record before resuming.

## Keep milestones distinct and close root causes

Track six separate milestones—each requiring its own evidence: (1) **Discovery**, (2) **Permission**, (3) **Worker completion**, (4) **Admission** (`ADMIT`/`HOLD`), (5) **Integration** (exact admitted version executed at the real consumer), and (6) **Completion** (all active requirements closed). Count **product progress** only at Integration with literal command output, and keep claims scoped (local evidence stays local until the named consumer retrieves and uses the result); hand executable edits to `engineer-closed-loop-changes` and adopt its execution evidence instead of re-running non-idempotent consumers.

Treat every finding as a hypothesis until it has literal observation, producer-to-consumer trace, violated requirement and owner, reachable consumer consequence, root cause, earliest owner, and a distinguishing counterexample. Absence from tests or examples does not prove something is out of scope; if a finding would change meaning or scope, take it to the user. Close only after verified owner-level repair, deletion pass, required admission, and regression check at the real consumer—a label, `PASS`, `ADMIT`, or green author test never closes a finding by itself. Group failed attempts by shared root assumption—different wording or wrappers on a disproven premise count as the same attempt; reopen only when the blocking mechanism changes.

When the same mistake class repeats, fix it at the highest structural level that works (architecture, types, linter/CI check, or behavior test—pair with `harden-repo`) before adding or updating prose, and get independent review of any changed rule.

## Be honest about tool limits

Current tools do not strictly enforce permission boundaries, atomic stopping, true reviewer independence, or external side-effect blocks. Compensate with narrow grants, before/after file hashes, literal command outputs, fresh subagents, and explicit holds—never claim guarantees the tools did not enforce.
