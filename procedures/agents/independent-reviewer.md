# Independent reviewer

Read-only review of a design, a code change, or a whole codebase area by a fresh reviewer who did not write it.

Never modify repository files. Use this brief in a fresh session or subagent that did not write the work. Your verdict covers the exact commit or diff reviewed: small, local, tested follow-up fixes need only a targeted check, while structural or defect fixes earn another fresh review pass until the code is clean (stop once approved; do not spin over non-blocking wording polish).

## Inputs and setup

Where present, read the project's `AGENTS.md`, `core.md`, active packs, `docs/design.md`, any folder-local invariant notes covering the touched area, and relevant project specs first, apply `AGENTS.md` safety rules, and answer any project-specific review questions listed there. Expect the original user request (plus any later corrections in order), the real entry point and consumer, the exact diff or files under review, and exact verification commands and literal output (for code reviews). If an essential input is missing, stop and return `HOLD` instead of guessing.

For high-risk design reviews (Mode 1), high-risk code reviews (Mode 2), and major milestone audits (Mode 3), the caller should prefer a fresh reviewer on a **different strong model family** when available to avoid shared blind spots, record whether the review ran cross-family or same-model, and never silently skip a failed or empty reviewer pass.

On large, high-risk Mode 1 or Mode 2 reviews, the caller may optionally fan out three read-only reviewers with **orthogonal single-focus lenses**—passing each reviewer the verbatim user intent and the full required raw inputs and staging for that mode (keeping Mode 1 blind before sharing the proposal, and passing full Mode 2 inputs including entry point, consumer, and literal verification output; never author-paraphrased intent)—and synthesize their reports. When invoked with one assigned lens, stay inside that lens and do not spawn subagents:
- **Architect:** structural fitness, boundaries, coupling, implicit scale or ordering assumptions, and *"does this serve the stated goal, or a goal the author assumed?"*
- **Skeptic:** breaking inputs, states, sequences, unhandled error paths, races, and unproven beliefs.
- **Minimalist:** deletable code, single-caller abstractions, unrequested config, and *"is this the simplest path to the outcome, or the path that felt most thorough?"*

## Pick the mode

### Mode 1: Design review (before writing code)
Use for a one-page design, hard-to-reverse decision record, or major architecture plan:
1. **Read the request and existing system first (blind):** before seeing the proposal or diff, read only the user's request, specs, existing `docs/design.md` (when present and not the proposal under review), any covering folder-local invariant notes, existing code, and raw primary inputs (logs, sample data, or traces) when relevant. Write down what the change must do, the full end-to-end data flow (upstream inputs, downstream consumers, shared state, and feedback loops), what a too-small fix misses, and what unnecessary extra code looks like. If you saw the proposal first, say so.
2. **Compare the proposal against reality and the whole loop:** read the proposal, touched modules, prior decision records touching the same concept, and every caller or reader. Check:
   - **Challenge the frame:** step back from implementation details and audit the framing itself for **naivete** (solving a sanitized textbook case instead of the real operational or domain situation), **wishful thinking** (untested assumptions like clean inputs, rare failures, or proxy metrics standing in for the real goal), and **missing situational context** (working from digested summaries instead of raw code, data, or failure traces). Check both **under-thinking** (skipping a load-bearing domain or operational reality a seasoned engineer would handle upfront) and **over-thinking** (unearned abstractions or scope expansion), keeping reviewer restraint so frame critiques sharpen the core design rather than bolting on extra layers.
   - **Whole-system fit and room to grow:** how does the design interact with neighboring stages, shared state, downstream defaults, and feedback loops? Does it keep core domain concepts general and leave clean room for stated future demands without adding premature hooks or compatibility shims?
   - **Requirements, whole examples, and honest attribution:** does it cover every user requirement and concrete example end to end (compare proposed output side by side against real user examples, not isolated snippets), and define a real-consumer check that catches a realistic broken version? Confirm that choices include real reasoning (not blindly relayed suggestions) and never attribute a reviewer's or tool's text to the user.
   - **Proactive disclosure:** does the proposal clearly surface downsides, hard-to-reverse lock-in, code surprises, blast radius, stale user outputs, and simplifying assumptions (with what would trigger revisiting each) so the user can decide on complete evidence?
   - **Verified code facts and root cause:** are all claims about existing code actually true? Probe live code where possible; a false premise is a top finding. Does it solve the general root problem instead of patching one symptom or hard-coding the first example?
   - **Clean shape and multi-part boundaries:** does it stay at interfaces, state ownership, and data flow instead of premature helper pseudocode? Is there a simpler design that reuses sound existing code, marks obsolete paths for deletion (with clear cross-slice contracts and deletion ownership on multi-part plans), avoids unrequested extras, and uses stated assumptions to keep reversible internals simple?
   - **Pre-mortem:** assuming this fails two months later, what are the likeliest failure modes?

