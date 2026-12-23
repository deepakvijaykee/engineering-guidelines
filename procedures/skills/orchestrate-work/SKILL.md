---
name: orchestrate-work
description: Keep one end goal intact across long, interrupted, multi-session, or multi-subagent work using a compact continuity note, honored user pauses, clean handoffs, and verification on disk. Skip for short single-session tasks or routine searches.
---

# Orchestrate Work

The user's requested result is the goal—not plans, handoffs, or worker logs. Stay proportional: for a small task, just do the work directly, verify it, and stop.

Read `AGENTS.md` and project specs first; stricter repo rules always win.

## 1. Keep one clear thread

Treat the user's original request and later corrections (in order) as the source of truth. Quote settled user requirements verbatim rather than paraphrasing them into new rules, never reopen a requirement the user already settled, and never attribute a reviewer's or tool's suggestion to the user.

Keep one compact **continuity note** in the conversation (or a user-approved gitignored file if work spans sessions—never invent workflow directories in the repo or store standing rules and work state inside one coding tool's private memory). Point to files instead of copying them:
- current goal, ordered corrections, key decisions, ruled-out options, and open conflicts;
- active user pauses (exact scope and what lifts them) and hard constraints;
- verified state on disk (commit or diff, exact commands and outputs, side effects, active tasks);
- unfinished work, exact stopping point, and next step.

**Status and catch-up updates are not stops.** Answer directly from verified state, then continue unless the user pauses, redirects, or a real blocker stops you. When the user returns or asks to catch up, do not assume a short recent steering reply means they read earlier updates—look back to what their replies actually confirm they saw, and open with one sentence stating the original goal and where things stand now, followed immediately by anything needing their decision. Then summarize finished and active work, give one line per subagent (task, finding, status), explain why any tangent happened relative to the original goal, and list material autonomous choices you made and whether they can still be reversed.

## 2. Resume from disk, not memory

After compaction, interruption, a failed tool call, or a new session:
1. Check the continuity note against recent user messages and apply newer corrections.
2. Verify real state on disk (`git status`, `git diff`, outputs, running processes). Prior-session subagents are gone—inspect their actual output on disk.
3. Never assume a failed or interrupted tool call made zero changes.

## 3. Pauses and permissions

Honor an explicit user pause across its full scope (including planning or reviewing the paused part unless told otherwise); unrelated work may continue. Only the user (or their stated release condition) lifts a pause—green tests or review approval never override it. A clarifying answer is not approval; confirm scope before widening an approval, pause dependent work if the user questions whether a part is needed, and reopen approval right away if a key premise proves false.

Ask before hard-to-reverse or out-of-scope actions unless already authorized: deleting or overwriting work, rewriting git history, publishing or deploying, adding or upgrading dependencies, touching credentials or production data, or running unusually expensive compute.

## 4. Delegate cleanly

Prefer doing the work yourself. Spawn subagents or fresh sessions only for: (1) independent review, (2) parallel read-only work or bulky searches on separate areas, or (3) parallel implementation on strictly disjoint files (keep shared files and shared state serial, and run a cross-seam consistency check afterward so interfaces, names, and assumptions still line up end to end). When delegating with multiple strong model families available, pair complementary strengths across roles (such as big-picture framing and oversight with deep execution or cross-family review) so one model's habits do not go unchecked.

- **Complete handoffs:** give every subagent the goal, a 2–3 line whole-system picture (where its slice sits in the end-to-end loop and which adjacent stages or invariants it must not break), explicit non-goals and check-back triggers (when to stop and ask rather than analyzing indefinitely or guessing), relevant corrections and pauses, `AGENTS.md` / repo rules / standing safety rules (scoped deletes, no committing/pushing, no secret reads), exact files it owns (or read-only mode), and required literal outputs. Link files instead of pasting bulky history.
- **Blind work and staged writes:** when independence matters (blind design review or competing hypotheses), pass only the raw goal, specs, and pre-change context—never your plan, diff, or favored answer (if leaked, start fresh). For uncertain or high-risk delegated edits, run read-only discovery first, then a bounded write pass.
- **Stay in scope:** workers stick strictly to the handoff bar—no inventing extra gates or spawning duplicate reviewers. Note unrelated pre-existing bugs briefly instead of stopping or blocking on them. Never tell a reviewer what to ignore.
- **Protect uncommitted edits and verify alignment:** never run `git checkout -- <file>` or `git restore` on a file with uncommitted edits just to undo a probe—re-edit back, or commit/stash first. Before accepting a worker's result, inspect `git status`, `git diff` (including tests, specs, and folder-local invariant notes, so assertions and stated intent were not weakened), and exact command outputs yourself—verifying that the change matches the user's intent, scope, and whole-system invariants rather than trusting a confident summary or passing tests alone. If a user correction or pause invalidates a worker's handoff, stop that worker and inspect for partial edits first.
- **Make long-run updates worth skimming and disclose proactively:** assume the user is juggling multiple threads and will skim scrollback later. Skip attempt-by-attempt play-by-play and routine retries; post updates only for real discoveries, ruled-out leading theories, plan changes, meaningful completed chunks, urgent blockers, and synthesized subagent or reviewer findings (especially disagreements) rather than streaming raw worker logs. Batch open choices, and proactively surface what could change the user's mind (downsides, lock-in, code surprises, blast radius, stale user outputs), material choices made on your own and why, and an explicit correction if an earlier claim proved false. For major milestones or multi-option decisions, use a zero-context plain-language briefing (standalone offline HTML via `show-me` when dense) explaining the end-to-end picture, choices and design impact, proactive caveats, and your what/why/how recommendation.

## 5. Close honestly

Subagent summaries, unit tests, and review `APPROVE` verdicts are not completion—count work complete only after verifying the final reviewed code at the real consumer (marking unrun checks `NOT RUN`, and avoiding unnecessary re-runs of actions that cannot safely run twice). Stop patching and rethink if repeated attempts keep failing on the same assumption.

Current tools cannot strictly enforce sandboxes, atomic stops, or side-effect blocks—compensate with narrow scopes, direct disk inspection, and honest reporting.
