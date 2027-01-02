---
name: diagnose-bug
description: "Six-step debugging workflow for elusive, recurring, or flaky bugs—build a fast command that reliably reproduces the bug first, minimize it, rank testable hypotheses, probe one variable at a time, fix with a real regression test, and clean up. Skip for obvious single-cause bugs or quick code-reading questions."
---

# Diagnose Bug

Use this step-by-step workflow for hard, flaky, or recurring bugs. Skip a step only with a clear reason. Redact secrets (`<REDACTED>`) in commands, outputs, and logs, and keep credentials in environment variables instead of inline strings.

## Step 1: Build a fast failing reproduction

Do not guess from reading code alone until you have one runnable command that triggers the exact reported bug. Put real effort here and pick the fastest direct check: a failing test at a real entry point, a tiny throwaway script, a CLI or HTTP replay, a replayed captured trace, or a browser check. For intermittent or version-specific failures, use a property or fuzz loop, a differential loop comparing old-versus-new versions or configs, a `git bisect run` script, or a repeated loop. Only when human interaction is genuinely unavoidable, drive it with a small interactive prompt script that keeps sign-in and secrets separate from the observations printed back to the agent.

Make the command **fast** (seconds, not minutes), **exact** (asserts the reported symptom, not just "didn't crash"), and **repeatable** (pin seeds, clock, files). For flaky bugs, raise the failure rate first (loop 100×, add concurrency, tighten timing).

If you cannot reproduce the bug, stop, share what you tried, and ask for environment access, redacted logs, or permission to add temporary logging. Never jump to Step 3 without a failing command.

## Step 2: Capture failing state and minimize

Keep failing state intact while debugging—never automatically restart, reinstall, or revert until you capture the logs, version, and state needed to debug it (during an active user outage, capture key logs first, then contain impact). Confirm the failing target is running your current build rather than a stale server or older package. On restart, resume, or second-run failures—after capturing the failing state—inspect persisted state files, caches, lockfiles, orphaned processes, and config or environment drift before assuming source logic broke.

Run the reproduction and verify it shows the exact symptom. Then shrink inputs, config, callers, and steps one cut at a time until every remaining piece is needed (removing any one makes the failure vanish).

## Step 3: Rank competing hypotheses

List competing explanations before testing any of them so you do not fixate on your first guess. For system-wide symptoms (disk growth, latency, elevated errors), enumerate the whole population neutrally first—ranking changes across all owners or layers before zooming into one suspect—so a biased query does not pre-select confirming evidence. Keep orthogonal layers separate (underlying component or model, runtime environment, and adapter or harness) so an integration bug is not misdiagnosed as a defect in the underlying tool or method. If clearing a persisted state or cache file makes a failure vanish, treat that as evidence of a missing state-validation or crash-reconciliation bug rather than calling the bug fixed. State each hypothesis as a clear, testable prediction:

> "If X is the cause, changing Y will stop the failure (or changing Z will make it worse)."

Drop any guess without a concrete prediction. When working interactively, share the ranked list before probing—user context often rules out half the list right away.

## Step 4: Test one variable at a time

Tie every probe to a Step 3 prediction and change one variable at a time:
- Prefer a short inspection script, targeted check, or debugger over scattershot prints.
- If adding temporary logs, place them only at boundaries that separate hypotheses and tag every line uniquely (like `[DEBUG-a4f2]`) so cleanup is one search.
- For slowdowns, profile and bisect rather than logging (pair with `benchmark-check` if installed).

## Step 5: Fix at the cause and add a regression test

Turn the minimized repro into a failing regression test at a real boundary before editing code. Watch it fail, fix the root cause, watch it pass, then re-run the full original Step 1 reproduction. Once the root cause is proven, sweep the touched area for sibling instances of the same bug pattern (noting out-of-scope siblings at handoff instead of silently widening the diff).

If no clean boundary exists to test the real failure chain, report that gap plainly instead of hiding it behind brittle mocks.

## Step 6: Clean up and report

Before finishing:
- Confirm the original Step 1 repro, the new regression test, and the repo's full check suite pass fresh after the final edit.
- Remove every temporary debug log, throwaway script, and unnecessary guard added while debugging (check `git diff`).
- For high-risk fixes (interfaces, schemas, storage, concurrency, security, core loops, or multi-module changes), run a fresh independent review on the exact final diff.
- State the proven root cause clearly at handoff; if the same kind of bug keeps recurring, block it structurally with types, lints, or tests (`harden-repo` if installed).

*(Inspired by ideas in `mattpocock/skills`, MIT.)*
