# Owner-led work with AI agents: principles

This document defines an optional multi-role workflow built on top of `core.md`
and `packs/general.md` (plus any specialized packs the project loads). It holds
for any coding agent, any model, and any session. Engineering, boundary, and
verification rules live in `core.md` and `packs/`; this file defines roles,
milestones, review cadence, and owner communication without restating them.

Each adopting project keeps one short **project file (`AGENTS.md`)** at its
root holding only project-specific facts: goal and domain terms, authority
documents, coding packs, durable docs and local scratch paths, commands and
verification setup, operating assumptions, compatibility contracts, one-way
doors, project-specific reviewer questions, and safety rules.

## Key terms

- **Owner:** the person whose codebase this is.
- **Orchestrator:** the main session the owner talks to; it leads, plans,
  verifies, and decides.
- **Implementer:** an agent that builds one slice from a written brief (or a
  direct small-change request on the fast path).
- **Reviewer:** a read-only agent in a fresh context (`roles/design-reviewer.md`,
  `roles/code-reviewer.md`, or `roles/codebase-reviewer.md`).
- **Design:** the version-controlled standing document describing the system's
  parts, active decisions, slice status, and milestone list.
- **Milestone:** a recognizable body of work (a feature, subsystem, or area
  cleanup).
- **Slice:** one cohesive vertical working unit an implementer builds and
  verifies along a real path (never an unverified horizontal layer).
- **Brief:** the written task specification for one slice.
- **Round:** one build-and-review cycle on a slice.
- **Structural check:** the milestone-closing review run by
  `roles/codebase-reviewer.md` over milestone-touched modules and every
  caller/reader where changed code meets unchanged code.
- **Status note:** optional compact local note pointing the owner to open
  decisions, active milestones, and tracked out-of-slice structural debt.

## Roles

**Split the writing, the reviewing, and the deciding.** When whoever wrote code
also adjudicates review findings, they tend to patch symptoms locally.

- **Owner:** approves each milestone's one-page design and one-way-door
  decisions, settles owner-only questions, and makes every commit. The owner
  never reviews briefs or code and should not be the one catching defects.
- **Orchestrator:** maintains the design, owner updates, and any local status
  note. It writes briefs, holds the acceptance bar, probes the system (using
  throwaway scripts in a scratch folder outside the repository), and makes
  engineering decisions within approved scope. It never writes product code or
  repository lint/test checks.
- **Implementer:** builds one slice from its brief, reading neighboring clean
  modules, callers, and callees to match idioms and trace invariants without
  carrying over legacy structure scheduled for deletion. The brief's bar is the
  whole bar: implementers never invent extra gates or spawn duplicate reviewers,
  and report pre-existing unrelated base issues in one line rather than blocking
  on them. If a brief is wrong or contradictory, it stops and reports why rather
  than working around it.
- **Reviewers** (design, code, codebase): read and report in a fresh context;
  never write product code. Every reviewer reports to the orchestrator, never
  to another reviewer.

**Scale ceremony to risk.** Full milestones, multi-slice features, and
one-way-door changes use the complete cycle below. For a small, bounded,
easily reversible fix touching one local area with no interface, schema, or
ownership change, use the **fast path**: the orchestrator states the concrete
task and pre-written expectations directly to an implementer, and closes after
verification plus one fresh code review (skipping a separate brief, design
review, and milestone structural check). Escalate to a full brief and design
review if implementation or review uncovers an interface, schema, or ownership
change.

**The orchestrator decides by its own judgment from the goal:** write reasoning
beside every decision that matters before review, evaluate reviewer findings as
arguments rather than relaying them blindly, and check suggestions against
prior owner decisions.

