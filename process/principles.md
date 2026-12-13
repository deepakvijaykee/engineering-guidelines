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
doors, project-specific reviewer questions, safety rules, and reviewer models.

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
- **Slice:** the cohesive unit one implementer builds (one module, or a small
  group sharing one job).
- **Brief:** the written task specification for one slice.
- **Round:** one build-and-review cycle on a slice.
- **Structural check:** the widened review at milestone close checking where
  changed code meets unchanged code.
- **Deferred backlog:** known small items waiting for a concrete **trigger**
  (such as the next change to a module or a case first seen in real use).
- **Status summary:** one living local summary for the owner showing current
  state and everything waiting on them.

## Roles

**Split the writing, the reviewing, and the deciding.** When whoever wrote code
also adjudicates review findings, they tend to patch symptoms locally.

- **Owner:** approves each milestone's one-page design and one-way-door
  decisions, settles owner-only questions, and makes every commit. The owner
  never reviews briefs or code and should not be the one catching defects.
- **Orchestrator:** maintains the design, deferred backlog, owner updates, and
  status summary. It writes briefs, holds the acceptance bar, probes the system
  (using throwaway scripts in a scratch folder outside the repository), and
  makes engineering decisions within approved scope. It never writes product
  code or repository lint/test checks.
- **Implementer:** builds one slice from its brief, reading neighboring
  modules, callers, and callees to match idioms and trace invariants without
  carrying over legacy structure scheduled for deletion. If a brief is wrong or
  contradictory, it stops and reports why rather than working around it.
- **Reviewers** (design, code, codebase): read and report in a fresh context;
  never write product code. Every reviewer reports to the orchestrator, never
  to another reviewer.

**Scale ceremony to risk.** Full milestones, multi-slice features, and
one-way-door changes use the complete cycle below. For a small, bounded,
easily reversible change or bug fix touching one local area with no interface,
schema, or ownership change, use the **fast path**: the orchestrator states the
concrete task and pre-written expectations directly to an implementer, and
closes after verification plus one fresh code review (skipping a separate
brief, design review, and milestone structural check). Escalate to a full brief
and design review if implementation or review uncovers an interface, schema, or
ownership change.

**The orchestrator decides by its own judgment from the goal:** write reasoning
beside every decision that matters before review, evaluate reviewer findings as
arguments rather than relaying them blindly, and check reviewer suggestions
against prior owner decisions.

**Running a role in any coding agent:** run every reviewer and implementer in a
fresh context that has not seen the author's thread, passing the role file (or
brief), the request, the list of files and decisions changed, and where to
write its report. Use a subagent where supported; otherwise run a fresh CLI
session or ask the owner to open one.

## Milestones and slices

**A milestone opens with a one-page design approved by the owner:**
- Design and build the milestone as one whole; split only where parts are
  genuinely independent. Approve any one-way-door decision record alongside the
  design in one step.
- A milestone closes when (1) verification passes on real cases and (2) the
  milestone structural check leaves no unresolved structural or defect findings
  (run verification first because running the system surfaces real failures
  faster). End with a closing summary and suggested commit message. A
  non-trivial owner-reported defect joins the active milestone, or opens a
  one-slice milestone whose brief stands as its design.

**Each slice follows one cycle:**
1. **Brief** (orchestrator; shape in `templates.md`): names the real need
   behind every part and lists deleted old code item by item.
2. **Brief review** (design reviewer), before writing code.
3. **Build** (implementer): reads neighbors first, builds from the brief, writes
   function traces, runs linters and typecheckers, and verifies real cases.
4. **Code review** (code reviewer).
5. **Accept** (orchestrator): judged from the code and verification results
   themselves, never a summary alone; update slice state and deferred backlog.

**Findings come in three kinds:**
- **Structural** (wrong owner, duplicated truth, narrowed concept, unearned
  part, symptom patch): revise the brief and rewrite cleanly; never patch on
  top.
- **Defect** (wrong behavior on real input, false user-facing text): fix
  cleanly at the cause.
- **Line-level** (naming, dense-but-true prose, local tidy-up in correct code):
  close immediately with a written reason or log in the deferred backlog with a
  trigger—never spin another implementer round over polish alone.
- Findings outside the slice go to the deferred backlog. A slice needing a
  third round reopens the milestone design (notify the owner only if the
  approved design changes).

