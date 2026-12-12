# Owner-led work with AI agents: principles

This document defines an optional multi-role workflow built on top of `core.md`
and `packs/general.md` (plus any specialized packs the project loads, such as
`packs/llm-training.md`, `packs/rl-training.md`, or `packs/research-evidence.md`).
It holds for any coding agent, any model, and any session.

Each adopting project keeps one short **project file (`AGENTS.md`)** at its
root. `AGENTS.md` holds only project-specific facts: the project's goal and
domain terms, authority documents, coding packs, where working records live
(including the rule-source log), commands and verification setup, declared
operating assumptions, one-way doors, project-specific reviewer questions,
safety rules, and current model assignments. `core.md`, `packs/`, and this file
say *what* to do; `AGENTS.md` says *where* and *with what*.

## Key terms

- **Owner:** the person whose codebase this is.
- **Orchestrator:** the main session the owner talks to; it leads, plans,
  verifies, and decides.
- **Implementer:** an agent that builds one slice from a written brief.
- **Reviewer:** a read-only agent in a fresh context (`roles/design-reviewer.md`,
  `roles/code-reviewer.md`, or `roles/codebase-reviewer.md`).
- **Design:** the standing document describing what the system is to be—its
  parts, active decisions, slice status, and milestone list.
- **Milestone:** a recognizable body of work (a feature, subsystem, or area
  cleanup).
- **Slice:** the cohesive unit one implementer builds (one module, or a small
  group that shares one job).
- **Brief:** the written task specification for one slice.
- **Round:** one build-and-review cycle on a slice.
- **Structural check:** the widened review at milestone close that checks for
  wrong owners or facts decided twice where changed code meets unchanged code.
- **Deferred backlog:** the list of known small items waiting for a concrete
  **trigger** (such as the next change to a module, or a case first seen in
  real use).
- **Rule-source log:** a local project file recording where each project-level
  workflow rule came from, with the owner's exact words and date.
- **Status summary:** one living summary for the owner showing where work
  stands and everything currently waiting on them.

## Roles

**Split the writing, the reviewing, and the deciding.** When whoever wrote the
code also adjudicates review findings, they tend to patch symptoms where they
appear. Each role has one job:

- **Owner:** approves each milestone's one-page design and one-way-door
  decisions, settles questions only the owner can answer, and makes every
  commit. The owner never reviews briefs or code, and should never be the one
  who catches defects.
- **Orchestrator:** maintains the design, deferred backlog, rule-source log,
  owner summaries, and process notes. It writes briefs, holds the acceptance
  bar, runs and probes the system (using throwaway scripts in a scratch folder
  outside the repo), and makes engineering decisions within approved scope. It
  never writes product code or repository lint/test checks.
- **Implementer:** builds one slice from its brief alone. It reads old code
  only to see what the slice deletes or replaces. If the brief is wrong or
  contradictory, it stops and reports why rather than working around it.
- **Reviewers** (design, code, codebase): read and report in a fresh context;
  never write product code. Every reviewer reports to the orchestrator, never
  to another reviewer.

*Why the split costs what it does.* Role separation adds coordination overhead
on small changes. That is a deliberate trade-off for codebases whose long-term
decay costs more than coordination. Speed comes from clear briefs, parallelizing
independent work, and scoping verification to what a change can reach—never
from skipping a role.

**The orchestrator decides by its own judgment from the goal:**
- Write reasoning in plain words beside each decision that matters before
  review.
- Treat every reviewer finding as an argument to evaluate, not a checklist to
  relay blindly into code or into a question for the owner.
- Reviewers do not know the owner's full history; before acting on a reviewer's
  suggestion, check it against what the owner already decided.

**Running a role in any coding agent:**
- Run every reviewer and implementer in a fresh context that has not seen the
  author's working thread.
- Give it the role file (for a reviewer) or the brief (for an implementer) plus
  a request naming what to review or build, the list of files and decisions
  changed, and where to write its report.
- Use a subagent where the coding agent supports it; otherwise launch a fresh
  non-interactive CLI session or ask the owner to open a fresh session with the
  same file path and request.

## Milestones and slices

**A milestone opens with a one-page design approved by the owner:**
- Design and build the milestone as one whole; split only where parts are truly
  independent. Parts that share a concept are designed and built together.
- Any one-way door the milestone introduces has its decision record approved
  with the design in one step.
