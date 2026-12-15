---
name: orchestrate-closed-loop-work
description: Keep one end goal intact across long, interrupted, multi-session, or multi-subagent work using a compact continuity note, scoped user pauses, self-contained handoffs, and real consumer verification. Not for routine parallel searches or ordinary compaction; pair with engineer-closed-loop-changes for code edits.
---

# Orchestrate Closed-Loop Work

The user's requested result is the product—not plans, handoffs, reviews, or piles of worker output. Orchestration succeeds only when the real consumer receives that result.

Read the repository's instructions (`AGENTS.md`, tool instructions, and governing docs) first; where they set a stricter rule, they win. Stay proportional: for a small bounded task, work directly, verify the result, and stop—skip subagents and continuity notes unless there is a genuine continuity or independence need.

## Keep one authoritative thread

Treat the user's original goal and later corrections, in order, as authoritative (a later correction replaces an earlier choice; narrowing to the current slice never changes the goal).

Keep one compact **continuity note** in the conversation or where the repository designates. If work must survive into a new session and no location is designated, ask the user where to store it (such as a gitignored notes file); never invent workflow directories or diaries in the repository. Point at files instead of copying them so a fresh session can reconstruct:
- the current goal, ordered corrections, key decisions with rationale, approaches already ruled out, and open conflicts;
- active user pauses (exact scope and release condition) and hard constraints;
- verified state on disk (commit/diff, literal commands and outputs, failures, side effects, active tasks);
- unfinished work, exact stopping point, and next step.

**A status question is not a stop.** Answer right away with verified state, then continue unless the user pauses or redirects the work, it finishes, or a real blocker stops the next step. Never present unfinished work as complete.

## Resume from reality, not memory

After compaction, interruption, a failed or empty tool call, or a new session:
1. Check the continuity note against the user's messages and apply newer corrections in order.
2. Verify reality on disk and in the environment (`git status`, `git diff`, outputs, running processes, external side effects); prior-session subagents and background tasks are gone, so check their observable effects directly.
3. Never assume nothing changed after a failed or interrupted tool call.

If a load-bearing fact stays missing, conflicting, or unverifiable after checking all sources, stop and ask the user with exact details rather than guessing from code shape.

## Pauses and permissions

Honor an explicit user pause across its full scope (including planning or reviewing the held part unless scoped otherwise); unrelated work may continue. A pause lifts only when the user releases it or their stated condition is met—passing tests, review approval, or confidence never override a user pause. State clearly when work is paused awaiting user permission (distinct from a review hold or a read-only tool limit).

Ask before hard-to-reverse or out-of-task actions unless already authorized: deleting or overwriting work, rewriting history, publishing or deploying, installing or upgrading dependencies, touching credentials or production data, or launching unusually expensive compute.

## Delegate only when it earns its cost

Prefer direct execution. Delegate to a subagent or fresh session only for: (1) independent non-author review; (2) disjoint parallel read-only work or bulky searches that would crowd context; or (3) blind testing of genuinely incompatible hypotheses. Use the fewest agents needed, keep one author or reviewer per step, and never run parallel writers on the same file or state owner.

- **Blind work:** when independence matters, pass only the raw goal, governing docs, and pre-change context—never your plan, favored answer, diff, tests, or rationale. If a subagent saw them prematurely, note the contamination and start fresh.
- **Self-contained handoffs:** never rely on inherited context for load-bearing constraints. Give each worker the goal, active corrections and pauses, exact objective, whether it is read-only or allowed to edit specific targets, stop conditions, and required literal outputs (link to files rather than pasting bulky history). For uncertain or high-risk delegated edits, split into read-only discovery first, then a bounded write pass.
- **Worker and review discipline:** the kickoff bar is the whole bar—workers never invent extra gates or spawn duplicate reviewers, and note pre-existing unrelated base issues briefly rather than blocking on them. Never pre-judge findings in a reviewer dispatch (no *"do not flag X"*).
- **Protect dirty edits and integrate safely:** never run `git checkout -- <file>` or `git restore` on a file with uncommitted edits just to undo a probe—re-edit back, or commit/stash first. Before accepting worker output, verify it against active user corrections and governing facts alongside `git status` and the test diff on disk (so a worker cannot turn checks green by deleting or weakening assertions). When a handoff goes stale (user correction, pause, state drift), stop affected workers, inspect targets for partial edits, and update the continuity note before resuming.

## Verify at the real consumer and stop loops

Subagent reports, green unit tests, and review `ADMIT` verdicts are not completion—count progress only once the exact admitted code is verified at the real consumer with literal command output (keeping unrun checks marked `NOT RUN`, and avoiding unnecessary re-runs of non-idempotent consumers when valid execution evidence already exists).

Dispatch a fresh read-only non-author reviewer for load-bearing reviews (using the repository's review brief if present, and otherwise checking target fidelity, symmetrical overbuild and operating-assumption discipline, failing evidence, ownership, and whole-system fit for an explicit `ADMIT` or `HOLD` verdict), escalate findings that change meaning or scope to the user, and stop patching when repeated attempts fail under the same assumption—group them by root premise and rethink cleanly. When a mistake class repeats, pair with `harden-repo` to prevent it structurally.

## Be honest about tool limits

Current tools do not strictly enforce permission boundaries, atomic stopping, true reviewer independence, or external side-effect blocks. Compensate with narrow scopes, direct disk inspection (`git status`/`git diff`), literal command outputs, fresh subagents, and explicit holds—never claim guarantees the tools did not enforce.