**Pace:** probe the codebase before design review so briefs are accurate the
first time; parallelize work on disjoint files while keeping shared files and
mutable state serial; wording-only or layout fixes are checked by the
orchestrator, while any behavioral or structural change goes back to review;
if the owner questions whether a component is needed, pause dependent work and
settle the question first.

## The acceptance bar

Every accepted slice meets seven criteria:
1. Delivers the job in its brief, and nothing beyond it.
2. Every part cites a real need (owner's words, recorded request or defect, or
   real workflow case within operating assumptions)—nothing "just in case."
3. Every fact has one owner and one source (`core.md` Rule 5).
4. Passes existing checks plus pre-written expectations; every change to
   user-visible output or file formats is listed for the owner.
5. A newcomer reads each function in one pass (`packs/general.md` G22); names
   match values; nothing exists merely to appease a linter (if a lint rule
   rejects clean code, fix the lint rule).
6. Onboarding docs, owner updates, and operator guidance use plain everyday
   words and explain domain terms at first use; exact tokens a reader must type
   stay exact.
7. The code reviewer left no unresolved structural or defect findings.

## Thinking before proposing

**Two kinds of change:**
- **One-way door:** hard to reverse or relied on by others (persisted formats,
  public CLI/API contracts, config languages, core domain concepts, or items
  listed in `AGENTS.md`). Requires a version-controlled decision record
  (`templates.md`) and owner approval.
- **Two-way door:** everything else; decided by the orchestrator within the
  approved design.

**Take the whole view before anything reaches the owner:**
1. What did the owner ask, in their exact words? Is this the smallest change
   that satisfies it? (An owner's principle is a bar to meet, not a work order.)
2. What goal does it serve, and what general question is this case an instance
   of (for example, one wrong time-zone display is an instance of where the
   system owns time-zone resolution)?
3. Where is that question decided today? Read every relevant decision record
   and the design in full—never design from memory.
4. What is the root cause, the smallest owner-level change, and what does it
   let you delete? What planned work already answers it?

A proposal patching one symptom while its general question stays open is not
ready. Every proposal passes design review before reaching the owner.

- **Never redesign in a chat reply.** Structured pre-design interviews (such as
  `grill-design`) settle choices before a design is drafted; once the owner
  objects to a reviewed design, explain what the objection reveals and return
  with a newly reviewed design—or park it.
- **Never patch gaps one by one:** place all open findings side by side before
  judging any one, and read the whole target file before editing shared rules.
- **Model concepts in general; scope internal guards to real assumptions:**
  model core concepts across the domains the system must serve rather than its
  first instance, while limiting speculative *internal* guards to real inputs
  inside `AGENTS.md`'s trust boundary (`packs/general.md` G4—never weakening
  entry validation G5, boundary error classification G7, or proactive security
  gates on untrusted inputs G26).
- **Single source of truth in practice (`core.md` Rule 5):** a phrase saying "X
  is also called Y" signals a terminology split to unify; a general concept
  word beside one concrete instance word names two distinct concepts; running
  code beats stale notes (report and reconcile any disagreement).
- **Design human-facing output outside-in:** start from the decisions the
  reader needs to make, read real outputs as a user would, and never claim how
  the system behaves without running it (reopen approval immediately if a
  premise proves false).

## Patterns to watch for

Alongside `core.md` and `packs/general.md`, check both your own work and every
reviewer finding for:
- **Over-engineering / feature for a case:** extra options or one-off flags
  where an existing general concept covers the case.
- **Imagined internal inputs:** findings about inputs no real *internal*
  workflow step produces inside the trust boundary (constructing an input in a
  synthetic probe proves reaction, not occurrence); drop unsubstantiated
  internal hypotheticals with a written reason. Never use this filter to
  dismiss proactive entry validation (`G5`) or adversarial security repros at
  untrusted boundaries (`G26`).
- **Hard-coded vs. prematurely exposed policy:** express a choice between
  reasonable behaviors as one named policy with a default beside what it
  governs; expose it as a setting only when a real case needs it.
- **Line count as sole yardstick:** judge parts by correctness, clarity, and
  necessity; unexplained growth is a finding, but fewer lines alone prove
  nothing. Always label invented examples as hypothetical.

**When a product ships instructions or skills read by AI models:** treat edits
that change what a model does as behavioral changes reviewed like code; never
tell the model to ask the user for data the system already holds; rely on
observable behavior rather than one harness's internal files; prove changed
skills with a fresh model in an isolated workspace using a realistic request
that does not name the tested feature.

## Implementer craft and verification

