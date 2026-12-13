# Record shapes

Optional record shapes for projects using the owner-led workflow in
`process/principles.md`. Treat these as lightweight guides, not mandatory forms
to pad out: omit any section a record does not need. `AGENTS.md` states where
each local working record lives and what format owner summaries use (Markdown,
plain text, or local HTML).

## Decision record (one-way doors)

Used for changes that are hard to reverse or that external callers depend on.
Numbered in sequence, stored in version-controlled project docs (for example
`docs/decisions/`), and approved alongside the milestone design.

```markdown
# NNN: <title>
Status: proposed | accepted | withdrawn | superseded by NNN

## Context        — owner's words (quoted, dated), problem, evidence, related issues
## Options        — each option, its benefits, and its costs
## Decision       — chosen option and why it wins on principle
## Scope and assumptions — what it covers; each operating assumption, why it holds,
                    and what would relax it (outside these, inputs fail however they fail)
## Consequences   — benefits, trade-offs, what it closes, opens, and defers
## Holistic check — serves the goal? settles or reopens known issues? models the general
                    concept beyond the first instance? fits planned work and external tools?
                    named local defaults beside what they govern? simplest version fixing one root
                    cause without speculative hooks or imagined machinery?
## Pre-mortem     — assume it failed two months later: likeliest causes and preventions
## Impact map     — every reader/caller affected and what each must change
## Review         — design reviewer findings and how each was resolved
```

## Slice brief

The self-contained task specification for one implementer.

```markdown
# Brief: <slice>
Job            — one sentence.
Needs          — owner's words (quoted, dated), recorded request, or recorded defect.
Deletes        — old code removed, item by item (nothing kept because it existed).
Builds         — each part and the real need it serves.
Must use       — existing modules, contracts, or helpers to reuse.
Verification   — pre-written expectations from the concept and the real inputs they run on.
Must not touch — files, formats, or owner decisions out of scope (older lint hits in
                 modules scheduled for a later milestone are listed, not fixed here).
Report         — function traces, linter and typechecker output, verification results against
                 expectations, autonomous decisions, and what was deliberately not built
                 and why.
```

## Owner update (milestone design or closing summary)

1. **Background first:** the few domain terms a newcomer needs, in plain words.
2. **Each point whole, in one place:** current state, what goes wrong (real
   example), proposed or completed change, why, the decision, and caveats.
3. **Choices (if any):** each option with trade-offs and a clear recommendation
   with reasoning.
4. **Autonomous decisions:** what the orchestrator decided on its own, and why.
5. **What changes for you:** user-visible behavior, outputs, or stale artifacts.
6. **Out-of-slice defects or structural debt (if any):** real defects or
   structural issues uncovered outside the slice, with proposed milestone or
   deferral for owner approval.
7. **Waiting on you:** the decision needed, or at milestone close, the suggested
   commit message.

Include a small diagram where it clarifies structure, explain any code name
where it appears, verify all numbers against source or records, and link back
to the status summary when using separate files.

## Status summary

One living local summary, updated at every step:
1. **Waiting on you:** every open question and approval, with links if separate.
2. **Where we are:** plain summary of active and upcoming milestones.
3. **Updates:** links to owner updates, newest first.
4. **Autonomous decisions:** recent decisions made by the orchestrator and why.
5. **What changes for you:** noticeable behavior changes.
6. **Out-of-slice defects or structural debt:** real defects or structural
   issues discovered outside active slices awaiting owner direction or assigned
   to a named milestone.
7. **Your decisions:** recorded owner decisions with exact quotes and dates.
8. **The plan:** milestones in order with current status.
