# Engineering core

These rules apply to all code in a repository using this file. They are short
on purpose: rules you cannot keep in your head get recited instead of followed.
Domain packs (`packs/`) and project specs add detail. On engineering practice,
this file wins (project specs own product and scientific meaning); report any
conflict.

## Why these rules exist

Codebases decay through locally reasonable changes: defensive checks instead of
tracing callers, patches on unclear ownership, green tests hiding drift, and
bugs closed as "acceptable." Better wording fails once nobody understands the
whole system. Structure prevents this: define the target first, require checks
that can fail, never approve your own high-risk work, delete unearned code, and
review the whole area.

## The rules

1. **Define the target before writing code.** State what the real caller should
   see, an independent check of the right answer, one realistic broken
   implementation that check must catch, and existing behavior that must stay
   intact. For scope or design choices, name both a too-small option that stops
   short and an overbuilt option with unneeded machinery. Plans, tests, and
   code never redefine the goal—send requirement conflicts to whoever owns
   them.

2. **Checks must be able to fail.** Run the failing case before fixing it. A
   test that passes under broken code proves nothing. Verify at the real entry
   point and check the final output or saved record, not only a helper. Setup
   errors, skips, missing hardware, and unrun paths are `NOT RUN`, never
   passes. Report exact commands and literal output.

3. **Nothing approves itself.** Code never signs off on its own output: a
   script or pipeline records what happened (metrics, diagnostics, failures),
   and a separate check or caller decides whether it passed. Writing a file,
   serializing cleanly, getting finite numbers, passing your own tests, or
   printing `"ok"` proves nothing. Before building on a high-risk change—public
   interfaces, schemas, storage, concurrency, security, agent boundaries,
   simulation cores, training loops, research results, or multi-module
   work—have a fresh non-author review it. For major scope or design choices,
   have them read the request and existing code before seeing your plan or diff.

4. **Trace before adding guards.** Validate strictly at external and untrusted
   boundaries—parse inputs once into valid domain types, enforce security and
   integrity checks in code, and fail loudly on real runtime or I/O errors—then
   trust your own types and callers inside. Trace each value and resource end
   to end (creator, reachable states, cleanup owner) by reading code, installed
   library source, running a quick probe, then asking. Every internal branch,
   default, and error handler needs a real caller, producer, or failure
   mode—never guesswork or checks for states earlier code ruled out. "I wasn't
   sure" is a reason to trace, not guard.

5. **One owner per fact or resource.** Each shared or mutable value has one
   writer, one update path, and one place that publishes or saves it. Each
   resource (process, file, lock, connection) is created, tracked, and cleaned
   up by one owner. Define each default, formula, schema, and concept once in
   general terms—never shaped around the first library or backend you
   integrate. Everything else links or derives. Redesign cleanly for new needs
   instead of bolting on special cases or split cleanup, and avoid shadow
   copies or reaching into private internals.

6. **Absence is not a mode.** Use an optional value only where the domain or
   external caller genuinely allows it to be missing and a named consumer
   handles it—never for half-built objects or an unchosen mode. Build objects
   complete. Resolve run modes once at the boundary into a typed plan. A
   disabled feature should be absent from the code path, not a `None`, `False`,
   or placeholder passed through it.

7. **Build the smallest complete slice, then try to delete it.** Remove dead
   code first. Progress is one working path from a real caller to an observable
   result, never an uncalled helper or half-built layer. Once checks pass, try
   deleting or simplifying every new helper, branch, optional default, and
   error handler without breaking them; keep only what real boundaries, clear
   ownership, or readability need. Handle unrealistic edge cases with explicit
   operating assumptions—adding a loud boundary check only if crossing it fails
   silently or weakens security—never speculative code. Skip backward
   compatibility unless requested or declared in project contracts, and build
   nothing outside agreed scope (note extra ideas at handoff).