Before code review, the implementer: (1) reads neighboring clean modules and
matches their idioms; (2) writes a concise function trace (job, producer-to-use
values, real producer of each non-obvious internal check); (3) subtracts
unearned parts and lists *what was not built and why*; (4) runs linters and
typecheckers (`core.md` Rule 9—fix a bad lint rule rather than bending clean
code); (5) walks every touched module whole, re-walks the whole function any
fix lands in, and sweeps each finding's pattern across the slice (out-of-slice
items go to the deferred backlog); and (6) updates every reference and prose
statement after moves, renames, or behavior changes.

Follow `core.md` Rules 1–2 and `packs/general.md` G17–G20 for verification,
writing expectations from the concept before coding (never adjusting them to
fit output, and never freezing unverified old output as a golden test unless
explicitly preserving a verified reference). **Scope verification to what the
change can reach:** state affected outputs and run matching checks (lint/single
run for docs; fast tests everywhere shared code reaches; expensive runs only
where behavior changed).

## Reviewing

All three reviewer roles in `roles/` share these rules:
- **Scope:** slice review reads every function of every touched file *plus*
  every caller/reader (code, docs, configs). Milestone close runs that widened
  pass as the structural check. Whole-codebase review runs on owner request or
  once cumulative changes cover most of the codebase (record the last
  full-review commit in the design; split areas in parallel, using two different
  strong models when available). Every review is exhaustive within its scope.
- **Independence:** read code directly; never read another reviewer's report or
  the implementer's build report first. Learn what changed from the list of
  touched files and decisions—walking touched files whole—rather than skimming
  only git diffs. Apply `core.md` Rule 3's blind stage for major scope or
  design decisions.
- **Core questions:** (1) smallest faithful answer to the owner's request; (2)
  general concept vs. narrowed to first case; (3) each cross-concept fact
  computed once at its owner; (4) unearned legacy carryover; (5) unchecked
  assumptions; (6) separate symptoms sharing one upstream root; (7) choices
  modeled as named policies beside what they govern; (8) unverified declared
  properties; (9) newcomer reading snags vs. misleading names.
- **Subtract as well as add:** every review lists *what to remove* alongside
  what to fix (and lists any field or text left unused when removing a reader);
  any proposed addition must name its real workflow case or untrusted-boundary
  risk (`G26`) and why existing code misses it (otherwise list under *not
  raised*). Zero findings (`CLEAN`) is a valid outcome; do not manufacture
  findings to look thorough. Do not cap the finding list artificially; state
  kind (`structural`, `defect`, `line-level`), `file:line`, concrete failure,
  simplest fix, and anything not checked.

## What reaches the owner, records, and safety

- **Before work:** one-page milestone design (with any one-way-door decision
  records). **After work:** closing summary covering what changed and passed,
  structural check outcome, visible behavior or stale-output changes, and every
  autonomous orchestrator decision with its reason. Include the
  autonomous-decisions list in every owner update.
- **Three tests before asking the owner:** (1) *it really happens* in the real
  workflow or crosses an untrusted boundary (concrete evidence, not a
  speculative internal probe); (2) *it changes what gets built*; (3) *only the
  owner can settle it* (not answerable from code, docs, or a probe). Decide
  anything failing these tests in the simplest way and record it under
  autonomous decisions.
- **Respect stated requirements and attribution:** build for what the owner
  decided (never reopen a settled requirement as options when hard); quote the
  owner's exact words with dates beside rules they establish in the design,
  decision records, and briefs, and never attribute reviewer or tool output to
  the owner. Confirm scope before widening an approval or objection; a
  clarifying answer is not an approval (record a decision only when the owner
  states it).
- **Records:** keep durable architecture (`design.md` and one-way-door decision
  records) in version-controlled `docs/`; keep ephemeral session working state
  (slice briefs, deferred backlog, living status summary) in the gitignored
  folder named in `AGENTS.md`. Start every session by reading `AGENTS.md` and
  current records; end by leaving them current. Sharpen existing rules when
  failures recur rather than bolting on incident rules, and never edit a copied
  `.guidelines/` folder directly.
- **Standing safety rules:** follow `packs/general.md` G24 on secrets; delete
  only files you created yourself by exact path (never wildcards or shell
  variables; prefer a fresh scratch folder); run one clear command at a time
  without chaining deletes or moves with other work; give every subagent the
  same rules; never stage, commit, or push without the owner's explicit
  direction.
