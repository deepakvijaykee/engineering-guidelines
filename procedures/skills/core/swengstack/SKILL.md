---
name: swengstack
description: "Entry workflow for non-trivial engineering work (features, bug fixes, refactors, or multi-step changes). Scales depth by risk, routes to installed specialist skills, and enforces four plain-English checks (goal and design before coding, trimming unneeded code after tests pass, fresh full verification, and independent review on high-risk work). Skip for trivial single-file edits."
---

# Swengstack

Start here for non-trivial engineering work. This is the single end-to-end operating loop for designing software systems and writing code at the standard of a strong principal engineer—correct, simple, scalable, human-maintainable, and verified at the real consumer. Repository instructions (`AGENTS.md`, project specs) and user directions always win; skip a step only when asked.

## 1. Pick the right path by risk

Match depth to risk: skip heavy ceremony on tiny edits, never skip checks on high-risk work, and stop once the change is correct, simple, and verified rather than endlessly polishing. The tables below only route: whenever a matching skill is installed, read and follow it rather than improvising from its one-line summary; if an auxiliary specialist is not installed (such as a core-only setup), apply the underlying engineering check directly instead of skipping verification.

### Core spine (everyday engineering loop)

| Task | Path |
|---|---|
| **Small local fix** (no interface, schema, ownership, concurrency, or security change) | Check callers, the ownership map, `docs/design.md`, and any covering folder-local invariant notes (if present), make the edit cleanly, trim unneeded code, run checks fresh, and report exact output. |
| **Feature, bug fix, or high-risk / multi-module change** (public interfaces, schemas, storage, concurrency, security, agent boundaries, simulation cores, training loops, or research results) | Run the **End-to-end build loop** below, adding Check 4 independent review for high-risk or multi-module work. |
| **Behavior-preserving refactor** | Run the **Refactor loop** below (start with `deepen-architecture` if module boundaries are messy). |
| **Unclear scope, greenfield system, or hard-to-reverse design** | Run `grill-design` to settle open decisions and draft a one-page design outline before coding. |
| **Elusive, recurring, or flaky bug** | Run `diagnose-bug`. |
| **Long multi-session or multi-agent work** | Run `orchestrate-work`. |
| **Visual explanation, architecture map, or plain-language briefing** | Run `show-me`. |
| **Whole-repo health check or deciding where to invest effort** | Run a read-only whole-repo audit—using Mode 3 of the repo's review brief if present, or walking user workflows, likely next changes, silent bugs, low-ROI tests, and dev friction to advise what to **change, remove, preserve, or defer** (pairing with `show-me` for dense owner briefings and `research-swarm` for ecosystem options). |

### Auxiliary specialists (pull in only when installed and genuinely warranted)

| Situational need | Specialist |
|---|---|
| **Broad discovery before designing or hard mid-build seam** | Run `research-swarm` (read-only parallel researchers across practice, literature, adjacent fields, or disjoint repo areas, plus isolated prototype bake-offs—never a large write-swarm over coupled code). |
| **Prove a risky diff won't break real behavior** | Run `stress-test` (downstream blast-radius proof ladder and/or fresh adversaries in isolated copies). |
| **Build reusable automated end-to-end verification infrastructure** (when warranted, not during an unrelated bounded fix) | Run `verify-app` to build and prove a project-local `verify-<app>` runner. |
| **Performance or speedup claim** | Run `benchmark-check`. |
| **Recurring mistakes, escaped bugs, or bloated docs** | Run `harden-repo` (pair with a whole-area review and `deepen-architecture` at major milestones). |

## 2. End-to-end build loop

Before choosing types or helpers, trace the real path from caller to output and check how your change interacts with the wider system—upstream inputs, downstream consumers, shared state, and feedback loops—so a local win does not quietly break another stage:

```text
caller → accepted inputs → transformations → candidate state → check → save/commit → output consumer sees
```

Climb complexity only under real pressure:
`local variable → pure function → immutable record → stateful object → separate file → narrow external wrapper`

