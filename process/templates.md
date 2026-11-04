# Shapes for the records this process uses

Short shapes, not forms to fill for their own sake: leave out what a record does not need.

## A decision record

Used for a one-way door: a change that is hard to reverse, or that others depend on (a file format, a command's inputs
or outputs, the instructions an agent works from, a core concept).

```markdown
# NNN: <title>
Status: proposed | accepted | withdrawn | superseded by NNN
## Context        — the owner's words (quoted, dated), the problem, the evidence
## Options        — each one, with what it gives and what it costs
## Decision       — the choice, and why it is better on principle than the others
## Scope and assumptions — what it covers now; each assumption, why it holds, and what would relax it
## Consequences   — every effect, the bad ones too; what it closes, opens and defers
## Holistic check — serves the goal? general? named policies and extension points? the simplest version? one cause, fixed at the source?
## Pre-mortem     — "two months later this failed — why?", and what prevents each
## Impact map     — everything that reads what it changes
## Review         — the design reviewer's findings, and what was done with each
```

## A brief

```markdown
# Brief: <piece>
Job — one sentence.
Needs — each the owner's words (quoted, dated), a request on file, or a defect on record.
Deletes — item by item.
Builds — each part with the need it serves.
Must use — what already exists.
Must not touch — files, formats, owner decisions (never "an output to keep as it was").
Target — core 1's oracle, the wrong implementation the proof must reject, an underbuild and an overbuild.
Proof — expectations written first, and the cases they run on.
Report — the walk of each changed function (its job, each value from where it is made to each use, each check to what
produces its case), the lint, each proof against its expectation, what was decided alone,
what was not built and why.
```

## An owner page

1. **Background:** the few terms a newcomer needs, each in plain words.
2. **Each point, whole in one place:** today, what goes wrong (with a real example), the change, why, and the caveats.
3. **Options:** each with its implications, and a recommendation with its reason.
4. **What I decided on my own,** and why.
5. **What changes for you.**
6. **What waits on you:** the decision, or the commit with its message as plain text.

A diagram where it helps. Pages stay private to the owner.
