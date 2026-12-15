---
name: swengstack
description: Use when starting non-trivial engineering work (features, bug fixes, refactors, or multi-step changes) - classifies the task by risk, routes to the right workflow skill, and enforces core engineering gates on code changes (fit and shape before code, post-green deletion and branch audit, fresh verification evidence, and independent review with rigorous feedback reception).
---

# Swengstack

Single entry point for disciplined engineering work. It works as a three-layer stack:

1. **Static checks (repository-owned):** linters, typecheckers, tests, and CI hold every mechanical rule regardless of who ran the agent or which skill fired.
2. **Standing invariants (`AGENTS.md` and loaded rules):** always-on engineering and domain rules apply to every edit and every subagent.
3. **Active workflow (`swengstack` → focused skills):** routes each task by risk and enforces four gates on code changes so fluent drafting does not skip them.

Repository instructions (`AGENTS.md`, tool-specific instructions, authority docs) and explicit user directions always take precedence. If the repository declares a structured multi-role workflow (separate orchestrator, implementer, and reviewer roles), yield routing, edits, refactors, and review to that workflow and invoke only the specialized design, debugging, verification, impact/adversarial, performance, and hardening skills as needed. Skip a workflow step only when the user explicitly asks to.

## 1. Route the task

Match the request to the smallest route that fits its risk—never apply heavy ceremony to a trivial edit, and never skip core gates on load-bearing work:

| Request | Route |
|---|---|
| **Small, obvious, local, reversible edit** (clear target; no interface, schema, ownership, concurrency, or security change) | Direct path: trace the path, edit, run the repository's verification command, do a quick deletion/branch check, and report literal output. |
| **Bounded non-load-bearing feature or straightforward deterministic bug** (clear traceback or isolated scope; no interface, schema, ownership, concurrency, or security change) | Standard path: run Gate 1 (fit, assumptions, consumer outcome, shape, failing check), implement cleanly, then run Gates 2 and 3. |
| **Load-bearing feature, multi-module slice, or recurring pipeline failure** (public interfaces, schemas, persistence, concurrency, security, agent boundaries, simulation cores, training loops, or research results) | Run `engineer-closed-loop-changes`. |
| **Elusive, recurring, or flaky bug / regression** | Run `diagnose-bug`, finishing with Gates 2–4 (Gate 4 when load-bearing). |
| **Ambiguous scope, architecture, or new subsystem design** | Run `grill-design` to resolve open decisions before coding. For a greenfield system or major new subsystem, draft a 1-page architectural spine (core domain primitives and invariants, pure-core vs. outer-I/O boundaries, composition root, storage/concurrency/trust boundaries) plus one rejected competing design—and get blind independent review—before the first slice writes code. Pair with `deepen-architecture` for messy existing boundaries and `show-me` when a visual clarifies structure. |
| **Behavior-preserving refactor** | Follow the 6-step Refactor loop below (pair with `deepen-architecture` first if interfaces are unclear). |
| **Verification, risk, performance, continuity, consolidation, or hardening** | Script real end-to-end proof → `verify-app`. Downstream impact proof → `blast-radius`. Adversarial falsification → `interrogate`. Speedup/regression claim → `benchmark-check`. Multi-session or multi-subagent work → `orchestrate-closed-loop-work`. Whole-area consolidation (at integration milestones, before expanding a high-churn subsystem, or when structural debt accumulates) → run a whole-area independent review paired with `deepen-architecture` and `harden-repo`. Recurring mistakes, escaped defects, or bloated docs → `harden-repo`. |

## 2. Behavior-preserving refactor loop

Use when changing structure without changing behavior (if you uncover a bug or missing feature, split it out and land the structural change first against a pinned contract):

1. **Pin outer behavior first.** Establish a passing behavior test or equivalence check at the outer interface before moving structure. Typechecks and lints are not a behavior pin.
2. **Name the missing structure.** State what domain structure removes branches or invalid states (state machine, typed record, single owner). Keep boring local code as-is when a reshape would only add indirection.
3. **Subtract before adding.** Delete dead code, single-caller pass-throughs, and redundant checks first so you build on the simpler base.
4. **Move in small green steps.** Keep the pin passing after each step. Migrate all internal callers and delete old internal paths in the same wave (use expand–contract only for live external or rolling-deploy contracts).
5. **Prove equivalence and lower reader load.** Verify behavior on real inputs/outputs, and confirm the diff actually reduces reader load (revert speculative reshapes that do not).
6. **Run Gates 2–4 below** before handing off (Gate 4 when load-bearing).

## 3. Four non-negotiable gates

