---
name: orchestrate-work
description: "Keep one end goal intact across long, interrupted, multi-session, or multi-subagent work using a compact continuity note, honored user pauses, clean handoffs, and verification on disk. Skip for short single-session tasks or routine searches."
---

# Orchestrate Work

The user's requested result is the goal—not plans, handoffs, or worker logs. Stay proportional: for a small task, just do the work directly, verify it, and stop.

Read `AGENTS.md` and project specs first; stricter repo rules always win.

## 1. Keep one clear thread

Treat the user's original request and later corrections (in order) as the source of truth. Quote settled user requirements verbatim rather than paraphrasing them into new rules, never reopen a requirement the user already settled, and never attribute a reviewer's or tool's suggestion to the user.

Keep one compact **continuity note** in the conversation (or a user-approved gitignored file if work spans sessions—never invent workflow directories in the repo or store standing rules and work state inside one coding tool's private memory). Point to files instead of copying them:
- current goal, ordered corrections, key decisions, unspecified taste or design choices made autonomously (with main alternatives considered), ruled-out options, and open conflicts;
- active user pauses (exact scope and what lifts them) and hard constraints;
- verified state on disk (commit or diff, exact commands and outputs, side effects, active tasks);
- unfinished work, exact stopping point, and next step.

**Status and catch-up questions are not stops.** Answer directly from verified state (following Section 5), then continue unless the user pauses, redirects, or a real blocker stops you.

## 2. Manage context transitions and resume from disk

Decide context transitions at **phase boundaries**, not mid-phase, preferring primary-source context over lossy summaries:
- **Continue in-thread** first whenever reasoning headroom holds and the next phase needs verbatim rationale (such as design into build).
- **Start a fresh session** once settled contracts are on disk and earlier exploration or dead ends are disposable.
- **Offload bounded autonomous work** (such as reviews or wide read-only discovery) to a fresh, un-forked subagent.
- **Write a portable handoff** only when work must travel—switching tools, moving repos, handing off to a colleague, or forking a side task mid-phase. Date it, redact secrets, tailor it to the next task, reference specs, commits, and diffs by path instead of copying them, and separate **verified facts** from **unverified assumptions** (reminding the receiver to re-verify live git and branch state). Save it at a durable user-approved path rather than a temporary directory that harnesses or reboots clear, and pass it by file path instead of inside quoted shell arguments that mangle backticks or substitutions.
- **Compact or summarize last**, steering the summary toward what the next phase actually needs.

After compaction, interruption, a failed tool call, or a new session:
1. **Never trust a compaction summary for user intent** (summaries routinely soften, drop, or invert instructions): re-read any accessible raw user messages, corrections, and saved verbatim requirements—plus the prior lines that short replies like `"yes"` answered—and check the continuity note against them. Where a summary disagrees with the user's words, the user's words win; if compaction evicted earlier turns you cannot inspect, confirm critical wording with the user rather than acting on the summary.
2. Verify real state on disk (`git status`, `git diff`, outputs, running processes). Prior-session subagents are gone—inspect their actual output on disk.
3. Never assume a failed or interrupted tool call made zero changes.

## 3. Pauses and permissions

Honor an explicit user pause across its full scope (including planning or reviewing the paused part unless told otherwise); unrelated work may continue. Only the user (or their stated release condition) lifts a pause—green tests or review approval never override it. An agent-authored continuity note, plan, or working file never grants execution permission or lifts a pause; if the user's raw authorization is not directly visible in the current thread, confirm with the user. A clarifying answer is not approval; confirm scope before widening an approval, pause dependent work if the user questions whether a part is needed, and reopen approval right away if a key premise proves false.

Ask before hard-to-reverse or out-of-scope actions unless already authorized: deleting or overwriting work, rewriting git history, publishing or deploying, adding or upgrading dependencies, touching credentials or production data, or running unusually expensive compute.

## 4. Delegate cleanly

Prefer doing the work yourself. Spawn subagents or fresh sessions only for:
1. **Independent review;**
2. **Parallel read-only discovery, codebase sweeps, or bulky searches** across separate areas (use `research-swarm` if installed when breadth across practice, literature, or a large repo could reshape the approach); or
3. **Small, contract-locked parallel implementation on strictly disjoint files**, *only after* shared data models, interfaces, state ownership, and acceptance checks are settled. Keep shared design, schemas, and shared state strictly serial, and never run a large write-swarm over coupled code.

When running parallel writers in separate branches or `git worktree` checkouts:
- **Contract-first branching and intent-based merges:** land foundational shared-contract commits before branching (within repo commit permissions), verify each worktree starts from that integration commit, and merge slices onto a staging branch (with per-branch review, cross-seam consistency check, and full verification) before merging into the target branch. Resolve merge conflicts by tracing both sides' intent in commits and specs rather than `--ours`/`--theirs` text intuition—ideally in the slice author's session—and run full checks before committing.
- **Worktree location and shell safety:** place temporary worktrees or disposable copies *outside* the main checkout so repo-root linters do not scan nested copies, and **never `cd` a persistent shell into an ephemeral worktree or copy** (removing it later bricks subsequent commands—use subshells, `-C`, or absolute paths).
- **Untracked fixtures, shared stash, and cleanup:** plain `git worktree` holds only git-tracked files, so tests reading gitignored fixtures, local databases, or credentials can silently skip and look green—provision only non-secret fixtures or test config in temporary worktrees (never copying live secret files), and run credentialed checks on the integrated revision in the main checkout (or mark them `NOT RUN`). Never use `git stash` (`refs/stash` is shared repo-wide across all worktrees) while parallel worktrees or sessions are active. Before cleaning up a stale worktree, confirm a clean tree and patch equivalence against the target branch (never silently discard unmerged commits; report them to the user).

When delegating with multiple strong model families available, pair complementary strengths across roles (such as big-picture framing and oversight with deep execution or cross-family review) so one model's habits do not go unchecked.

- **Protect context without hiding primary truth:** isolate noisy exploratory dumps (large logs, DOM trees, wide scans) in read-only subagents or files on disk so premature compaction does not erode earlier user intent, while always keeping raw user messages, final diffs, and exact verification outputs directly in view.
- **Verbatim intent and raw file paths:** only the user sets requirements and intent. Pass **verbatim user messages and corrections** (or raw thread pointers where your tool supports them) alongside raw paths to `AGENTS.md`, project specs, and primary files—never paraphrased intent or derived steering documents (no distilled intent summaries or tagged rule extracts that drop nuance). On non-blind execution delegates, front-load the verified file paths, commands, and settled facts you already confirmed (clearly labeled as your findings and slice boundaries), and pass repo conventions and verification commands explicitly when delegating across different coding tools.
- **Goal-first colleague briefs and thread hygiene:** brief delegates as colleagues rather than sending micromanaged step lists. Include the goal, missing context, active pauses, a 2–3 line whole-system picture (where its slice sits and which adjacent invariants it must not break), explicit non-goals, negative scope boundaries (*"do not modify, revert, or delete unrelated files or dirty edits"*), check-back triggers, standing safety rules (scoped deletes, no committing/pushing, no secret reads), exact owned files (or read-only mode), and the verification target. Keep one persistent thread for iterative peer collaboration on a shared problem, and start a **fresh, un-forked context window** for bounded jobs, isolated discovery, or cold independent reviews (never a parent-thread fork that silently inherits author context).
- **Blind work, cold reviews, and staged writes:**
  - *Blind design review or competing hypotheses:* pass only verbatim user words (or raw thread pointers where supported), raw paths to specs, and pre-change context upfront—never your plan, proposal, diff, prior findings, derived summaries, or favored answer in the blind pass (if leaked, start fresh; share a design proposal only after the reviewer's blind take, and never for competing hypotheses).
  - *Cold code review:* pass verbatim user words, raw paths to specs and context, the real entry point and consumer, the exact diff or files **including untracked new files** (still letting the reviewer read the request and pre-change code before opening the diff on major unreviewed scope or design changes), and exact verification commands and literal output—never your narrative summary, rubric, prior review findings, or favored verdict.
  - *Uncertain or high-risk delegated edits:* run read-only discovery first, then a bounded write pass.
- **Stay in scope and respect shared machines:** workers stick strictly to the handoff bar—no inventing extra gates or spawning duplicate reviewers—and reject any brief whose narrow framing or rubric contradicts the user's raw request, returning the mismatch to the caller. Note unrelated pre-existing bugs briefly instead of stopping or blocking on them, and never tell a reviewer what to ignore. Never assume you are the only agent running: never kill unfamiliar processes, alter shared host configs, or delete sibling workspaces outside your owned scope, and never silently write unapproved rules into `AGENTS.md`, skills, or tool memory.
- **Protect uncommitted edits and verify alignment:** never run `git checkout -- <file>` or `git restore` on a file with uncommitted edits just to undo a probe—re-edit back, save a patch file, or (when commits are permitted) commit to a temporary branch first (never `git stash` if sibling worktrees are active). Before accepting a worker's result, inspect `git status`, `git diff` (including tests, specs, and folder-local invariant notes, so assertions and stated intent were not weakened), and exact command outputs yourself—verifying that the change matches the user's intent, scope, and whole-system invariants rather than trusting a confident summary or passing tests alone. If a user correction or pause invalidates a worker's handoff, stop that worker and inspect for partial edits first.

## 5. Keep updates and catch-ups worth skimming

- **Skip play-by-play and protect user attention:** assume the user is juggling multiple threads and will skim scrollback later. Skip attempt-by-attempt play-by-play and routine retries; post updates only for real discoveries, ruled-out leading theories, plan changes, meaningful completed chunks, urgent blockers, and synthesized subagent or reviewer findings (especially disagreements) rather than streaming raw worker logs. Finish independent work before asking a late blocking question, leave nothing noisy running that will bury it, batch open choices, and carry any still-mattering unanswered question into one self-contained final reply (staying quiet when a late background result arrives after you answered unless it changes what the user needs to know or do).
- **Zero-context catch-ups when returning:** when the user returns or asks to catch up, do not assume a short recent steering reply means they read earlier updates—look back to what their replies actually confirm they saw. Open with one sentence stating the original goal and where things stand now, followed immediately by anything needing their decision; then summarize finished and active work, give one line per subagent (task, finding, status), and explain why any tangent happened relative to the original goal.
- **Major milestones and disclosures:** proactively surface material trade-offs, autonomous design choices (with alternatives and reversibility), and explicit corrections when an earlier premise proved false; for major milestones or multi-option decisions, hand off via `show-me`'s zero-context plain-language HTML briefing.

## 6. Close honestly

Subagent summaries, unit tests, and review `APPROVE` verdicts are not completion—count work complete only after verifying the final reviewed code at the real consumer (marking unrun checks `NOT RUN`, and avoiding unnecessary re-runs of actions that cannot safely run twice). Stop patching and rethink if repeated attempts keep failing on the same assumption.

Current tools cannot strictly enforce sandboxes, atomic stops, or side-effect blocks—compensate with narrow scopes, direct disk inspection, and honest reporting.
