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
   label accept nothing. Before building on a load-bearing change—public
   interfaces, schemas, persistence, concurrency, security, agent boundaries,
   simulation cores, training loops, research results, or multi-module slices—
   have someone who did not write it review that exact version (a fresh subagent
   or fresh session works). Small, local, easily reversible edits follow the
   lighter bar under *Proportion and honesty* unless the repository requires
   review on every change. For major scope or design decisions, have the
   reviewer first reconstruct the requirement from the raw request without
   seeing your plan or code.

4. **Trace before you guard.** Enforce a hard shell at external and untrusted
   boundaries—validate and parse inputs once into valid domain types, enforce
   security and integrity checks proactively in code, and fail loudly on real
   runtime or I/O errors—then trust your own types and callers inside. Follow
   each value or resource across its full life (who creates it, what states it
   can actually be in at each line, and who ends it), checking project code,
   installed dependency source, a probe, then asking. Every internal branch,
   optional default, and error handler needs a real caller, producer, or
   failure mode—never guesswork or cleanup for a state earlier code already
   ruled out. State that basis in review notes, and add a standalone invariant
   comment in code only when non-obvious. "I wasn't sure" is the reason to
   trace, not a reason to guard.

5. **One owner per fact or resource.** Each mutable fact has one writer, one
   mutation path, and one place it is published; each resource (process, file,
   lock, connection) is created, tracked, and cleaned up by one owner. Each
   default, formula, schema, and decision is defined once; everything else links
   or derives. Model each concept once in general domain terms (never the first
   concrete adapter's), redesigning cleanly when a new requirement arrives
   rather than bolting on special cases or split lifecycles. Consumers do not
   keep shadow copies or reach into another object's private state.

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
   passes, walk what you wrote and try deleting or simplifying every new helper,
   branch, optional default, and error handler while holding that evidence
   fixed; keep only what real boundaries, clean ownership, or single-pass human
   readability need. Resolve unrealistic or out-of-envelope scenarios by stating
   an acceptable operating assumption (adding one loud fail-fast boundary check
   only if crossing it would fail silently or breach trust), never by writing
   speculative handling code. Skip backward compatibility unless explicitly
   requested or declared in project contracts, and build nothing beyond what
   was agreed—no speculative flags, registries, shims, or unrequested extras
   (note useful extra ideas at handoff instead of slipping them into the diff).

8. **Review the whole, not the diff.** Per-change review is blind to
   accumulation. At integration points (a subsystem first runs, before it
   grows, before any release or research claim), reconstruct the whole active
   path in one pass: who owns each fact, which clock or lifecycle counter
   governs each transition, where each value is validated. Anything that cannot
   be explained is the finding. In every review, list what to remove alongside
   what to fix. Run the project's linters and typecheckers and check each diff
   for net additions of internal defensive guards, optionals, or branches ("we
   are below the old density" is not a defense); if they keep rising between
   integration points, tighten review to every coherent change before building
   on it.

9. **Close findings by repair, not by label.** Structural or defect findings
   introduced or worsened by the change close only by repair or upstream removal
   of their cause; log pre-existing out-of-scope structural debt visibly for a
   separate change rather than ignoring or folding it in. "Acceptable", "by
   design", and "low priority" close nothing: skipping needs a traced
   unreachability path, and deferring needs the owner's agreement and a named
   later change. Redesign structural flaws rather than patching them, fix
   behavioral defects (including misleading names) at their cause, and do not
   spin extra review rounds over readability polish alone. Across repair rounds,
   hold agreed requirements, prior constraints, working substance, and rejected
   approaches intact—never silently drop working parts or over-correct 180° to
   appease the latest critique. Prefer simplifying over adding new checks or
   machinery, and escalate scope or product decisions to the owner.

   Fix root causes before symptoms, preventing recurring mistakes at the highest
   level that works: architecture → types → linter or CI naming the replacement
   → behavior test → docs or agent rules last (deleting prose the check
   replaces). Stop patching when iteration stops converging: support code grows
   while the target stays `NOT RUN`, two consecutive fixes under one premise
   fail the same check, or repeated review rounds keep surfacing structural or
   behavioral defects. Record the failed premise or verified facts, probe any
   open premise, and rethink the design from the root. During active diagnosis,
   keep the failing state intact (no automatic revert, reinstall, or restart)
   until the cause is captured—or during an active user-facing outage, capture
   minimal forensic state (logs, metrics, version) first and then contain
   impact.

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
When choosing between designs within scope, do not trade away simplicity,
robustness, or long-term maintainability just to save upfront editing effort.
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
second use exists (or a narrow port at an external boundary). Handle real
failure modes where they enter the system, and loudly. Ask when a genuine gap
or load-bearing fact cannot be found in the code, the installed dependencies,
the authority documents, or a quick probe, and the answer materially changes
what gets built—discuss and resolve it rather than filling the gap with
imagined complexity or speculative branches. Push back candidly when requested
scope or a proposed approach does not earn its place: "no" with a clear reason
is a valid engineering answer.
These rules constrain what gets built and how it is shown to work; they are not
a request for permission at each step.

## Proportion and honesty

Depth follows risk. A pure local utility needs a clear oracle, a real run, and
a deletion pass; load-bearing changes (Rule 3) need the full loop including
non-author review. The principles do not change with size; the ceremony does.
Do not create checklists, inventories, validators, or process files in the
repository just to show a rule was followed.

At handoff, report what changed, the commands run and their actual results,
failures and `NOT RUN` paths, what was relied on from external code, deliberate
deferrals, and the limits of the claim. Say `COMPLETE` only for scope whose real
path works end to end.

## Project authority and loaded packs

The project's `AGENTS.md` names the authority documents that own domain meaning
(science, product requirements, data definitions) and lists the active packs
and workflows loaded for the repository. These guidelines never own domain
meaning.
