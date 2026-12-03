# The shapes of the records

These are the shapes of the records this way of working keeps. They are shapes, not forms to fill for their own sake:
leave out what a record does not need. Where each record is kept is the project file's fact.

## A decision record

For a one-way door: a change that is hard to reverse, or that others depend on. It is numbered in order, and approved
with the milestone design that carries it.

```markdown
# NNN: <title>
Status: proposed | accepted | withdrawn | superseded by NNN
## Context        — the owner's words (quoted, dated), the problem, the evidence, the issues it touches
## Options        — each one, with what it gives and what it costs
## Decision       — the choice, and why it is better on principle than the others
## Scope and assumptions — what it covers now; each assumption, why it holds, and what would relax it
                    (outside the assumptions, an input fails however it fails)
## Consequences   — every effect, the bad ones too; what it closes, opens and defers
## Holistic check — serves the goal? every known issue it touches, solved or reopened? general beyond the
                    first instance? fits what is planned? fits the larger framework and the tools around it?
                    named policies and extension points? the simplest version? one cause, fixed at the source, nothing imagined?
## Pre-mortem     — suppose it failed two months later: the likeliest reasons, and what prevents each
## Impact map     — everything that reads what it changes, and what each must change
## Review         — the design reviewer's findings, and what was done with each
```

## A brief

The written task for one piece. An implementer builds from it alone.

```markdown
# Brief: <piece>
Job            — one sentence.
Needs          — each the owner's words (quoted, dated), a request on record, or a defect on record.
Deletes        — what of the old code it removes, item by item. Nothing is kept because it existed.
Builds         — each part, with the need it serves.
Must use       — what already exists that it must use.
Proof          — the expectations, written first, and the real cases they run on.
Must not touch — files, formats, the owner's decisions. Never an output to keep as it was. Older lint findings
                 in a module a later milestone rewrites are listed, not fixed.
Report         — the walk of each function written or changed, the lint, each proof against its
                 expectation, what it decided on its own, and what it did not build and why.
```

## A page for the owner

1. **Background first:** the few terms a newcomer needs, each in plain words.
2. **Each point whole, in one place:** how it is today, what goes wrong (with a real example), the change, why, its
   decision, and its caveats.
3. **Choices:** each with its implications, and a recommendation with its reason.
4. **What I decided on my own,** and why.
5. **What changes for you.**
6. **What waits on you:** the decision, or the commit with its message as plain text.

A diagram where it helps. A code name only where it is explained. Figures are checked against the source or a record. A
back-link to the status page.

## The status page

One living page, updated at every step, with these sections in this order:
1. **Waiting on you:** every question and approval the owner owes, each linked to its page.
2. **Where we are:** a plain summary of the design's milestone list: what is under way, what is next.
3. **Pages:** every page for the owner, newest first, older ones folded.
4. **What I decided on my own:** each with its reason.
5. **What changes for you:** behaviour the owner will notice.
6. **Your decisions:** each with the owner's words and its date.
7. **The plan:** the milestones, in order, with their state.
