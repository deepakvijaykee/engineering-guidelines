---
name: swengstack
description: Use when starting non-trivial engineering work (features, bug fixes, refactors, or multi-step changes) - classifies the task by risk, routes to the right workflow skill, and enforces core engineering gates on code changes (shape before code, post-green deletion and branch audit, fresh verification evidence, and independent review with rigorous feedback reception).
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
| **Bounded non-load-bearing feature or straightforward deterministic bug** (clear traceback or isolated scope; no interface, schema, ownership, concurrency, or security change) | Standard path: run Gate 1 (consumer outcome, shape, failing check), implement cleanly, then run Gates 2 and 3. |
| **Load-bearing feature, multi-module slice, or recurring pipeline failure** (public interfaces, schemas, persistence, concurrency, security, agent boundaries, simulation cores, training loops, or research results) | Run `engineer-closed-loop-changes`. |
| **Elusive, recurring, or flaky bug / regression** | Run `diagnose-bug`, finishing with Gates 2–4 (Gate 4 when load-bearing). |
| **Ambiguous scope, architecture, or module design** | Run `grill-design` to resolve open decisions before coding. Pair with `deepen-architecture` to simplify messy module boundaries and `show-me` when a visual clarifies structure. |
| **Behavior-preserving refactor** | Follow the 6-step Refactor loop below (pair with `deepen-architecture` first if interfaces are unclear). |
| **Verification, risk, performance, continuity, or hardening** | Script real end-to-end proof → `verify-app`. Downstream impact proof → `blast-radius`. Adversarial falsification → `interrogate`. Speedup/regression claim → `benchmark-check`. Multi-session or multi-subagent work → `orchestrate-closed-loop-work`. Recurring mistakes or bloated docs → `harden-repo`. |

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

### Gate 1 — Shape and failing evidence before code
Before editing production code, state:
1. the observable outcome at the real consumer and the prior behavior or capability that must stay intact;
2. the core data/state shape and the single owner that creates, tracks, and cleans up each resource (including failure and termination paths);
3. the failing check or red reproduction that proves the gap (run it first when fixing bugs or adding behavior).

### Gate 2 — Post-green deletion and branch audit
Once checks pass, walk every touched function top to bottom before review:
1. challenge every new helper, wrapper, branch, optional default, error handler, and cleanup block against actual callers and real boundaries—delete anything unreachable and unify split lifecycles under native scoped cleanup;
2. inspect any constraint comment (`"do not remove"`, `"must run after X"`) and encode it as a type, lint, or test where cheap, then delete the comment;
3. confirm no dead code, debug logs, or unrequested knobs remain.

### Gate 3 — Fresh verification before any completion claim
Before stating that work passes, is fixed, or is complete:
1. identify the full check command that proves the claim (the repository's lint, typecheck, and test suite—not just one edited test file);
2. run it fresh after the final edit (never weakening or deleting assertions to turn checks green);
3. read the full output, exit code, and warning count;
4. report exact commands and literal results, naming any failures, skips, or `NOT RUN` paths.

### Gate 4 — Independent review and rigorous review reception
- **Dispatching review:** for load-bearing changes, dispatch a fresh read-only non-author reviewer (in a fresh subagent or fresh session, using the repository's independent-reviewer brief if present) bound to the exact reviewed version (commit SHA, or file hashes for uncommitted edits). Hand it the raw request and later corrections, governing authority docs, real entry point and consumer, exact diff and changed files, and literal verification output—never pre-judge findings (*"do not flag X"*). For major scope or design decisions, run the blind stage first before sharing your plan, code, or tests.
- **Receiving feedback:** read every finding before acting, verify each claim against actual code and callers (check whether a suggested addition is even used), fix verified root causes one at a time with fresh verification, and push back with technical evidence rather than agreeing blindly when a suggestion is wrong or out of scope. If review still uncovers structural or behavioral defects after 2–3 rounds, stop patching locally and step back to reconsider the design.

## Red flags — stop and correct

| Thought | Action |
|---|---|
| "This is quick, skip checking the repo's full check command" | Run the real check command; small edits break contracts too. |
| "Tests passed before my last tweak / should pass now" | Re-run fresh after the final edit and read literal output. |
| "A subagent reported success" | Inspect the diff and command output directly before claiming done. |
| "This guard / optional default / try-except is harmless defensive code" | Trace actual callers and resource lifecycles; delete or unify ownership. |
| "Reviewer suggested adding X, I'll add it right away" | Check actual usage and codebase reality first; verify before implementing. |
| "I'll tell the reviewer not to flag Y to save a round" | Never pre-judge findings; let the reviewer judge on merits. |