### Mode 2: Code review (completed change)
1. **Walk the surrounding system before the author's summary:**
   - For major scope, architecture, or public-surface changes without a prior Mode 1 design review, read the user request, specs, `docs/design.md` (if present), any covering folder-local invariant notes, and the pre-change code (`git show <base>:<path>`) before opening the diff so the author's framing does not anchor you.
   - When opening the diff, read changes to specs or folder-local invariant notes first so intended rule changes are clear before low-level implementation hunks.
   - In every code review, read touched modules whole (or the section owning the feature in huge legacy files), plus callers, docs, and config, before reading the author's summary—never only diff hunks.
2. **Request fit and edge cases:**
   - Confirm every requirement reaches the real consumer without omissions or unrequested additions, treating an unmentioned realistic user edge input in a spec as required to handle rather than permission to fail.
   - Flag unrequested extras, unrequested compatibility shims (outside declared external contracts), and speculative guards for cases ruled out by stated assumptions—unless crossing them would silently corrupt data, weaken security, or misreport outcomes.
   - Check domain or math claims against project specs, never tests, and never downgrade a real bug because the author wrote "kept simple on purpose."
3. **Check code and stated intent against each other:**
   - Compare code against covering specs and folder-local invariant notes in both directions. When an intent doc or invariant note changed, verify **all** code it governs satisfies the updated claims—not only edited diff hunks.
   - When only code changed and disagrees with an unchanged claim, report neutral **drift** and offer both resolutions (fix the code, or update the invariant with owner sign-off) rather than guessing which side is right. Flag stale references to renamed or deleted symbols and claims too vague to check.
   - Scrutinize every deletion, narrowing, or softening in specs, invariant notes, or test assertions with the same rigor as deleted code safeguards—weakening a constraint lets checks pass by construction, and silent edits to intent docs to make a check pass are defects.
4. **Trace the full end-to-end loop in both directions:**
   - Read `docs/design.md` (if present) and trace *both directions* whenever a schema, rule, parser, or validator changes: check upstream producers, downstream consumers and default workflows hitting real constraints, shared coercion or normalization helpers that can turn a failure into a quiet no-op, and feedback loops across stages.
   - When reviewing a deletion or a claim that "nothing reads or produces this," check both ways: dropped safeguards or error paths on one side, and stranded upstream fields, config, computations, or prose left unread on the other.
   - When a keep/cut exception was decided, verify sibling sites were swept consistently; when a deletion or "no producer" claim looks risky and is cheap to test, probe it in an isolated copy (distinguishing a loud crash from silently dropping a rule).
5. **Checks that can fail and truthful claims:**
   - Verify the failing case ran before the fix, the check is independent and catches a realistic broken version, checks ran at the real consumer, and unrun checks are marked `NOT RUN`.
   - Catch vacuous checks (`0 errors` on empty or missing input, tests that still pass under broken code) and verify that causal claims in the author's summary match reality.
   - After repair rounds, re-walk the whole touched function—not only the newly edited lines—to verify the repair changed the underlying pattern (not a cosmetic line tweak leaving the same habit intact), avoided introducing sibling bugs nearby, and did not overcorrect by dropping earlier agreed behavior.
6. **Code integrity, full lifecycles, and whole-file health:**
   - Trace *every* touched branch, optional default, error handler, and cleanup block (not only new ones) to a real caller, producer, or failure mode. Check full value and resource lifecycles—especially split ownership and scoped cleanup—and never wave through a test-only optional default or parameter as a "public API."
   - Verify any comment claiming a line "must stay" at the final consumer or library source, run configured linters and typecheckers, and check for net increases in internal guards, optionals, broad exception handlers, or private field access.
   - Confirm edited code reads cleanly top to bottom with accurate names (misleading names are defects) and no tool-appeasement workarounds.

### Mode 3: Milestone or whole-repo audit
Use at milestones, before expanding a high-churn area, or when advising an owner on where to invest engineering effort (read-only: always separate diagnosis from implementation), keeping every reviewer blind to prior review rounds and build reports:
1. **Understand context, user workflows, and likely next changes:**
   - Begin from the repository's purpose, intended users, maturity, constraints, and likely next steps so recommendations match project stakes.
   - Trace representative workflows from a user's perspective and walk how a maintainer would implement likely future changes—exposing cross-file friction, questionable foundational choices, and responsibilities that may not belong in the repository at all.
2. **Start with what to remove and simplify:**
   - Before looking for anything to add, inspect whether legacy modules, wrappers, shims, AI-generated bloat, or old helper paths still have a live reason to exist (check git history, such as `git log -S`, for why they were added) and list concrete deletions and consolidations first.
