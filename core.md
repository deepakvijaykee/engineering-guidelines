# Engineering core

These rules apply to all code in a repository that uses this file. They are
short on purpose: a rule you cannot hold in your head gets performed instead of
followed. Domain packs (`packs/`) and the project's own authority documents add
detail; when they conflict with this file on engineering practice, this file
wins (the project's authority documents own domain meaning), and any conflict
should be reported.

## Why these rules exist

Codebases rarely break all at once; they decay through locally reasonable
changes that each pass review—guards added instead of tracing producers,
symptom patches stacked on broken ownership, tests that stay green while real
behavior drifts, and defects closed as "acceptable." Better wording alone fails
once nobody holds a model of the whole. These rules therefore rely on
structure: fix the target outside the code, require evidence that can fail,
never certify your own load-bearing work, keep only constructs that earn their
place, and review the whole system rather than just the diff.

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
   code, a test, or an artifact never admits it: a script, job, or pipeline
   records its observations (diagnostics, metrics, failures), and a separate
   step or the consuming code decides acceptance from them. Creation,
   serialization, finite values, a green author-written test, or a success
   label accept nothing. Before building on a load-bearing change (public
   interfaces, schemas, persistence, concurrency, security, agent boundaries,
   simulation cores, training loops, or multi-module slices), have someone who
   did not write it review that exact version (a fresh subagent or fresh
   session works); small, local, easily reversible edits need a clear oracle, a
   real run, and a deletion pass unless the repository requires review on every
   change. For major scope or design decisions, have the reviewer first
   reconstruct the requirement from the raw request without seeing your plan or
   code.

4. **Trace before you guard.** Follow a value from its producer to its consumer:
   in project code, then in the installed source of dependencies, then by a
   probe, then by asking. Every check needs a real reason—an owner's
   requirement or an observed producer behavior—stated in review notes (and as
   a standalone invariant comment in code only when the check is non-obvious,
   never citing volatile line numbers). "I wasn't sure" is the reason to trace,
   not a reason to guard.

5. **One owner per fact.** Each mutable fact has one writer, one mutation path,
   and one place it is published. Each default, formula, schema, and decision is
   defined once; everything else links or derives. Model each concept once in
   general domain terms (never the first concrete adapter's), redesigning
   cleanly when a new requirement arrives rather than bolting on special cases.
   Consumers do not keep shadow copies or reach into another object's private
   state.

6. **Absence is not a mode.** An optional value belongs where a domain concept
   or external caller genuinely permits absence (such as an optional public
   parameter or a nullable domain attribute) and a named consumer acts on it—
   never as an internal stand-in for incomplete initialization or an unchosen
   mode. Construct objects complete. Resolve run modes once, at the earliest
   boundary, into a typed plan that downstream code reads. A disabled feature
   is absent from the code path, not a `None`, `False`, or placeholder threaded
   through it.

7. **Build the smallest complete slice, then try to delete it.** Remove dead
   weight and obsolete paths first, then build on the simpler base. The unit of
   progress is one working path from a real caller to an observable result,
   never a file, layer, or internally coherent intermediate. Once the evidence
   passes, try removing or inlining each new construct while holding that
   evidence fixed; keep only what evidence, clean ownership boundaries, or
   single-pass human readability need. Nothing is built for a future caller: no
   flags, registries, compatibility branches, or placeholder state until a
   current caller needs them.

8. **Review the whole, not the diff.** Per-change review is blind to
   accumulation. At integration points (a subsystem first runs, before it
   grows, before any release or research claim), reconstruct the whole active
   path in one pass: who owns each fact, which clock or lifecycle counter
   governs each transition, where each value is admitted. Anything that cannot
   be explained is the finding. In every review, list what to remove alongside
   what to fix. Track the structural trend (using the project's linters and
   typecheckers and auditing net internal defensive guard, optional, and branch
   additions across diffs): a change that only adds defensive guards,
   optionals, or branches should be visible, and "we are below the old density"
   is not a defense. If the trend rises between integration points, return to
   reviewing each coherent change before building on it.

9. **Close findings by repair, not by label.** A structural or defect finding
   closes only when it is repaired, or removed by an upstream change that
   eliminates its cause. "Acceptable", "by design", and "low priority" close
   nothing; skipping needs a traced producer-to-consumer path showing
   unreachability, and deferring needs the user's agreement and a named later
   change. Separate structural flaws (wrong owner, duplicated truth—redesign
   rather than patch), behavioral defects (fix at the cause), and minor
   readability polish (do not spin extra review rounds over wording or style
   alone).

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
this from scratch and had to maintain it with a team for years: correct, safe,
direct, flat and readable in execution order, easy to delete, few moving parts,
names that say what each value is. Prefer deleting over adding, boring over
clever, and the standard library or native declarations over custom machinery.
The rules above protect that; they do not replace judgment.

Fluent code generation fails in two directions. Watch for both:

- **Too much:** options, flags, and configuration nobody asked for; pass-through
  wrappers, managers, and in-process base classes with one implementation;
  compatibility shims; `try`/`except`, `None` checks, and fallbacks for cases no
  producer creates; comments that narrate the next line; tests that restate the
  implementation; a special case that makes one failing test pass; extras beyond
  the request; a fix plus a redundant wrapper or parallel path; tuning past an
  already-correct answer.
- **Too little:** refusing to validate genuinely external input; ignoring a
  failure mode that has actually been observed; copying a shared concept instead
  of extracting it once a real second caller exists; a minimal patch where a
  small restructure within the change's scope would remove the problem;
  asking permission for decisions that are yours to make.

## Latitude

Within the task's scope, the design is yours: choose the representation,
restructure code your change touches when that gives the simpler form, delete
what your change made redundant, and add an in-process abstraction when a real
second use exists (or a narrow port at an external boundary). Handle real failure modes where they enter the system, and loudly. Ask
only when a load-bearing fact cannot be found in the code, the installed
dependencies, the authority documents, or a quick probe, and the answer
genuinely changes what gets built. Push back candidly when requested scope or a
proposed approach does not earn its place: "no" with a clear reason is a valid
engineering answer. These rules constrain what gets built and how it is shown
to work; they are not a request for permission at each step.

## Proportion and honesty

Depth follows risk. A pure local utility needs a clear oracle, a real run, and
a deletion pass; a concurrency, distributed, persistence, security,
public-interface, agent-boundary, simulation-core, training-loop, or
research-result change needs the full loop including non-author review. The
principles do not change with size; the ceremony does. Do not create checklists,
inventories, validators, or process files in the repository just to show a rule
was followed.

At handoff, report what changed, the commands run and their actual results,
failures and `NOT RUN` paths, what was relied on from external code, deliberate
deferrals, and the limits of the claim. Say `COMPLETE` only for scope whose real
path works end to end.

## Where detail lives

- The project's authority documents own domain meaning (science, product
  requirements, data definitions). These guidelines never do; the project's
  instructions file (`AGENTS.md`, or a tool-specific file pointing to it) names
  those documents.
- `packs/general.md`: architecture and coding craft across software systems
  (domain modeling, deep modules, boundaries, errors, security, types, state,
  scale, lifecycles, concurrency, determinism, tests, readability).
- `packs/llm-training.md`: frameworks, distributed, checkpoints, numerics,
  data, metrics, evaluation.
- `packs/rl-training.md`: policy-gradient and reinforcement learning with
  verifiable rewards (RLVR) specifics.
- `packs/research-evidence.md`: experiments, controls, preregistration, claims.
- Workflows and reviewers: `procedures/` (opt-in task skills for design,
  closed-loop work, debugging, verification, review, benchmarking, and
  repository hardening, plus the portable independent reviewer) and `process/`
  (optional owner-led multi-role workflow and specialized design, code, and
  codebase reviewers).
- `ledger/lessons.md` records the failure behind each rule; read it before
  removing or weakening one.
