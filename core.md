# Engineering core

These rules apply to all code in a repository that uses this file. They are
short on purpose: a rule you cannot hold in your head gets performed instead of
followed. Domain packs (`packs/`) and the project's own authority documents add
detail; when they conflict with this file, this file wins and the conflict
should be reported.

## Why these rules exist

A predecessor research codebase grew to about 30,000 lines while its agent had
good guidance: project instructions, a staged coding protocol, independent
design and code review, and an antipattern list. It still became code its own
author could not read. Every change was locally reasonable and passed review;
the damage was the accumulation. `None`-checks and `Optional` parameters reached
roughly one per 25 lines, concentrated in the largest files; the density built
up over the first three months and then stayed flat, so a control has to act in
the first weeks. A framework silently undid the project's core mechanism for
eight weeks while every test stayed green. The issue log closed with "no
actionable items remain", having relabeled real defects as acceptable.

These were one failure: nobody held a model of the whole, so each decision was
made against a fragment. Without knowing what a producer emits, a guard is the
rational move; without seeing why something broke, a patch at the symptom is the
only move. Each addition made the next decision more local. Better wording did
not fix this, since the predecessor's own rules already said most of the below.
The rules therefore rely on structure: the target is fixed outside the
implementation, evidence must be able to fail, nobody admits their own work,
additions must survive deletion, and review covers the total, not the diff.

## The rules

1. **Fix the target before the code.** Before implementing a change, write down
   the result its real consumer should see, an oracle derived independently of
   the implementation, one realistic wrong implementation the evidence must
   reject, and the prior behavior that must keep working. For scope or design
   decisions, name both an underbuild (stops short of the consumer) and an
   overbuild (reaches it through unneeded machinery). Plans, tests, fixtures,
   and candidate code cannot redefine the target; a conflict goes back to
   whoever owns the requirement.

2. **Evidence must be able to fail.** Run the failing path before a fix. A check
   that stays green under the wrong implementation proves nothing. Take the
   final evidence where the result is consumed (the entry point and the output
   or record that uses it), not only at the changed function. Setup
   errors, skips, missing hardware, and unexecuted paths are `NOT RUN`, never
   passes. Report commands and literal results.

3. **Nothing certifies itself.** Whoever or whatever produced a piece of
   code, a test, or an artifact never admits it: a fitting script or training
   job records its observations (convergence, diagnostics, failures), and a
   separate step or the consuming code decides acceptance from them. Creation,
   serialization, finite values, a green author-written test, or a success
   label accept nothing. Before building on an executable change, have someone
   who did not write it review it (a fresh subagent or fresh session works). For
   load-bearing work, review each coherent change (or file version) before
   building on it, and for scope or design decisions have the reviewer first
   reconstruct the requirement from the raw request, without seeing your plan or
   code.

4. **Trace before you guard.** Follow a value from its producer to its consumer:
   in project code, then in the installed source of dependencies, then by a
   probe, then by asking. Every check records its reason: an owner's
   requirement (cite it) or an observed producer behavior (cite `path:line` or
   output). "I wasn't sure" is the reason to trace, not a reason to guard.