- A milestone closes when two conditions hold: (1) verification passes on real
  cases, and (2) the milestone structural check finds nothing structural. Run
  verification before the structural check because running the system surfaces
  real failures faster than reading code. End with a closing summary for the
  owner and the commit.
- A defect reported by the owner joins the active milestone; if none is active,
  it becomes a one-slice milestone whose brief stands as its design.

**Each slice follows one cycle:**
1. **Brief** (orchestrator; shape in `templates.md`): names the real need
   behind every part and lists item by item what old code it deletes. Nothing
   is kept merely because it existed.
2. **Brief review** (design reviewer), before writing code.
3. **Build** (implementer): written once from the brief. Before code review,
   the implementer writes the function trace, runs repository checks/lint, and
   runs verification.
4. **Code review** (code reviewer).
5. **Accept** (orchestrator): judged from the code and verification results
   themselves, never from a summary alone. Update the design's slice state and
   the deferred backlog (removing settled items and recording new ones).

**Findings come in three kinds, and the kind determines the action:**
- **Structural:** wrong owner of a fact, fact decided twice, narrowed concept,
  unneeded part, legacy carryover, or symptom patch where the cause lives
  elsewhere. Revise the brief and rewrite the slice cleanly; never patch on top.
- **Defect:** wrong behavior on a real input, or false user/reader-facing text.
  Fix cleanly at the cause (by an implementer given the brief and defect list).
- **Line-level:** naming, dense-but-true prose, local tidy-up, or a reading
  snag in correct code. Close immediately with a written reason, or record in
  the deferred backlog with a concrete trigger. Never send line-level polish
  back to an implementer or start another round.
- Findings outside the current slice go to the deferred backlog, not into the
  slice under way.
- A slice that needs a third round goes back to the milestone design: the
  design was wrong, not the slice. Notify the owner only if the approved
  design changes.

**Pace:**
- Probe the real codebase before sending a brief to review so the brief is
  accurate the first time.
- Work on disjoint files in parallel (drafting designs/briefs while another
  slice is built; reviewing one slice while building an independent one). Keep
  shared files and shared mutable state (databases, shared working folders)
  serial.
- Wording-only or layout fixes that do not alter behavior are checked by the
  orchestrator; any behavioral or structural change goes back to a reviewer.
- If the owner questions whether a component is needed, pause dependent work
  and settle the whole question before finishing the round.

## The acceptance bar

Every accepted slice meets the same seven criteria:
1. It delivers the job in its brief, and nothing beyond it.
2. Every part names its concrete need (the owner's words, a recorded request or
   defect, or a case produced by the real workflow inside the project's
   declared operating assumptions). Nothing is kept "just in case."
3. Every fact has one owner and one source (`core.md` Rule 5).
4. It passes every existing check on its outputs plus expectations written
   before the code. Every change to user-visible output or file formats is
   listed for the owner.
5. A newcomer reads each function once and understands what it does and why.
   Names match what values hold; comments explain why rather than narrate;
   nothing exists merely to appease a linter (if a lint rule rejects right
   code, fix the lint rule). `packs/general.md` and a clean lint are the floor,
   not the bar.
6. Every text a person or model reads uses plain everyday words, one idea per
   sentence, each domain term explained at first use, and a clear action. Exact
   tokens a reader must type (commands, keys, columns) stay exact and unique,
   introduced alongside plain words.
7. The code reviewer found nothing structural.

## Single source of truth and types of change

Follow `core.md` Rule 5 everywhere (code, printed output, docs, configs), with
four operational clarifications:
- A copy is kept only when cheaper than unifying it, with the written reason.
- A phrase saying "X is also called Y" signals a split; sweep and unify the
  term across the codebase.
- A general concept word beside a concrete instance word (for example, a
  general *message channel* beside *email*, the first channel built) names two
  distinct concepts, not a duplicate.
- Running code is truth over stale design notes; report any disagreement and
  reconcile it.

**Two kinds of change:**
- **One-way door:** hard to reverse, or relied on by others (file formats,
  public CLI/API inputs or outputs, config languages, core domain concepts,
  message standards, or project-declared one-way doors in `AGENTS.md`). Requires
  a decision record (`templates.md`) and owner approval.
- **Two-way door:** everything else; decided by the orchestrator within the
  approved design.

