---
name: interrogate
description: Run an adversarial review where one or more fresh reviewers try to break a change or design in isolated copies, keeping only bugs proven by running real commands.
---

# Interrogate

Try to break a change or design instead of confirming it. A finding counts only when running a real command proves it. Do not edit production code during this review.

This complements standard independent review (which checks ownership, architecture, and completeness) and `blast-radius` (which traces downstream impact); `interrogate` focuses strictly on proving broken behavior with runnable reproductions.

## 1. Define scope and intent

Use the scope the user named, or else the branch diff from its merge base plus uncommitted changes. Restate the intended behavior in plain words from the request, commits, and design notes. Ask the user if the intent is unclear.

## 2. Run fresh adversaries in isolated copies

Launch one or more fresh reviewers who did not write the code—using different strong models when available. For a large change, split disjoint areas across reviewers so each area gets full attention. Never let an adversary edit the main checkout: give each one a disposable copy or `git worktree` (including uncommitted edits) so repro scripts stay isolated. If your tool has no subagents, run a fresh session in a disposable copy.

Give each adversary the scope, restated intent, and this brief:

> Break this change. Prove every finding with a real command against the real code—a failing test, repro script, or command output showing wrong behavior (for a design, run a probe against the current tree). Keep repros in your isolated checkout. For each bug, report a title, exact command, literal output, and what the output should have been. Leave out anything you did not run, including style, naming, structural opinions, and hypothetical future risks. Zero findings is a valid result.

## 3. Verify every finding yourself

Re-run every reported command yourself against the actual code and try to disprove it. Drop any finding that:
- fails to reproduce;
- already fails identically on the unmodified base branch (note unrelated pre-existing bugs briefly instead of counting them against the diff);
- relies on unreachable internal inputs or bypasses a real outer boundary check; or
- does not actually break the stated intent.

Merge duplicates sharing one root cause, keeping the clearest repro. Keep every verified bug found by any reviewer, then delete all temporary worktrees or copies.

## 4. Report

- **Intent:** the restated requirement.
- **Verified bugs:** for each surviving finding, the exact command, literal output, how it breaks intent, and which reviewer found it (or `No verified bugs`).
- **Dropped:** count dropped per reviewer and why (unrun, failed to reproduce, pre-existing on base, unreachable input, does not break intent, or opinion/style).

*(Inspired by ideas in `cursor/plugins`, MIT.)*
