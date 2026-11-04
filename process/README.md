# Process: owner-led work with an orchestrator, implementers and reviewers

This folder describes a way of working for a person who owns a codebase and directs AI agents on it: who decides what,
how work is shaped, how it is proved, and what reaches the owner. It is about principles. It names no project, no file
and no command, because those change as code evolves, and a process that names them goes stale and then teaches the
wrong thing.

| File | What it is |
|---|---|
| `principles.md` | The principles, each with what to do and why |
| `templates.md` | Short shapes for a decision record, a brief and a page written for the owner |

## Where it comes from, and how it is used

It is a generalised version of a process worked out on a real project with its owner. That project keeps its own
complete instructions, and its instructions are the source of truth for it. Nothing here is imported back into it, and
this folder is not kept in step with it automatically. Another project may adapt these principles into its own
instructions, adding only what is specific to it. Nothing in this repository installs this folder.

## How it sits beside `core.md`

`core.md` holds the engineering rules every change follows. These principles say how the work is divided and led, and
point at core rules by number rather than restating them. Where they depart from the core, they say so plainly:

- **Closing small points** (core 9: a finding closes only by repair; "acceptable" closes nothing; deferring needs the
  user's agreement). Structural findings and defects close only by repair, as core 9 says. For line-level points (a
  name, dense but true prose, a tidy-up) this process departs from core 9. They may be closed with a reason, or deferred
  with a trigger. The owner gives that agreement, once, by adopting this process. The reason is that review rounds over such points cost more than
  they returned and did not converge.
- **Prior behaviour** (core 1). What must keep working is restated as an expectation from its concept, never captured
  from an earlier output.
- **Proportion** (core: the ceremony changes with size). Here the roles stay split at every size. That is an opt-in
  trade-off: it costs coordination on small work, in exchange for protection against decay across many locally
  reasonable changes. It has a known risk: the workflow can become the product (see `ledger/lessons.md`). The
  principles guard against that by measuring every step by the result it changes.
- **Review cadence** (core 3, core 8). Here one exhaustive review covers a whole piece, widened to every reader of what
  it changed. The whole codebase is read on request, or when change since the last full read adds up to most of it.
  This is lighter than reviewing each file version.
- **Blind reconstruction** (core 3). Here the design reviewer reads the brief, and asks first whether each decision was
  thought through from the goal or merely relayed.
- **A general model against nothing for a future caller** (core 7). A concept is modelled as it is in general, because
  its true shape often removes code. No seam is added for an implementation that does not exist.
- **Process files** (core: no checklists or status files in the repository just to show a rule was followed). The
  records this process keeps (briefs, decisions, an inventory, pages for the owner) live in local, untracked folders.
  They exist for the owner to read and decide from.

## Changing it

This folder sits outside the repository's evals: no scenario in `evals/` tests it yet. A principle here changes only from
an observed failure on a real project. Sharpen the principle that should have caught it, rather than adding one for the
incident.