Code-changing routes apply the gates named in their route above (the refactor loop replaces Gate 1 with its outer-behavior pin; Gate 4 applies to load-bearing changes; read-only routes follow their own skill's evidence bar):

### Gate 1 — Fit, shape, and failing evidence before code
Before editing production code, verify and state:
1. **Fit and reuse:** check the ownership map, existing helpers, and recent `git log` churn on touched files. Reuse sound patterns without copying legacy rot; if fitting the change forces mode flags, special cases, or repeated fixes on an outgrown seam, land a pinned preparatory reshape first rather than bolting on.
2. **Target, assumptions, and scope:** state the observable outcome at the real consumer, the prior behavior that must stay intact, and the operating assumptions and out-of-scope boundaries. Resolve unrealistic cases with stated assumptions instead of speculative handling code (adding one loud fail-fast boundary check only if crossing them would fail silently or breach trust), skip backward compatibility unless explicitly requested or declared, and ask on genuine requirement gaps rather than inventing complexity.
3. **Shape and ownership:** state the core data/state shape and the single owner that creates, tracks, and cleans up each resource (including failure and termination paths).
4. **Failing evidence:** identify and run the failing check or red reproduction that proves the gap (when fixing bugs or adding behavior).

### Gate 2 — Post-green deletion and branch audit
Once checks pass, walk every touched function top to bottom before review:
1. challenge every new helper, wrapper, branch, edge-case handler, optional default, error handler, and cleanup block against actual callers, agreed scope, and stated operating assumptions. Keep hard external and security boundary checks; delete speculative internal guards, unrequested additions, or unrequested compatibility shims; unify split lifecycles under native scoped cleanup;
2. inspect any constraint comment (`"do not remove"`, `"must run after X"`) and encode it as a type, lint, or test where cheap, then delete the comment;
3. confirm no dead code, debug logs, or unrequested knobs remain (note useful extra ideas at handoff instead of slipping them into the diff), and update the repository's architecture or ownership map when owners or boundaries changed.

### Gate 3 — Fresh verification before any completion claim
Before stating that work passes, is fixed, or is complete:
1. identify the full check command that proves the claim (the repository's lint, typecheck, and test suite—not just one edited test file);
2. run it fresh after the final edit (never weakening or deleting assertions to turn checks green);
3. read the full output, exit code, and warning count;
4. report exact commands and literal results, naming any failures, skips, or `NOT RUN` paths.

### Gate 4 — Independent review and rigorous review reception
- **Dispatching review:** for load-bearing changes, dispatch a fresh read-only non-author reviewer (in a fresh subagent or fresh session) on the exact code (commit SHA when committed, or the reviewed diff/files; any later edit invalidates admission)—using the repository's `independent-reviewer` brief if present, and otherwise checking target fidelity, symmetrical overbuild and operating-assumption discipline, failing evidence, ownership, and whole-system fit for an explicit `ADMIT` or `HOLD` verdict. Hand it the raw request and later corrections, governing authority docs, real entry point and consumer, exact diff and changed files, and literal verification output—never pre-judge findings (*"do not flag X"*). For major scope or design decisions, run the blind stage before sharing your plan, code, or tests.
- **Receiving feedback:** read every finding before acting, verify each claim against actual code and callers (checking whether a suggested addition is even used), and push back with technical evidence when a suggestion is wrong or out of scope. Fix verified root causes one at a time with fresh verification while holding agreed requirements, working substance, and rejected approaches intact (no 180° over-corrections). If structural or behavioral defects still appear after 2–3 rounds, stop patching locally and rethink the design.

## Red flags — stop and correct

| Thought | Action |
|---|---|
| "This is quick, skip checking the repo's full check command" | Run the real check command; small edits break contracts too. |
| "Tests passed before my last tweak / should pass now" | Re-run fresh after the final edit and read literal output. |
| "A subagent reported success" | Inspect the diff and command output directly before claiming done. |
| "This guard / optional default / try-except is harmless defensive code" | Trace actual callers and resource lifecycles; delete or unify ownership. |
| "I'll just bolt a flag or branch onto this function to avoid reshaping" | Stop compounding complexity on an outgrown model; run a pinned preparatory reshape first. |
| "Let me also handle this unlikely edge case / keep a compatibility alias / add a helpful extra" | Resolve out-of-envelope cases with a stated assumption, skip unrequested backward compatibility, and ask about genuine gaps instead of coding unrequested complexity. |
| "Reviewer suggested adding X, I'll add it right away" | Check actual usage and codebase reality first; verify before implementing. |
| "I'll tell the reviewer not to flag Y to save a round" | Never pre-judge findings; let the reviewer judge on merits. |
