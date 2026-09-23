# Engineering core

These rules apply to all code in a repository that imports this file. They are
short on purpose: a rule you cannot hold in your head gets performed instead of
followed. Domain packs (`packs/`) and the project's own authority documents add
detail; when they conflict with this file, this file wins and the conflict
should be reported.

## Why these rules exist

A predecessor research codebase grew to about 30,000 lines while its agent had
good guidance: a CLAUDE.md, a staged coding protocol, independent design and
code review, and an antipattern list. It still became code its own author could
not read. Every change was locally reasonable and passed review; the damage was
the accumulation. `None`-checks and `Optional` parameters reached roughly one
per 25 lines, concentrated in the largest files, and the density was set in the
first weeks. A framework silently undid the project's core mechanism for eight
weeks while every test stayed green. The issue log closed with "no actionable
items remain", having relabelled real defects as acceptable.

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
   that stays green under the wrong implementation proves nothing. Setup
   errors, skips, missing hardware, and unexecuted paths are `NOT RUN`, never
   passes. Report commands and literal results.

3. **Nothing certifies itself.** The author of code, a test, or an artifact
   never admits it. Creation, serialization, finite values, a green
   author-written test, or a success label accept nothing. Before building on an
   executable change, have someone who did not write it review it (a fresh
   subagent works). For load-bearing work, review each file version before the
   next change, and for scope or design decisions have the reviewer first
   reconstruct the requirement from the raw request, without seeing your plan
   or code.

4. **Trace before you guard.** Follow a value from its producer to its consumer:
   in project code, then in the installed source of dependencies, then by a
   probe, then by asking. Every check records its reason: an owner's
   requirement (cite it) or an observed producer behavior (cite `path:line` or
   output). "I wasn't sure" is the reason to trace, not a reason to guard.

5. **One owner per fact.** Each mutable fact has one writer, one mutation path,
   and one place it is published. Each default, formula, schema, and decision is
   defined once; everything else links or derives. Consumers do not keep shadow
   copies or reach into another object's private state.

6. **Absence is not a mode.** An optional value is allowed only where a real
   producer emits absence and a named consumer must act differently. Construct
   objects complete. Resolve run modes once, at the earliest boundary, into a
   typed plan that downstream code reads. A disabled feature is absent from the
   code path, not a `None`, `False`, or placeholder threaded through it.

7. **Build the smallest complete slice, then try to delete it.** The unit of
   progress is one working path from a real caller to an observable result,
   never a file, layer, or internally coherent intermediate. Once the evidence
   passes, try removing or inlining each new construct while holding that
   evidence fixed; keep only what the evidence needs. Nothing is built for a
   future caller: no flags, registries, compatibility branches, or placeholder
   state until a current caller needs them.

8. **Review the whole, not the diff.** Per-change review is blind to
   accumulation. At integration points (a subsystem first runs, before it
   grows, before any research claim), reconstruct the whole active path in one
   pass: who owns each fact, which clock governs each transition, where each
   value is admitted. Anything that cannot be explained is the finding. Track
   the structural trend (`tools/structure_metrics.py`): a change that only
   adds guards, optionals, or branches should be visible, and "we are below the
   old density" is not a defense.

9. **Close findings by repair, not by label.** A finding closes only when it is
   repaired, or repaired by another change that removes its cause. "Acceptable",
   "by design", and "low priority" close nothing. Skipping needs a traced
   producer-to-consumer path showing the case is unreachable; deferring needs
   the user's agreement and a named later change. Diagnose root causes before
   sweeping symptoms, or the symptoms regrow.

10. **Stop at collisions.** When requirements conflict, a required property
    cannot be observed, or installed behavior contradicts what the design
    assumes, stop the affected path and resolve it at its owner. Do not pick the
    convenient interpretation, and do not add a fallback that hides the
    contradiction. Unrelated work can continue.

## Proportion and honesty

Depth follows risk. A pure local utility needs a clear oracle, a quick review,
and a deletion pass; a training-loop, distributed, persistence, or
research-result change needs the full loop. The principles do not change with
size; the ceremony does. Do not create checklists, inventories, validators, or
process files in the repository just to show a rule was followed.

At handoff, report what changed, the commands run and their actual results,
failures and `NOT RUN` paths, what was relied on from external code, deliberate
deferrals, and the limits of the claim. Say `COMPLETE` only for scope whose real
path works end to end.

## Where detail lives

- The project's authority documents own domain meaning (science, product
  requirements, data definitions). These guidelines never do; the project's
  CLAUDE.md or AGENTS.md names those documents.
- `packs/general.md`: coding craft (guards, state, types, tests, comments).
- `packs/llm-training.md`: frameworks, distributed, checkpoints, numerics,
  data, metrics, evaluation.
- `packs/rl-training.md`: policy-gradient and RLVR specifics.
- `packs/research-evidence.md`: experiments, controls, preregistration, claims.
- Procedures: the `engineer-closed-loop-changes` and
  `orchestrate-closed-loop-work` skills, and the `independent-reviewer`
  subagent.
- `ledger/lessons.md` records the failure behind each rule; read it before
  removing or weakening one.