Build one vertical slice end to end using Checks 1–4 below (include Check 4 when the work is high-risk or spans multiple modules), separating pure logic from outer I/O. Keep a brief running note of material taste or design choices you make that were not specified in the request (along with the main alternatives considered) so you can report them clearly at handoff, and note unrelated pre-existing bugs at handoff instead of silently fixing them inside an unrelated change.

## 3. Behavior-preserving refactor loop

Use this loop when changing structure without changing behavior. If you uncover a bug or missing feature along the way, split it into a separate change and land the structural refactor first against a pinned contract:

1. **Lock in outer behavior first** with a passing behavior test at the public interface (lints and typechecks alone are not enough).
2. **Name the cleaner structure** that removes branches or invalid states (keep boring local code as-is if reshaping only adds indirection).
3. **Delete dead weight first** (unused paths, single-caller wrappers, redundant checks) before reshaping.
4. **Move in small green steps**, migrating all internal callers and deleting old paths in the same wave (for codebase-wide mechanical refactors too large for one wave, temporarily add the new form beside the old, migrate callers in green batches or onto one integration branch, and land the mandatory deletion step as part of the same planned refactor once zero callers remain).
5. **Confirm lower reader load**, reverting any reshape that made code harder to follow, then run Checks 2–4 below (include Check 4 when high-risk).

## 4. Four core checks (applied by risk)

1. **System fit, shape, and failing check before coding:**
   - Read `docs/design.md`, any covering folder-local invariant notes (if present), the ownership map, existing helpers, and recent `git log` churn on touched files. Reuse sound existing patterns; if the change forces flags or patches onto a messy seam, clean up the seam first behind a behavior test.
   - Keep hard-to-reverse seams clean—preserve general core domain concepts and give state and cleanup one clear owner. Start simple on reversible internals under explicit simplifying assumptions that narrow guards, knobs, or extra features (never core domain generality), and record what relaxes them later.
   - Skip unrequested backward compatibility unless changing a declared external contract. State the consumer outcome, kept behavior, and whole-loop interactions, and run a failing check first.
2. **Trim after tests pass:** walk touched functions top to bottom. Keep strict checks at external and security boundaries; cut speculative internal guards, unrequested options or shims, dead code, and split cleanup. Turn comment-only rules (`"must run after X"`) into types, lints, or tests where cheap. Update the ownership map or `docs/design.md` if boundaries or stage interactions changed, and keep covering folder-local invariant notes aligned (updating stated intent only with owner sign-off—never silently weakening a claim or test to make a check pass).
3. **Fresh full verification:** run the repo's full checks *after* the final edit (never weakening assertions), and report exact commands, literal results, and any `NOT RUN` paths.
4. **Independent review (high-risk or multi-module changes):**
   - **Dispatch cleanly:** send a fresh, un-forked read-only reviewer (using the repo's review brief if present, or checking request fit, bidirectional code-versus-intent fit, whole-loop impact, overbuild, real checks, ownership, and whole-file health for `APPROVE` or `HOLD`). Pass verbatim user requests and ordered corrections, specs, real entry point and consumer, exact diff or files **including untracked new files** (since `git diff` alone omits them), and literal check output—never telling the reviewer what to ignore.
   - **Scale staging and diversity to risk:** for major design or scope choices, keep the reviewer blind to your plan or diff until it reads the request and existing code. Prefer a second strong model family when available (recording cross-family vs. same-model), and never silently skip a failed or empty pass. On large high-risk design or code reviews, you may fan out three orthogonal single-lens reviewers (**Architect**, **Skeptic**, **Minimalist**)—giving each full raw inputs and staging—and preserve unresolved high-severity disagreements as **Contested** tensions (never averaging them away; unresolved contested tensions block `APPROVE`).
   - **Verify findings and keep rounds bounded:** read all findings together, verify each against live code, and push back with evidence when a suggestion is wrong, unused, or out of scope. Redesign structural issues at the owner, fix defects at their cause, and fold or drop minor polish without dropping agreed behavior. Re-run a fresh review pass when structural or defect fixes earn it (stopping once approved; rethink the design if structural bugs still recur after two or three rounds). Small, local, tested follow-up fixes need only a targeted check.