5. **One owner per fact.** Each mutable fact has one writer, one mutation path,
   and one place it is published. Each default, formula, schema, and decision is
   defined once; everything else links or derives. Model each concept once in
   general domain terms (never the first concrete adapter's), redesigning
   cleanly when a new requirement arrives rather than bolting on special cases.
   Consumers do not keep shadow copies or reach into another object's private
   state.

6. **Absence is not a mode.** An optional value is allowed only where a real
   producer emits absence and a named consumer must act differently. Construct
   objects complete. Resolve run modes once, at the earliest boundary, into a
   typed plan that downstream code reads. A disabled feature is absent from the
   code path, not a `None`, `False`, or placeholder threaded through it.

7. **Build the smallest complete slice, then try to delete it.** Remove dead
   weight and obsolete paths first, then build on the simpler base. The unit of
   progress is one working path from a real caller to an observable result,
   never a file, layer, or internally coherent intermediate. Once the evidence
   passes, try removing or inlining each new construct while holding that
   evidence fixed; keep only what the evidence needs. Nothing is built for a
   future caller: no flags, registries, compatibility branches, or placeholder
   state until a current caller needs them.

8. **Review the whole, not the diff.** Per-change review is blind to
   accumulation. At integration points (a subsystem first runs, before it
   grows, before any release or research claim), reconstruct the whole active
   path in one pass: who owns each fact, which clock governs each transition,
   where each value is admitted. Anything that cannot be explained is the
   finding. In every review, list what to remove alongside what to fix. Track
   the structural trend (using the project's linters/typecheckers and auditing
   net guard, optional, and branch additions across diffs): a change that only
   adds guards, optionals, or branches should be visible, and "we are below the
   old density" is not a defense. If the trend rises between integration
   points, return to reviewing each coherent change before building on it.

9. **Close findings by repair, not by label.** A finding closes only when it is
   repaired, or removed by an upstream change that eliminates its cause.
   "Acceptable", "by design", and "low priority" close nothing; skipping needs a
   traced producer-to-consumer path showing unreachability, and deferring needs
   the user's agreement and a named later change. Separate structural flaws
   (wrong owner, duplicated truth — redesign rather than patch), behavioral
   defects (fix at the cause), and minor readability polish (do not spin extra
   review rounds over wording or style alone).

   Diagnose root causes before sweeping symptoms, and prevent recurring mistakes
   at the highest level that works: architecture, then types, then a linter or
   CI check whose error names the replacement, then a behavior test, and docs or
   agent rules last (deleting any prose the check replaces). Stop and return to
   the trace whenever support code keeps growing while the target path stays
   `NOT RUN` or stuck on the same failure, or when two fixes in a row sharing
   one assumption fail the same check—state the shared premise in one sentence
   and test it directly with a probe before trying another fix. Keep the current
   state (no automatic revert, reinstall, or restart) so the failure stays
   visible.

10. **Stop at collisions.** When requirements conflict, a required property
    cannot be observed, or installed behavior contradicts what the design
    assumes, stop the affected path and resolve it at its owner. Do not pick the
    convenient interpretation, and do not add a fallback that hides the
    contradiction. Unrelated work can continue.

## What good code looks like

Write the code a strong principal engineer would write if they were building
this from scratch and had to maintain it for years: correct, safe, direct,
readable in execution order, easy to delete, few moving parts, names that say
what each value is. Prefer deleting over adding, boring over clever, and the
standard library or native declarations over custom machinery. The rules above
protect that; they do not replace judgment.

Fluent code generation fails in two directions. Watch for both:

- **Too much:** options, flags, and configuration nobody asked for; wrappers,
  managers, and base classes with one implementation; compatibility shims;
  `try`/`except`, `None` checks, and fallbacks for cases no producer creates;
  comments that narrate the next line; tests that restate the implementation;
  a special case that makes one failing test pass; extras beyond the request;
  a fix plus a redundant wrapper or parallel path; tuning past an
  already-correct answer.
- **Too little:** refusing to validate genuinely external input; ignoring a
  failure mode that has actually been observed; copying a block instead of
  extracting it once a real second caller exists; a minimal patch where a
  small restructure within the change's scope would remove the problem;
  asking permission for decisions that are yours to make.

## Latitude

Within the task's scope, the design is yours: choose the representation,
restructure code your change touches when that gives the simpler form, delete
what your change made redundant, and add an abstraction when a real second use
exists. Handle real failure modes where they enter the system, and loudly. Ask
only when a load-bearing fact cannot be found in the code, the installed
dependencies, the authority documents, or a quick probe, and the answer
genuinely changes what gets built. Push back candidly when requested scope or a
proposed approach does not earn its place: "no" with a clear reason is a valid
engineering answer. These rules constrain what gets built and how it is shown
to work; they are not a request for permission at each step.

## Proportion and honesty

Depth follows risk. A pure local utility needs a clear oracle, a quick review,
and a deletion pass; a concurrency, distributed, persistence, public-interface,
agent-boundary, simulation-core, training-loop, or research-result change needs
the full loop. The principles do not change with size; the ceremony does. Do
not create checklists, inventories, validators, or process files in the
repository just to show a rule was followed.

At handoff, report what changed, the commands run and their actual results,
failures and `NOT RUN` paths, what was relied on from external code, deliberate
deferrals, and the limits of the claim. Say `COMPLETE` only for scope whose real
path works end to end.

## Where detail lives

- The project's authority documents own domain meaning (science, product
  requirements, data definitions). These guidelines never do; the project's
  instructions file (`AGENTS.md`, or a tool-specific file pointing to it) names
  those documents.
- `packs/general.md`: coding craft across software systems (guards, boundaries,
  types, state, lifecycles, concurrency, determinism, tests, readability).
- `packs/llm-training.md`: frameworks, distributed, checkpoints, numerics,
  data, metrics, evaluation.
- `packs/rl-training.md`: policy-gradient and reinforcement learning with
  verifiable rewards (RLVR) specifics.
- `packs/research-evidence.md`: experiments, controls, preregistration, claims.
- Workflows and reviewers: `procedures/` (opt-in task skills for design,
  closed-loop work, debugging, verification, review, benchmarking, and repo
  hardening, plus the portable independent reviewer) and `process/` (optional
  strict owner-led multi-role workflow and specialized design, code, and
  codebase reviewers).
- `ledger/lessons.md` records the failure behind each rule; read it before
  removing or weakening one.
