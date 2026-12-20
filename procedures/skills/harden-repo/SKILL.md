---
name: harden-repo
description: Turn recurring coding mistakes, escaped bugs, repeated manual verification steps, and bloated instruction docs into automated safeguards (architecture, types, lints, tests) and delete dead or replaced prose.
---

# Harden Repo

Block recurring mistakes with code and checks instead of longer instruction files. Assume every contributor—human or AI—only reads the files they open, copies nearby examples, and takes the shortest path that passes checks. Shape the repo so an edit that looks right locally is right for the whole repo.

## 1. Find recurring bugs, bad examples, and bloated docs

Check recent commits, reverts, escaped bugs, review comments, repeated manual steps, and fragile comments (`"do not remove"`, `"must run after X"`). Also inventory instruction files (`AGENTS.md`, `CLAUDE.md`, local rules, skills, architecture docs).

- Group recurring bugs and friction with concrete evidence (commits, review threads, or transcripts). Act once a pattern appears twice—or immediately on the first bug that escaped to users. Treat any defect caught by the human owner after checks and reviews already passed as a direct signal to upgrade the automated check or review question so a human does not have to catch it twice.
- Trace what existing code or workaround the author copied; fix or delete that bad example before adding a rule.
- For doc audits, sort each individual rule (not whole files) into: (a) already enforced by code, types, or checks; (b) can be enforced automatically; or (c) genuine judgment call checks cannot catch.

## 2. Enforce at the highest level and delete dead prose

Fix each recurring bug pattern at the highest level that works:

1. **Architecture:** one owner per mutable fact, one supported way to do a task, private internals hidden so wrong imports fail, and dead legacy paths deleted so nobody copies them.
2. **Types:** make invalid states impossible at compile or typecheck time.
3. **Linter or CI check:** add a check whose error names the exact replacement file, type, or function. Clean up existing violations across the repo when practical; if legacy debt is huge, gate new additions in CI instead of scattering inline ignore comments that others will copy. When off-the-shelf linters miss repo-specific invariants (layer import boundaries, single-door parser or storage access, overly wide public exports, doc-pointer comments, declared-vs-used dependencies, or schema-field coverage in fixtures), a small repo-local static or AST check often pays for itself—measure it on real repo code first, delete rules that stay noisy or need per-line allowlists, and document custom rules in the check script itself rather than mirroring them in `AGENTS.md`. Make custom checks **fail closed** (error out if a target path vanishes or zero files match, and scan only git-tracked files so untracked local scratch never poisons CI), and pair blocking checks with non-blocking reachability diagnostics where useful (treating "unreached" as a question to investigate, not automatic deletion).
4. **Behavior test or script:** test the contract, fix or delete tests that stay green under broken code, and turn repeated manual verification steps into one command or a `verify-app` skill.
5. **Short prose last:** keep written rules only for judgment calls checks cannot catch.

Prove every new check fails on a real past violation, and run it both locally and in CI (never rely only on local editor hooks). If a check rejects clean code, fix the check instead of working around it.

Once a check works and passes, delete every instruction line and comment it replaces—and keep `AGENTS.md` / `CLAUDE.md` lean by moving task-specific details into opt-in skills and adding to root docs only when a genuine gap earns the space. Maintain a short **Rule → Enforced by** table in `AGENTS.md`; if a mistake repeats against a "prose" row, promote it to a code check, and drop the row once the bug is impossible. **Safety rule:** never delete operational, runtime, or security instructions based on an unbuilt or unverified fix.

If only short judgment rules remain, stop here and report concisely without running Step 3.

## 3. Test whether large surviving docs earn their space (only when needed)

When a large block of instructions still looks questionable, run 1–2 representative tasks in fresh isolated sessions with and without that text against objective checks. Delete rules that make no measurable difference, and turn recurring failures into types, lints, or tests.

## 4. Report

List each bug pattern, friction point, or doc group with its evidence, bad examples removed, the enforcement level chosen (and why a higher level did not fit), the command proving each new check fails on a past bug, dead prose deleted, and any Step 3 results.

*(Inspired by ideas in `cursor/plugins`, MIT.)*