**Running a role in any coding agent:** run every implementer and reviewer in a
fresh context that has not seen the author's thread (use a subagent where
supported; otherwise run a fresh CLI session or ask the owner to open one).
Give each implementer its slice brief (or fast-path request). Give each
reviewer the matching file in `process/roles/`, the request, the list of files
and decisions changed, literal verification commands and output (for code
review), and where to write its report—never pre-judging findings (no *"do not
flag X"*). For major scope or architectural design reviews, run the **blind
stage** in turn 1 *before* sharing the proposed design or brief (`core.md` Rule
3).

## Milestones and slices

**A milestone opens with a one-page design approved by the owner:**
- Design and build the milestone as one whole; split only where parts are
  genuinely independent. Approve any one-way-door decision record alongside the
  design in one step.
- A milestone closes when (1) verification passes on real cases and (2) the
  milestone structural check (`roles/codebase-reviewer.md`) leaves no
  unresolved structural or defect findings introduced or worsened by the
  milestone (run verification first because running the system surfaces real
  failures faster). End with a closing summary and suggested commit message. A
  non-trivial owner-reported defect joins the active milestone, or opens a
  one-slice milestone whose brief stands as its design.

**Each slice follows one cycle:**
1. **Brief** (orchestrator; shape in `templates.md`): names the real need
   behind every part and the obsolete paths or concepts to delete.
2. **Brief review** (`roles/design-reviewer.md`), before writing code.
3. **Build** (implementer): reads neighbors first (pinning outer behavior with
   a passing check before moving structure on refactors, per `packs/general.md`
   G19) and builds from the brief. Notes the real basis for non-obvious
   branches, defaults, error handlers, and lifecycles. Runs linters and
   typecheckers, walks touched files whole, updates affected docs/prose, and
   verifies real cases against pre-written expectations.
4. **Code review** (`roles/code-reviewer.md`).
5. **Accept** (orchestrator): judged from the code and literal verification
   results themselves, never a summary alone; update slice state and records.

**Findings come in three kinds (`core.md` Rule 9):**
- **Structural** (wrong owner, duplicated truth, narrowed concept, unearned
  part, symptom patch): revise the brief and rewrite cleanly; never patch on
  top.
- **Defect** (wrong behavior on real input, false user-facing text, factually
  misleading names): fix cleanly at the cause.
- **Line-level** (stylistic naming, dense-but-true prose, local tidy-ups in
  correct code): fold into an already-needed repair round (or apply directly
  for wording-only doc edits), and otherwise drop—never spin another
  implementer or review round over polish alone, and never edit reviewed
  product code after `accept` without re-review.
- **Out-of-slice findings:** ignore minor line-level polish outside scope;
  surface real out-of-slice **structural or defect** findings visibly for the
  owner (assigned to a milestone or deferred with owner agreement, per
  `core.md` Rule 9).
- Across repair rounds, hold agreed requirements, prior constraints, working
  substance, and rejected approaches intact (`core.md` Rule 9). If a slice
  still surfaces structural or behavioral defects after 2–3 rounds, stop
  patching and reopen the milestone design (notify the owner if the approved
  design changes).

**Pace:** probe the codebase before design review so briefs are accurate the
first time. Parallelize work on disjoint files while keeping shared files and
mutable state serial. Wording-only doc or layout updates checked by the
orchestrator do not need a second review round, while any behavioral or
structural change goes back to review. If the owner questions whether a
component is needed, pause dependent work and settle the question first.

## The acceptance bar

Every accepted slice meets five workflow checks on top of `core.md` and `packs/`:
1. Delivers the job in its brief, and nothing beyond it; every part cites a
   real need (owner's words, recorded request or defect, or real workflow case).
2. Passes existing checks plus pre-written expectations scoped to everything
   the change can reach (lint/single run for docs; fast tests everywhere shared
   code reaches; expensive runs only where behavior changed); every change to
   user-visible output or file formats is listed for the owner.
3. Owner updates and operator guidance use plain everyday words suited to their
   reader; exact tokens a reader must type stay exact.
4. No workaround exists merely to appease a linter (fix the lint rule if it
   rejects clean code).
5. The code reviewer left no unresolved structural or defect findings
   introduced or worsened by the slice.

## Thinking before proposing

**Two kinds of change:**
- **One-way door:** hard to reverse or relied on by others (persisted formats,
  public CLI/API contracts, config languages, core domain concepts, or items
  listed in `AGENTS.md`). Requires a version-controlled decision record
  (`templates.md`) and owner approval.
- **Two-way door:** everything else; decided by the orchestrator within the
  approved design.

**Take the whole view before anything reaches the owner:**
1. What did the owner ask, and what is the smallest change that satisfies it?
   (An owner's principle is a bar to meet, not a work order.)
2. What goal does it serve, and what general question is this case an instance
   of (for example, one wrong time-zone display is an instance of where the
   system owns time-zone resolution)?
3. Where is that question decided today? Read every relevant decision record
   and the design in full—never design from memory.
4. What is the root cause, the smallest owner-level change, and what does it
   let you delete? What planned work already answers it?

A proposal patching one symptom while its general question stays open is not
ready. Every proposal passes design review before reaching the owner.

- **Review revised designs before building:** align briefly with the owner in
  chat if needed, then update and review the design document rather than
  building from an unreviewed chat sketch.
- **Never patch gaps one by one:** place all open findings side by side before
  judging any one, and read the whole target file before editing shared rules.
- **Keep general concepts separate from concrete instances:** do not swap a
  general concept and its first concrete example as synonyms, and expose a
  choice between reasonable behaviors as a setting only when a real case needs
  it (otherwise keep one named constant beside what it governs).
- **Design human-facing output outside-in:** start from the decisions the
  reader needs to make, verify live outputs rather than stale notes, label
  invented examples as hypothetical, and reopen approval immediately if a
  premise proves false.

## Reviewing

Detailed per-role checklists live in `roles/design-reviewer.md`,
`roles/code-reviewer.md`, and `roles/codebase-reviewer.md`. Across all roles:
- **Independence:** read touched code whole before reading another reviewer's
  report or the implementer's build report. Use `git diff` or history to check
  scope and intent, never as a substitute for reading the surrounding code.
- **Cadence:** slice review covers touched files plus their callers/readers;
  milestone close runs `roles/codebase-reviewer.md` as the widened structural
  check; whole-codebase review runs on owner request or once cumulative changes
  cover most of the codebase (split areas in parallel, using different strong
  models when available).
- **Evidence, assumptions, and subtraction:** every review lists *what to
  remove* alongside what to fix (including fields or prose left unused when
  removing a reader). Apply symmetrical discipline: flag unrequested additions,
  unrequested backward-compatibility shims, and code written for unrealistic or
  out-of-envelope scenarios as structural overbuild, while dropping
  unsubstantiated internal hypotheticals and never demanding code for scenarios
  already ruled out by stated operating assumptions (unless crossing them
  causes silent corruption or breaches a trust boundary—never using this filter
  to dismiss entry validation `G5` or untrusted-boundary security `G26`). Zero
  findings (`CLEAN`) is a valid outcome; do not cap findings artificially or
  manufacture findings to look thorough.

## What reaches the owner, records, and safety

- **Before work:** one-page milestone design (with any one-way-door decision
  records). **After work:** closing summary covering what changed and passed,
  structural check outcome, visible behavior or stale-output changes, any
  out-of-slice structural or defect findings, and material autonomous
  orchestrator decisions with their reasons.
- **Three tests before asking the owner:** (1) *it really happens* in the real
  workflow or crosses an untrusted boundary (concrete evidence, not a
  speculative internal probe); (2) *it changes what gets built*; (3) *only the
  owner can settle it* (not answerable from code, docs, or a probe). Decide
  anything failing these tests in the simplest way and note material calls in
  the owner update.
- **Respect stated requirements and attribution:** build for what the owner
  decided (never reopen a settled hard requirement as options), distinguish
  explicit owner requirements from agent or reviewer judgment, and never
  attribute reviewer or tool output to the owner. Confirm scope before widening
  an approval or objection; a clarifying answer is not an approval.
- **Records:** keep durable architecture (`design.md` and one-way-door decision
  records) in version-controlled `docs/`; keep ephemeral session scratch (slice
  briefs and any compact status note pointing to `docs/`) in the gitignored
  folder named in `AGENTS.md`. Start every session by reading `AGENTS.md` and
  current records; end by leaving them current. Sharpen existing rules when
  failures recur rather than bolting on incident rules, and never edit a copied
  `.guidelines/` folder directly.
- **Standing safety rules:** follow `packs/general.md` G24 on secrets; never
  delete outside the task's scoped files or your own scratch folder—verify the
  resolved path first, never run unquoted-variable or broad wildcard deletes,
  and keep destructive file operations separate from routine edits; give every
  subagent the same rules; never stage, commit, or push without the owner's
  explicit direction.