8. **Review the whole, not just the diff.** Per-change review misses gradual
   rot. At milestones (first run, before scaling up, before a release or
   research claim), read the whole active path in one pass: state owners,
   clocks or counters, and validation boundaries. Anything you cannot explain
   is a problem to investigate. List removals alongside fixes. Run linters and
   typecheckers and watch diffs for net increases in internal guards,
   optionals, or branches (fewer guards than messy older code is no excuse); if
   they keep rising between milestones, review every change individually.

9. **Fix real problems; do not close them with a label.** Bugs or structural
   flaws introduced or worsened by your change close only by fixing or removing
   their cause. If you spot an unrelated pre-existing bug or legacy debt while
   working, mention it briefly at handoff (or in the issue tracker) and keep
   moving—do not stop your current task to fix it, and never create local
   backlog files in the repo. "Acceptable," "by design," and "low priority"
   close nothing: skip an issue only by proving the bad path cannot run, and
   defer only with owner agreement. Redesign structural flaws instead of
   patching, fix bugs (including misleading names) at their cause, and do not
   spin extra rounds over minor polish. Across repair rounds, keep agreed
   requirements, working behavior, and rejected options intact—never swing
   180°.

   Prevent recurring mistakes at the highest effective level: architecture →
   types → linter or CI check → behavior test → docs last (deleting replaced
   prose). Stop patching when fixes stall (helper code grows while the target
   stays `NOT RUN`, two fixes on one assumption fail the same check, or
   structural flaws recur): record verified facts, test assumptions, and
   rethink. Keep failing state intact while debugging (no automatic revert,
   reinstall, or restart); during a live outage, capture key logs first, then
   contain impact.

10. **Stop when requirements or facts conflict.** When requirements contradict
    each other, a required behavior cannot be verified, or installed library
    behavior disagrees with your design, stop that path and resolve it with the
    owner. Never pick a convenient guess or add a hiding fallback. Unrelated
    work can continue.

## What good code looks like

Write code a strong principal engineer would build from scratch to maintain:
correct, safe, direct, flat and easy to read in execution order, easy to
delete, few moving parts, and clear names. Prefer deleting over adding, boring
over clever, and standard libraries over custom code. Never trade simplicity,
robustness, or maintainability to save upfront edits. These rules protect
judgment; they do not replace it.

Watch for failure in both directions:

- **Too much:** unrequested flags or config; pass-through wrappers, managers,
  or abstract base classes with one local implementation; unrequested
  compatibility shims; `try`/`except`, `None` checks, or fallbacks for states
  no producer creates; comments narrating the next line; tests echoing code;
  special cases for one failing test; redundant parallel paths; over-optimizing
  working code for unmeasured gains, hypothetical scale, or marginal polish.
- **Too little:** skipping validation on external input; ignoring failures in
  code you are changing; duplicating a shared concept once a second caller
  exists; minimal patches where a small in-scope restructure removes the cause;
  asking permission for decisions that are yours.

## Latitude

Within agreed scope, the design is yours: choose the representation,
restructure touched code when simpler, and delete what became redundant. Stop
to ask the user only when three things hold: the case really happens (or
crosses an untrusted boundary), the answer changes what gets built, and it
cannot be settled from code, installed dependencies, project specs, or a quick
probe. Never reopen a requirement the user already settled. Push back candidly
when proposed scope or an approach does not earn its place: "no" with a clear
reason is a valid engineering answer.

## Proportion and honesty

Depth follows risk; principles stay constant while ceremony scales. Small,
local edits need a clear check, a real run, and a deletion pass; high-risk
changes (Rule 3) need the full loop with independent review. Stop once the
result is correct, simple, and verified: never over-optimize past a clean
answer or re-run full reviews over small, tested follow-up fixes (only risky or
structural edits need a full re-review). Never create checklists, validators,
or process files just to prove a rule was followed.

At handoff, report what changed, exact commands and literal output, failures or
`NOT RUN` paths, external assumptions relied on, deliberate deferrals, any
unrelated pre-existing bugs spotted, and what checks do not prove. Say
`COMPLETE` only when the real path works end to end.

## Project specs and loaded packs

`AGENTS.md` names the source-of-truth specs (product requirements, science,
data definitions) and lists active packs. These guidelines cover engineering
practice; they never own domain meaning.
