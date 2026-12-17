---
name: swengstack
description: Entry workflow for non-trivial engineering work (features, bug fixes, refactors, or multi-step changes). Scales depth by risk, routes to focused specialist skills, and enforces four plain-English checks (goal and design before coding, trimming unneeded code after tests pass, fresh full verification, and independent review on high-risk work).
---

# Swengstack

Start here for non-trivial engineering work. Repository instructions (`AGENTS.md`, project specs) and explicit user directions always take precedence; skip a step only when the user asks you to.

## 1. Pick the right path by risk

Match depth to risk—never add ceremony to a tiny edit, never skip checks on high-risk work, and stop once the solution is correct, simple, and verified (do not over-optimize):

| Task | Path |
|---|---|
| **Small local fix** (no interface, schema, ownership, concurrency, or security change) | Trace callers, edit, trim unneeded code, run the full check command fresh, and report exact output. |
| **Feature, bug fix, or high-risk / multi-module change** (public interfaces, schemas, storage, concurrency, security, agent boundaries, simulation cores, training loops, or research results) | Run the **End-to-end build loop** below (add Check 4 review for high-risk or multi-module work). |
| **Behavior-preserving refactor** | Run the **Refactor loop** below (start with `deepen-architecture` if boundaries are messy). |
| **Unclear scope, greenfield system, or hard-to-reverse design** | Run `grill-design` to settle open decisions and draft a 1-page design outline before coding. |
| **Elusive, recurring, or flaky bug** | Run `diagnose-bug`. |
| **Visual explanation of code or a proposed change** | Run `show-me`. |
| **Missing automated end-to-end check** | Run `verify-app`. |
| **Performance or speedup claim** | Run `benchmark-check`. |
| **Check what else a risky diff could break** | Run `blast-radius` (downstream impact) or `interrogate` (isolated adversarial breaking). |
| **Long multi-session or multi-agent work** | Run `orchestrate-work`. |
| **Recurring mistakes, escaped bugs, or bloated docs** | Run `harden-repo` (pair with a whole-area review and `deepen-architecture` at major milestones). |

## 2. End-to-end build loop

Before choosing types or helpers, trace the real path in plain words from caller to final output:

```text
caller → accepted inputs → transformations → candidate state → check → save/commit → output consumer sees
```

Climb complexity only under real pressure:
`local variable → pure function → immutable record → stateful object → separate file → narrow external wrapper`

Build one vertical slice from caller to observable output instead of uncalled layers, running Checks 1–4 (Check 4 when high-risk or multi-module). Keep pure logic separate from outer I/O. Mention unrelated pre-existing bugs briefly at handoff—never stop to fix them.

## 3. Behavior-preserving refactor loop

1. **Lock in outer behavior first** with a passing behavior test at the public interface (lints and typechecks alone are not enough).
2. **Name the cleaner structure** that removes branches or invalid states (keep boring local code as-is if reshaping only adds indirection).
3. **Delete dead weight first** (unused paths, single-caller wrappers, redundant checks) before reshaping.
4. **Move in small green steps**, migrating all internal callers and deleting old paths in the same wave.
5. **Confirm lower reader load**, reverting any reshape that made code harder to follow, then run Checks 2–4 below (Check 4 when high-risk).

## 4. Four core checks (applied by risk)

1. **Goal, shape, and failing check before coding:** check the ownership map, existing helpers, and recent `git log` churn on touched files. Reuse sound existing patterns; if adding the change forces mode flags or patches onto a messy boundary, clean up that boundary first behind a behavior test. State the real consumer outcome, behavior to keep, assumptions for unsupported edge cases (no unrequested backward compatibility), single owners for state and cleanup, and run a failing check first for bugs or new behavior.
2. **Trim after tests pass:** walk every touched function top to bottom. Keep strict external and security boundary checks; delete speculative internal guards, unrequested options or shims, dead code, and split cleanup. Turn comment-only rules (`"must run after X"`) into types, lints, or tests where cheap, and update the ownership map if boundaries change.
3. **Fresh full verification:** run the repo's full checks *after* the final edit (never weakening assertions), reporting exact commands, literal results, and `NOT RUN` paths.
4. **Independent review (high-risk or multi-module changes):** dispatch a fresh read-only reviewer (using the repo's review brief if present, or checking request fit, overbuild, real checks, ownership, and whole-file health for `APPROVE` or `HOLD`) with the original request, corrections, specs, real entry point and consumer, exact diff/files, and literal check output—never telling it what to ignore. For major design or scope choices, let it read the request and existing code before seeing your plan or diff. Read all findings together, verify each against real code, and push back with evidence when a suggestion is wrong, unused, or out of scope; fix root causes without dropping agreed behavior, and rethink if structural bugs recur after 2–3 rounds. Small, local, tested follow-up fixes need only a targeted check; risky or structural edits after `APPROVE` need a fresh review.