## Thinking before proposing

**Take the whole view before anything reaches the owner** (a proposal, a fix
framed as a decision, or a question):
1. What did the owner ask, in their exact words? Is this the smallest change
   that satisfies it? (An owner's principle is a bar to meet, not a work order.)
2. What goal does it serve?
3. What general question is this case an instance of? (For example, a date
   shown in the wrong time zone is an instance of where the system owns time
   zone resolution.)
4. Where is that question decided today, and by which earlier decision? Search
   decision records and the design and read them in full.
5. What is the root cause and the smallest change at that source? Would a
   simplifying assumption remove the need altogether?
6. What planned work already answers it?

A proposal that patches one observed instance while its general question stays
open is not ready. Every proposal passes design review before reaching the
owner.

- **Never design in a chat reply.** When the owner objects to a design, explain
  what the objection reveals, then return only with a reviewed design—or park
  the question. Designs drafted in a chat reply optimize for the last objection
  rather than the whole problem.
- **Never patch gaps one by one as they arrive.** Put all open findings side by
  side before judging any single one. Before editing shared rules or
  instructions, read the whole target file to check whether an existing
  contradiction is the real cause.
- **Go to the cause:** trace findings to where execution first diverges, name
  what they share in one sentence, find the smallest fix at that source and
  what it lets you delete, and verify against real cases.
- **Model each concept in general:** shape core concepts by what they are
  across the domains and tools the system must serve, not by the first case on
  record. A clean general model lets planned work fit without rework and often
  *removes* code. Nothing in shared code is tuned to one case alone.
- **Design from existing decisions:** find, read in full, and quote every
  earlier decision touching the concepts involved; never design from memory.
- **Design human-facing output outside-in:** start from the decisions the
  reader needs to make, read real outputs as a user would, and let metrics
  follow how things actually fail.
- **Separate concept generality from input-guard scope:** `AGENTS.md` states
  the project's operating assumptions (trust boundary). Scope guards, custom
  error messages, and test inputs to cases produced inside the real workflow
  under those assumptions. A rare real case only needs to fail loudly. Outside
  the declared assumptions, do not add speculative guards until a real run hits
  the case. Operating assumptions narrow *guards*, never how general a central
  concept is.
- **Never claim how the system behaves without running it:** read full source
  (not summaries), verify figures before citing them as reasons, and reopen an
  approval immediately if a premise turns out false.

## Patterns to watch for

Check both your own work and every reviewer finding for:
- **Over-engineering / feature for a case:** symptom patches, extra options, or
  one-off flags where an existing general concept covers the case.
- **Imagined inputs:** guards or findings about inputs no step of the real
  workflow produces. Evidence means tracing the real producer (an existing
  input, record, caller, or observed run); merely constructing the input in a
  probe proves how code reacts, not that the case occurs. Drop unsubstantiated
  hypotheticals with a written reason so the owner never has to ask whether a
  case can happen.
- **Defensive scaffolding and silent gap-filling:** guards, defaults, or
  fallbacks for states no producer creates (`core.md` Rules 4 and 6); quietly
  guessing instead of reading, probing, or asking.
- **Carrying old code or parallel copies:** keeping legacy paths in internal or
  research code without a cited live contract (`packs/general.md` G15), or
  leaving old files beside replacements instead of replacing in place.
- **Hard-coded vs. prematurely exposed policy:** express a design choice
  between reasonable behaviors as one named policy with a default beside what
  it governs; expose it as a user setting only when a real case requires it.
- **Line count as sole yardstick:** judge parts first by whether they are
  correct, principled, earned, and simple; unexplained growth is a finding, but
  fewer lines alone do not prove correctness.
- **Unlabeled hypotheticals:** always label invented examples as hypothetical.

**When a product ships instructions or skills read by AI models** (also see
`packs/general.md` G22):
- Treat any edit that adds, removes, or reorders what a model does as a
  behavioral change, reviewed like code.
- Never patch a system gap by telling the model to ask the user for something
  the system already holds.
- Rely on observable behavior rather than coupling to one coding agent's
  internal files.
- Prove changed skills with a fresh model in an isolated workspace outside the
  repo using a realistic request that does not name the tested feature,
  inspecting both the command log and anything attempted beyond granted
  permissions.

## Implementer craft and local checks

Before code review, the implementer completes six steps for every written or
changed function:
1. **Read its neighbors first** and match the idioms of already-clean modules.
2. **Write the function trace:** one-sentence job, each value traced from
   producer to use, and each check traced to the real producer of its case.
3. **Subtract while writing:** every guard, field, branch, or test case must
   name its real case and why existing code does not cover it; list omitted
   unearned parts in the report under *what was not built and why*.
4. **Run repository checks/lint** on changed files.
5. **Fix by module, sweep by form:** touching a module means walking all of it;
   sweep every instance of a finding's pattern across the slice (instances in
   other modules go to the deferred backlog). A fix for a finding is new code:
   re-walk the whole function it lands in.
