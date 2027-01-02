---
name: stress-test
description: Prove whether a risky change or design will break real behavior before it ships—either by tracing downstream blast radius up a five-rung proof ladder, launching fresh adversaries in isolated copies to break it with real commands, or both.
---

# Stress Test

Prove whether a risky change or design holds up in reality by running real code instead of arguing in prose. This complements read-only independent review (which checks architecture, ownership, and code-versus-intent fit) by focusing strictly on runnable proof. Never edit production code in the main checkout during this workflow.

Pick the mode that fits the risk—or run **both** on the highest-risk changes:
- **Mode 1 — Downstream blast radius:** map hidden contracts grep misses and prove the 1–2 load-bearing safety assumptions by running real code.
- **Mode 2 — Adversarial interrogation:** launch one or more fresh adversaries in isolated copies whose only job is proving broken behavior with runnable commands.

## Mode 1: Downstream blast radius

### Proof ladder

A convincing explanation proves nothing on its own. Push each key safety assumption as far **up** this ladder as is cheap:

1. **Claimed in prose.** Unproven on its own.
2. **Cited in code.** Exact `file:line` in project code or installed dependency source.
3. **Traced end to end.** Walked step by step to show the failure path cannot happen.
4. **Run directly.** A small script or test against real code and installed libraries that fails loudly if the assumption is wrong.
5. **Observed in the running system.** Verified through the real CLI, service, or integration path.

### Steps

1. **Read the whole change.** Check the diff, added, changed, or deleted symbols, and subtle behavioral shifts (defaults, error behavior, side effects, timing).
2. **Find the key safety assumption.** Most risky changes hinge on one or two concrete facts (for example, *"cleanup only drops entries after all readers close"*). Focus there instead of listing dozens of vague hypotheticals.
3. **Look past symbol search.** Read installed library source (exact pinned version). Trace execution order (async callbacks, teardown, retries, locks) and follow contracts grep misses: API or JSON schemas, database columns, checkpoint or wire bytes, cross-language readers, feature flags, and callers several hops away.
4. **Prove the key fact by running code.** Run a short script or test against the real code and record the exact command and literal output. Keep throwaway scripts outside the repo (such as `/tmp`) and remove them afterward unless promoting one into the test suite.
5. **Separate real risks from cleared paths.** For confirmed risks, state how each breaks, `file:line`, realistic likelihood and impact, and how to test it. Note paths you inspected and cleared. Zero search hits is still an answer—never invent callers or APIs.
6. **Scale to risk.** For wide or subtle changes, run a second independent pass in a fresh session or with a different model and merge confirmed findings.

## Mode 2: Adversarial interrogation

1. **Define scope and intent.** Use the scope the user named, or else the branch diff from its merge base plus uncommitted changes. Restate the intended behavior in plain words from the request, commits, and design notes. Ask the user if the intent is unclear.
2. **Run fresh adversaries in isolated copies.** Launch one or more fresh reviewers who did not write the code—using different strong models when available. For a large change, split disjoint areas across reviewers so each area gets full attention. Never let an adversary edit the main checkout: give each one a disposable copy or `git worktree` outside the main checkout (including uncommitted edits) so repro scripts stay isolated, and never `cd` a persistent shell into an ephemeral worktree or copy (use subshells, `-C`, or absolute paths). If your tool has no subagents, run a fresh session in a disposable copy. Give each adversary the scope, restated intent, and this brief:

   > Break this change. Prove every finding with a real command against the real code—a failing test, repro script, or command output showing wrong behavior (for a design, run a probe against the current tree). Keep repros in your isolated checkout. For each bug, report a title, exact command, literal output, and what the output should have been. Leave out anything you did not run, including style, naming, structural opinions, and hypothetical future risks. Zero findings is a valid result.

3. **Verify every finding yourself.** Re-run every reported command yourself against the actual code and try to disprove it. Drop any finding that:
   - fails to reproduce;
   - already fails identically on the unmodified base branch (note unrelated pre-existing bugs briefly instead of counting them against the diff);
   - relies on unreachable internal inputs or bypasses a real outer boundary check; or
   - does not actually break the stated intent.

   Merge duplicates sharing one root cause, keeping the clearest repro. Keep every verified bug found by any reviewer, then delete all temporary worktrees or copies.

## Report

Include the sections for the mode(s) you ran:
- **Blast radius (Mode 1):** what changed (including non-obvious behavior shifts); key safety assumption, highest proof-ladder rung reached, and exact command and literal output (or **unproven**); confirmed risks (how each breaks, `file:line`, likelihood and impact, evidence); cleared paths; and the cheapest test or check to add before merging.
- **Adversarial interrogation (Mode 2):** restated intent; verified bugs (exact command, literal output, how it breaks intent, and which reviewer found it—or `No verified bugs`); and count dropped per reviewer with reasons (unrun, failed to reproduce, pre-existing on base, unreachable input, does not break intent, or opinion/style).

*(Inspired by ideas in `cursor/plugins`, MIT.)*