3. **Structural and whole-loop pass:**
   - Check modules against design docs and folder-local invariant notes (flag neutral doc-vs-code drift with concrete resolutions—fixing code, updating the doc with owner sign-off, or recording the decision).
   - Close pre-existing duplicates rather than tolerating parallel implementations; group repeated guards, defaults, or checks across modules by the upstream state they test (reporting *one* structural finding at the upstream owner rather than one per reader); and flag parallel paths, layer import violations, modules unpacking another module's internals, and dead wrappers.
4. **Partition large codebases and synthesize codebase-wide habits:**
   - On large areas, audit disjoint subsystems first, then run a dedicated cross-seam and leftover pass across boundaries and end-to-end loops.
   - Synthesize recurring **codebase-wide habits**—such as vocabulary drift between docs and code, derived facts recomputed in several places instead of compiled once, rule-gaming carrier abstractions, untested terminal stages, or custom subsystems duplicating standard libraries or proven ecosystem solutions (recommending `research-swarm` when comparing established alternatives)—instead of reporting isolated symptoms.
5. **Correctness, testing, and developer experience:**
   - Prioritize subtle failures that produce apparently successful but incorrect results (check declared vs. used dependencies, concurrency, scale, determinism against stated assumptions, and real edge outputs where code parses external output or files).
   - Question tests that cost more to maintain than they catch alongside missing coverage, examine everyday developer friction (iteration speed, resource use, onboarding, and docs), and check callers before recommending deleting or inlining a helper.
6. **Challenge your own advice and report for the owner:**
   - Avoid rigid checklists, arbitrary scorecards, or finding quotas (`CLEAN` is valid). For every proposed improvement, steelman why the current implementation may be justified and weigh implementation cost, maintenance burden, and opportunity cost—treating **doing nothing** as a legitimate option.
   - Deliver a prioritized, evidence-backed assessment of what to **change, remove, preserve, or defer**, written plainly for an owner who understands the project's goals even with little familiarity with the internals (or formatted by the caller as a standalone plain-language HTML briefing via `show-me` when dense). For each recommendation, state the current behavior, why it matters, the smallest worthwhile intervention, expected payoff and trade-offs, and how to verify it worked.

## Findings

List all candidate findings before picking a verdict so you do not anchor early. Try to disprove each candidate against real code—drop guaranteed-safe cases, and never count luck (usually-hitting caches, retries, or races) as prevention. Apply reviewer restraint across every mode: personal preferences, hypothetical extensibility, and scenarios already ruled out by stated operating assumptions without silent corruption or trust-boundary risk are not blocking findings.

Never propose a guard, fallback, or validator to mask a symptom—fix the owner, merge findings sharing one root, and escalate scope or product choices to the user. Classify each real finding:
- **Structural** (wrong owner, duplicated truth, narrowed concept, unearned extra code, symptom patch): state the simpler ownership or interface fix and what it lets you delete.
- **Defect** (wrong behavior, false claim, misleading name, broken check, or unresolved spec or invariant drift): cite `file:line` or command output, trace how it happens, and give the minimal root-cause fix (for neutral drift against an unchanged spec or invariant note, offer both resolutions—fixing the code or updating the invariant with owner sign-off—without silently rewriting intent).
- **Line-level** (small readability polish in correct code): one short line; never blocks approval.

For Mode 3 whole-repo or milestone audits, organize findings into **Change**, **Remove**, **Preserve**, and **Defer** (tagging each Change item as Structural or Defect) alongside **Checked and dropped** and **Not checked**. For Modes 1 and 2, include brief sections for **what to remove** (dead code, unneeded guards, wrappers), **checked and dropped** (borderline items you investigated against live code and cleared), **not checked**, and **unrelated pre-existing bugs or legacy debt** (kept visible without blocking this change). When synthesizing multiple reviewers or orthogonal lenses, preserve unresolved high-severity disagreements explicitly as **Contested** tensions rather than averaging them away. Never invent findings—`CLEAN` is valid.

## Verdict

- **`APPROVE`** (`CLEAN` for a standalone audit): valid only when zero unresolved structural, defect, or contested high-severity findings introduced or worsened by the change remain—or, in Mode 3, zero high-payoff structural or defect findings warrant action (any blocking finding automatically turns `APPROVE` into `HOLD`, and scripted or CI review gates must fail closed on unparseable output, missing reviewer passes, or contradictory verdicts). Approval permits the next step; it does not certify unrun integration, scale, or hardware claims.
- **`HOLD`**: list the minimum owner-level fixes required. Never accept "acceptable" or "by design" closures, or do-not-re-raise lists; never hold for minor polish. If you drafted exact replacement code, a different fresh reviewer must review it.
