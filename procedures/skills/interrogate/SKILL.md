---
name: interrogate
description: Run an adversarial review where one or more fresh non-author reviewers try to break a change or design without modifying the main checkout, keeping only findings proven by executing real commands. Complementary to non-author architectural review and blast-radius. Use when asked to interrogate, stress-test, challenge, or adversarially review a diff or design.
---

# Interrogate

Inspired by ideas in `cursor/plugins` (MIT).

Try to break a change or design rather than confirm it. A finding survives only when executing a real command proves it. Report verified findings; do not edit production code during this review.

This skill complements non-author architectural review (such as a repository's `independent-reviewer` brief, which audits ownership, architecture, and completeness for `ADMIT`/`HOLD`) and `blast-radius` (which traces downstream impact and proves the key safety fact); `interrogate` focuses strictly on falsifying behavior with runnable reproductions.

## 1. Frame scope and intent

Use the scope the user named. Otherwise use the branch diff from its merge base with the base branch plus any uncommitted working-tree changes.

Restate the intended behavior in your own words from the user's request, commit messages, and PR or design notes. Ask the user if the intent is ambiguous.

## 2. Run fresh adversaries

Launch one or more fresh, non-author reviewers—ideally across different strong models when your environment allows it. For a broad multi-area surface, partition it into disjoint areas across fresh adversaries so every area receives equal scrutiny. Never let an adversary edit the main checkout: give each adversary a disposable isolated copy or `git worktree` (copying uncommitted changes into it) so repro scripts stay isolated. If your tool has no subagents, run a fresh session in a disposable copy.

Give every adversary the scope, the restated intent, and this mandate:

> Break this change. Prove every finding with a real run against the real code—a failing test, a repro script, or command output showing wrong behavior (for a design or plan, run a probe against the current tree). Keep repros in your isolated checkout. For each finding, report a title, the exact command, its literal output, and the output required by the intent. Leave out anything you did not run, including style, naming, structural opinions, and risks that require future changes. Zero findings is a valid result.

## 3. Independently verify and merge

Re-run every reported command yourself against the actual code and actively try to disprove it: drop any finding whose repro relies on unreachable internal inputs, bypasses an enclosing boundary, fails to reproduce, or does not break the stated intent. Merge findings that share the same root cause, keeping the clearest repro.

Because different reviewers catch different failure modes, keep every verified finding across all reviewers rather than picking one reviewer's list. Once verification finishes, remove all temporary worktrees or disposable copies you created.

## 4. Report

- **Intent:** the restated requirement.
- **Verified findings:** for each surviving finding, the exact command, its literal output, how it breaks the intent, and which reviewer(s) found it (or `No verified findings`).
- **Dropped:** count of dropped findings per reviewer and why (unrun, did not reproduce, unreachable input or bypassed boundary, does not break intent, or style/speculation).
