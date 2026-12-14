---
name: diagnose-bug
description: Disciplined six-phase diagnosis loop for hard bugs, flaky failures, and performance regressions—build a tight red-capable repro loop first, minimize, form ranked falsifiable hypotheses, probe one variable at a time, fix with a regression test at the right seam, and clean up. Use when debugging an elusive, recurring, or flaky bug.
---

# Diagnose Bug

Inspired by ideas in `mattpocock/skills` (MIT).

A gated debugging loop for hard bugs. Skip phases only when explicitly justified. Redact every secret (`<REDACTED>`) in commands, outputs, and captured artifacts, and keep credentials in environment variables rather than inline strings.

## Phase 1: Build a tight, red-capable feedback loop

For an elusive or flaky bug, do not speculate from reading code alone until you have one runnable command that reproduces the user's exact symptom. Spend disproportionate effort here. Try, roughly in order:

1. Failing unit, integration, or end-to-end test at a seam that reaches the bug
2. HTTP/RPC request script against a running local instance
3. CLI invocation on a fixture input diffed against known-good output
4. Headless browser or UI script asserting on DOM, console, or network
5. Replay of a captured request, payload, or event trace in isolation
6. Minimal throwaway harness calling the failing path directly
7. Property or fuzz loop over randomized inputs (for intermittent wrong outputs)
8. Automated `git bisect run` harness (for regressions between known states)
9. Differential script comparing old vs. new version or two configs
10. Scripted human-in-the-loop prompt (last resort when manual UI interaction is unavoidable)

Tighten the loop until it is **fast** (seconds, not minutes), **sharp** (asserts the exact reported symptom, not "didn't crash"), and **deterministic** (pin seeds, clock, filesystem). For flaky or nondeterministic bugs, raise the reproduction rate first (loop 100x, parallelize, add load, narrow timing windows).

If you cannot build a red-capable loop, stop, report what you tried, and ask for environment access, a redacted trace/log, or permission to add temporary instrumentation. Never jump to Phase 3 without a red-capable command.

## Phase 2: Reproduce and minimize

First confirm the failing target is actually running your current build or checkout—not a stale server left on the port or an older installed package. Run the loop and confirm it produces the exact symptom reported, not a nearby failure. Then shrink inputs, config, callers, and steps one cut at a time, re-running after each cut, until every remaining element is load-bearing (removing any one makes the loop pass).

## Phase 3: Form ranked falsifiable hypotheses

Generate 3–5 ranked hypotheses before testing any of them so you do not anchor on the first guess. State each as a falsifiable prediction:

> "If X is the cause, then changing Y will eliminate the failure (or changing Z will make it worse)."

Drop any hypothesis without a concrete prediction. When the user is present, share the ranked list before probing—domain knowledge often re-ranks or rules items out immediately.

## Phase 4: Probe one variable at a time

Map every probe to a Phase 3 prediction and change one variable at a time:

- Prefer a non-interactive inspection script, targeted probe, or debugger over scattershot logging.
- When adding temporary logs, place them only at boundaries that separate hypotheses, and prefix every debug line with a unique tag (for example `[DEBUG-a4f2]`) so cleanup is one search.
- For performance regressions, profile and bisect rather than logging (pair with `benchmark-check`).

## Phase 5: Fix and lock down at the right seam

Write a failing regression test from the minimized repro at a seam that exercises the real failure chain before applying the fix. Watch it fail, apply the root-cause fix, watch it pass, then re-run the original un-minimized Phase 1 loop.

If no clean seam exists to test the real failure chain, report that architectural gap explicitly rather than hiding it behind brittle mocks.

## Phase 6: Clean up and record

Before declaring done, verify:

- The original un-minimized Phase 1 repro passes.
- The regression test and the repository's full verification suite (lint, typecheck, tests) pass fresh after the final edit.
- Every `[DEBUG-...]` line, throwaway harness, and unneeded guard or wrapper added during debugging is removed (post-green deletion and branch check).
- If the fix touches load-bearing surfaces (public interfaces, schemas, persistence, concurrency, security, agent boundaries, simulation cores, training loops, research results, or multi-module slices), run a fresh read-only non-author review on the exact version before handoff.
- The proven root cause is stated concisely in the handoff, commit, or PR summary.
- If the root cause belongs to a recurring mistake class, pair with `harden-repo` to prevent the class structurally.
