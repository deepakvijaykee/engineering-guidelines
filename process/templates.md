# Record shapes

Optional record shapes for projects using the owner-led workflow in
`process/principles.md`. Treat these as lightweight guides, not mandatory forms
to pad out: omit any section a record does not need. `AGENTS.md` states where
local working scratch lives.

## Standing design (`docs/design.md`)

Version-controlled one-page architectural spine for the system or a major
subsystem. Keep it brief and update it when module ownership, contracts, or
active milestones change.

```markdown
# <system or subsystem> design

## Goal & non-goals         — what it owns, for whom, and what stays out of scope
## Core primitives & state  — domain records, invariants, state transitions, and source of truth
## Ownership & dependencies — modules/layers, one writer per mutable fact, acyclic import direction
## Boundaries & contracts   — external I/O, storage, schemas, compatibility, and failure modes
## Rejected alternative     — one competing design sketched and why it lost
## Milestones & status      — active milestone, slices, and links to decision records
```

## Decision record (one-way doors)

Used for changes that are hard to reverse or that external callers depend on.
Numbered in sequence, stored in version-controlled project docs (for example
`docs/decisions/`), and approved alongside the milestone design.

```markdown
# NNN: <title>
Status: proposed | accepted | withdrawn | superseded by NNN

## Context               — problem, evidence, owner requirements, related issues
## Options & decision    — options considered, trade-offs, and why the chosen one wins
## Scope & assumptions   — what it covers and which operating assumptions it relies on
## Consequences & impact — trade-offs, what it closes or defers, and affected callers/readers
## Review                — design reviewer findings and how each was resolved
```

## Slice brief

The self-contained task specification for one implementer.

```markdown
# Brief: <slice>
Job            — one sentence.
Needs          — owner requirement, recorded request, or defect this slice serves.
Deletes        — obsolete paths, concepts, or legacy code this slice removes.
Builds         — each part and the real need it serves.
Must use       — existing modules, contracts, or helpers to reuse.
Verification   — pre-written expectations from the concept, the real inputs they run on,
                 and a realistic wrong implementation they must reject.
Must not touch — files, formats, or owner decisions out of scope.
Report         — literal lint/type/verification output, basis for non-obvious guards or
                 lifecycles, and any material autonomous decisions.
```

## Owner update (milestone design or closing summary)

1. **Each point whole, in one place:** current state, what goes wrong (real
   example), proposed or completed change, why, and caveats.
2. **Choices (if any):** options with trade-offs and a clear recommendation.
3. **Material autonomous decisions:** what the orchestrator settled on its own,
   and why.
4. **What changes for you:** user-visible behavior, outputs, or stale artifacts.
5. **Out-of-slice structural debt or defects (if any):** real issues uncovered
   outside the slice, with proposed milestone or deferral for owner approval.
6. **Waiting on you:** the decision needed, or at milestone close, the suggested
   commit message.

Include a small diagram where it clarifies structure and verify all numbers
against source or records.

## Status note (optional local scratch)

If multi-session continuity needs a local scratch summary, keep it compact and
link to `docs/design.md` and `docs/decisions/` rather than duplicating them:
1. **Waiting on you:** open questions or approvals.
2. **Active milestone & next step:** current state and links to latest updates.
3. **Out-of-slice structural debt or defects:** real issues awaiting owner
   direction or assigned to a later milestone.