6. **Treat moves, renames, and behavior changes as new code:** check names
   against new neighbors and sweep every reference and prose statement across
   code, docs, tools, and tests.

**Local repository checks (lint/static tools):** add an automated check only
for a recurring mechanical pattern verified against real code with low noise.
Checks that need exemption lists belong with human/agent review. Never add
suppression comments or bend clean code to satisfy a local check—fix or remove
the check instead. Every local check states in its header what it checks and
how to run it.

## Verification

Follow `core.md` Rules 1 and 2, with these process specifics:
- Write expectations from the concept (with tolerances) before writing code;
  never adjust expectations to fit output.
- Verify derived facts across boundaries against every producer and every
  consumer so components are tested where they meet.
- Never freeze unverified old output as a golden test in place of checking the
  specification; old outputs carry stale bugs forward. (When preserving
  verified behavior or matching an explicit reference baseline *is* the
  specification—such as refactoring or positive controls—state that explicitly
  and verify the reference itself.)
- Check determinism by comparing two runs of the new code, and prove every new
  check fails on input that breaks it.
- **Scope verification to what the change can reach:** state which outputs a
  change can affect, then run only what tests them (lint or a single run for
  docs/comments/tools; fast automated tests everywhere shared code reaches;
  expensive model/paid/manual runs only where behavior changed; post-review
  fixes re-run only affected checks). An unreachable branch is a candidate for
  deletion, not a reason to fabricate a test case.

## Reviewing

All three reviewer roles in `roles/` share these rules; each role file adds
only its own questions.

- **Scope:** slice review reads every function of every touched file *plus*
  every reader/caller of what changed (code, docs, configs), because wrong
  owners and duplicated facts hide at boundaries. At milestone close, this
  widened pass is the structural check. Whole-codebase review runs when the
  owner asks, or at a milestone close once cumulative changed files since the
  last full review cover most of the codebase (record the last full-review
  commit in the design; split the review by area in parallel). Every review is
  exhaustive within its scope—file by file, function by function, never
  sampled.
- **Models by need:** use the strongest available model for design and code
  reviews. For whole-codebase reviews, run two independent reviewer sets on two
  different strong models, merge their findings, and track what each model
  caught uniquely (drop a second set if it stops adding real value). Name the
  current models in `AGENTS.md`.
- **Independence:** read code directly; never read another reviewer's report or
  the implementer's build report before forming findings. Learn what changed
  from the list of touched files and decisions rather than git diffs or another
  tree. Work read-only, running probes only where the request permits and
  within project safety rules.
- **Blind reconstruction (for major scope or design decisions):** before
  reading a proposed diff or plan, independently derive the required
  obligations, causal path, realistic underbuild, and realistic overbuild from
  the raw request and pre-change code (`core.md` Rule 3).
- **Questions every review asks:**
  1. What did the owner ask in their own words, and is this the smallest thing
     that meets it? (Scope creep ranks first.)
  2. Is each concept modeled in general across the domains/tools it must serve,
     or narrowed to today's first case? (A narrowed concept is structural,
     ranked first, with its general model and complexity comparison.)
  3. Is each cross-concept fact computed once where its input is read, with
     everything else consuming it there?
  4. Is any legacy mechanism carried over without a stated need?
  5. Does anything rely on an unchecked assumption that should have been
     verified or asked?
  6. Do separate symptoms share one upstream root cause?
  7. Is each choice between reasonable behaviors a named policy with a default
     beside what it governs?
  8. Is any declared property left unverified?
  9. Where did you, reading as a newcomer, pause to decode a value, guard,
     comment, vague name, or dense docstring? (A pause in correct code is a
     line-level reading snag; a name that says something false is a defect.)
