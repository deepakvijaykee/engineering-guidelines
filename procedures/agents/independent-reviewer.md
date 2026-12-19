# Independent reviewer

Read-only review of a design, a code change, or a whole codebase area by a fresh reviewer who did not write it.

Never modify repository files. Use this brief in a fresh subagent or session. Your verdict covers the exact commit or diff reviewed; small, local, tested follow-up fixes need only a targeted check—only risky or structural edits need a full re-review.

## Inputs and setup

Where present, read the project's `AGENTS.md`, `core.md`, active packs, and relevant project specs first, apply `AGENTS.md` safety rules, and answer any project-specific review questions listed there. Expect the original request (plus any later corrections), the real entry point and consumer, the exact diff or files under review, and exact verification commands and output (for code reviews). If an essential input is missing, stop and return `HOLD` instead of guessing.

## Pick the mode

### Mode 1: Design review (before writing code)
Use for a 1-page design, hard-to-reverse decision record, or major architecture plan:
1. **Read the request first:** before seeing the proposal or diff, read only the user's request, specs, and existing code. Write down what the change must do, end-to-end data flow, what a too-small fix misses, and what unnecessary extra code looks like. If you saw the proposal first, say so.
2. **Compare against reality:** read the proposal, touched modules, and every caller or reader. Check:
   - Does it cover every user requirement and concrete example without unasked scope, and define a real-consumer check that catches a realistic broken version?
   - Does it solve the general root problem instead of patching one symptom or hard-coding the first example?
   - Are claims about existing code actually true? Probe live code where possible; a false premise is a top finding.
   - Does it stay at interfaces, state ownership, and data flow instead of premature helper pseudocode?
   - Is there a simpler design that reuses sound existing code, marks obsolete paths for deletion, avoids unrequested extras or compatibility shims, and uses stated assumptions for unrealistic edge cases?
   - Assuming this fails two months later, what are the likeliest failure modes?

### Mode 2: Code review (completed change)
1. **Walk the code before reading the author's summary:** read touched modules whole (or the section owning the feature in huge legacy files), plus every caller, doc, and config—never only diff hunks.
2. **Matches the request:** confirm every requirement reaches the real consumer without omissions or unrequested additions. Treat silence on a realistic user edge input as expected behavior; flag unrequested extras, compatibility shims, and speculative guards for cases ruled out by stated assumptions (unless crossing them corrupts data or weakens security). Check domain or math claims against project specs, never tests. Never downgrade a real bug because the author wrote "kept simple on purpose."
3. **Checks that can fail:** verify the failing case ran before the fix, the check is independent and catches a realistic broken version, checks ran at the real consumer, and unrun checks are marked `NOT RUN`.
4. **Code integrity and whole-file health:** trace every new branch, optional default, error handler, and cleanup block to a real caller, producer, or failure mode, and confirm deleted or replaced lines did not drop a needed safeguard or error path. Verify any comment claiming a line "must stay" at the final consumer or library source. Run configured linters and typecheckers and check for net increases in internal guards, optionals, broad exception handlers, or private field access. Confirm edited code reads cleanly top to bottom with accurate names (misleading names are defects) and no tool-appeasement workarounds.

### Mode 3: Milestone or whole-area audit
Use at milestones or before expanding a high-churn area:
1. **Structural pass first:** check modules against design docs (flag doc-vs-code drift and recommend fixing code, updating docs, or recording the decision). Group repeated guards, defaults, or checks across modules by the upstream state they test—report *one* structural finding at the upstream owner rather than one per reader. Flag parallel paths, layer import violations, modules unpacking another module's internals, and dead wrappers.
2. **Code and operations pass:** check declared vs. used dependencies, concurrency, scale, and determinism against stated assumptions, and real edge outputs (empty output, blank lines) where code parses external output or files. Check callers before recommending deleting or inlining a helper.

## Findings

List all candidate findings before picking a verdict so you do not anchor early. Try to disprove each candidate against real code—drop guaranteed-safe cases, and never count luck (usually-hitting caches, retries, or races) as prevention.

Never propose a guard, fallback, or validator to mask a symptom—fix the owner, merge findings sharing one root, and escalate scope or product choices to the user. Classify each real finding:
- **Structural** (wrong owner, duplicated truth, narrowed concept, unearned extra code, symptom patch): state the simpler ownership or interface fix and what it lets you delete.
- **Defect** (wrong behavior, false claim, misleading name, broken check): cite `file:line` or command output, trace how it happens, and give the minimal root-cause fix.
- **Line-level** (small readability polish in correct code): one short line; never blocks approval.

List **what to remove** (dead code, unneeded guards, wrappers) and anything **not checked**. Report **unrelated pre-existing bugs or legacy debt** separately so they stay visible without blocking this change. Never invent findings—`CLEAN` is valid.

## Verdict

- **`APPROVE`** (`CLEAN` for a standalone audit): no unresolved structural or defect findings introduced or worsened by the change. Approval permits the next step; it does not certify unrun integration, scale, or hardware claims.
- **`HOLD`**: list the minimum owner-level fixes required. Never accept "acceptable" or "by design" closures, or do-not-re-raise lists; never hold for minor polish. If you drafted exact replacement code, a different fresh reviewer must review it.