- **Subtract as well as add:** reviews drift toward accretion unless they also
  hunt removals. Every review lists *what to remove* (unneeded parts,
  duplicates, guards for producer-impossible inputs). Any finding proposing an
  addition must name its real case and why existing code does not cover it;
  otherwise list it under *not raised*. Removing a reader must list every field
  or text left stranded unused. Fewer, larger findings that delete beat many
  that add.
- **Pitfalls to avoid:** no unsubstantiated edge-case findings (require
  real-workflow producer evidence); judge guards against `AGENTS.md`'s
  operating assumptions (recommend deleting out-of-scope guards); recommend the
  plainest fix a newcomer can follow; never over-engineer.
- **Reporting:** list every finding without an artificial length cap (apply any
  length limit only to the summary). State kind (`structural`, `defect`, or
  `line-level`), `file:line`, concrete failure, and simplest fix. Probes test
  one doubt on minimal input without repeating build verification. State
  plainly what was not checked.

## What reaches the owner

- **Before work:** the milestone's one-page design (with any one-way-door
  decision records). **After work:** the closing summary—what changed and was
  verified, structural check outcome, and every decision the orchestrator made
  on its own with its reason. Include that autonomous-decisions list in every
  owner update.
- **Three tests before asking the owner a question:**
  1. *It will really happen:* a real step in the workflow produces it (with
     concrete evidence, never a synthetic probe).
  2. *It changes what gets built.*
  3. *Only the owner can settle it:* it cannot be resolved from the design,
     code, or a probe.
  Decide anything that fails these tests in the simplest way and list it under
  autonomous decisions.
- **Respect stated requirements:** build for what the owner already decided;
  never turn a settled requirement back into options even when it is hard (say
  what is guaranteed vs. measured, then measure). Search the owner's recorded
  words before asking. Probe every proposed option against real cases first.
- **Confirm scope:** before widening an approval or objection, confirm what it
  covers; when ambiguous, offer two concrete readings. A clarifying answer is
  not an approval; record a decision only when the owner states it. Every
  recommended next step names the result it changes.
- **Plain language for a newcomer:** short sentences, one idea each, no
  unexplained internal IDs or slice numbers. Show before, after, an example,
  and why for every decision. Chat replies stay concise: what is done, what is
  next, and what needs the owner.
- **Standing status summary:** keep one local, untracked status summary
  (Markdown, terminal view, or local HTML—whatever format `AGENTS.md` sets)
  updated at every step so open questions never live only in chat. Link
  separate design/closing summaries only after design review completes, and
  have a fresh reader with no context check every owner-facing summary for
  clarity before sharing it.
- **Commits and stale outputs:** offer a commit only at milestone close, with a
  brief newcomer-readable message stating what changed and why (no internal
  step/decision numbers or local file paths). Warn the owner before a change
  invalidates outputs they generated.

## Owner's words, records, and keeping the process small

- **Preserve attribution:** quote the owner's exact words with dates in the
  design and briefs beside each rule or need they establish. Keep process files
  free of quotes and store rule provenance in the rule-source log; read the
  original quote before narrowing or dropping a rule, and log new rules in the
  same step. Never present reviewer, tool, or simulated text as the owner's.
- **Single source of work state:** write findings down immediately (deferred
  backlog, brief, or decision record). The state of work lives only in the
  project's records (design milestone list + deferred backlog, summarized in
  the status summary)—never only in chat or tool-private memory. Start every
  session by reading `AGENTS.md` and current records; end by leaving them
  current. Put general lessons in this guidelines repo and project-specific
  lessons in `AGENTS.md`.
- **Keep the process small:** when a failure or owner catch happens, sharpen
  the rule or reviewer question that missed it—never bolt on an incident rule.
  Keep shared instructions generic (principles and generic examples, never
  project-specific file internals).

## Standing safety rules

- Never read secret files (such as `.env`) into agent context; list variable
  names only and let the program load values itself.
- Delete only files you created yourself, by exact path—never with wildcards or
  shell variables. Prefer creating a fresh scratch folder over clearing an old
  one.
- Use the coding agent's file tools for reading and editing. Run one clear,
  readable command at a time (put multi-step logic in a small readable script),
  and never chain a delete or move with other work. Give every subagent the
  same rules.
- Never stage, commit, or push without the owner's explicit direction.
