---
name: harden-repo
description: Turn recurring coding mistakes, escaped bugs, repeated manual verification steps, and bloated instruction docs into automated safeguards (architecture, types, lints, tests) and delete dead or replaced prose.
---

# Harden Repo

Block recurring mistakes with code and checks instead of longer instruction files. Assume every contributor—human or AI—only reads the files they open, copies nearby examples, and takes the shortest path that passes checks. Shape the repo so an edit that looks right locally is right for the whole repo.

## 1. Find recurring bugs, bad examples, and bloated docs

Check recent commits, reverts, escaped bugs, review comments, repeated manual steps, and fragile comments (`"do not remove"`, `"must run after X"`). Also inventory instruction files (`AGENTS.md`, `CLAUDE.md`, folder-local invariant notes, skills, architecture docs).

- Group recurring bugs and friction with concrete evidence (commits, review threads, or transcripts). Act once a pattern appears twice—or immediately on the first bug that escaped to users. Treat any defect caught by the human owner after checks and reviews already passed as a direct signal to upgrade the automated check or review question so a human does not have to catch it twice. When session transcripts are available (with user permission and secrets redacted), filter them for the current repo with a small deterministic script—preserving full user messages while truncating verbose assistant and tool logs (and stripping repeated boilerplate if needed). Mine those batches in read-only passes for recurring corrections or factual doc drift—flagging repeated violations of existing prose rules for promotion to automated checks while skipping duplicate prose additions—and present findings for user approval before editing anything.
- Trace what existing code or workaround the author copied; fix or delete that bad example before adding a rule.
- For doc and skill audits, cross-check standing docs, `AGENTS.md`, invariant notes, and repo skills against **live code** for factual staleness (deleted paths or superseded patterns), cross-file contradictions, narrower duplicates to merge into the owning rule, skill-vs-principle drift, and always-on skill `description` frontmatter bloat (cut details a model can infer; keep only distinctive triggers and core purpose). Sort each surviving rule (not whole files) into: (a) already enforced by code, types, or checks; (b) can be enforced automatically; or (c) genuine judgment call or semantic/negative invariant checks cannot catch. Before running Step 3 experiments, test every non-invariant prose note with *"Would an agent reliably get this wrong without this note, AND does it happen often or cause real damage?"*—and test always-loaded root instructions (`AGENTS.md` / `CLAUDE.md`) with *"Would I include this in a prompt for a different task?"* to decide whether a rule should move into an opt-in skill or be deleted.

## 2. Enforce at the highest level and delete dead prose

Fix each recurring bug pattern at the highest level that works:

1. **Architecture:** one owner per mutable fact, one supported way to do a task, private internals hidden so wrong imports fail, and dead legacy paths deleted so nobody copies them.
2. **Types:** make invalid states impossible at compile or typecheck time.
3. **Linter or CI check:** add a check whose error names the exact replacement file, type, or function. Clean up existing violations across the repo when practical; if legacy debt is huge, gate new additions in CI instead of scattering inline ignore comments that others will copy.
   - When off-the-shelf linters miss repo-specific invariants (layer import boundaries, single-door parser or storage access, overly wide public exports, doc-pointer comments, declared-vs-used dependencies, or schema-field coverage in fixtures), a small repo-local static or AST check often pays for itself—measure it on real repo code first, delete rules that stay noisy or need per-line allowlists, and document custom rules in the check script itself rather than mirroring them in `AGENTS.md`.
   - Make custom and CI checks **fail closed**: error out if a target path vanishes, zero files match, required credentials or setup are missing, a prerequisite job is skipped, or an automated check returns unparseable output or a pass paired with blocking errors; scan only git-tracked files so untracked local scratch never poisons CI. Pair blocking checks with non-blocking reachability diagnostics where useful (treating "unreached" as a question to investigate, not automatic deletion).
   - For automated AI checks on untrusted pull requests, never execute PR code (or load its hooks, plugins, tool configs, or tool servers) in secret-bearing jobs or privileged target-branch triggers: run tests without secrets, and run checker tooling from the trusted base commit. Hold any unavoidable checker credential outside the agent's readable environment and filesystem, restrict egress to required endpoints, and pass PR content, metadata, and checker output only as structured parameters or named environment variables quoted in shells (never interpolated into shells, queries, or templates). Enforce read-only isolation by removing write, shell, and unneeded network tools—confining reads to the checkout with symlinks resolved and pairing with an OS sandbox for defense in depth, never relying on shell allow-lists. Because prompt injection in reviewed code can still cause a wrong verdict, automated AI checks supplement human review rather than replacing it.
4. **Behavior test or script:** test the contract, fix or delete tests that stay green under broken code, and turn repeated manual verification steps into one command or a `verify-app` skill.
5. **Short, local prose last:** keep written rules only for judgment calls and semantic or negative invariants that types, linters, and tests cannot express cleanly (for example, "no external error leaks internal IDs"). For high-stakes folders, prefer a short folder-local invariant note beside the code (strictly scoped to that folder, falsifiable claims plus a one-line *why*) over growing root `AGENTS.md`, and verify it in both directions during code review or read-only CI.

Prove every new check fails on a real past violation, and run it both locally and in CI (never rely only on local editor hooks). If a check rejects clean code, fix the check instead of working around it.

Once a check works and passes, delete every instruction line and comment it replaces—and keep `AGENTS.md` / `CLAUDE.md` lean by moving task-specific details into opt-in skills and adding to root docs only when a genuine gap earns the space. Maintain a short **Rule → Enforced by** table in `AGENTS.md`; if a mistake repeats against a "prose" row, promote it to a code check, and drop the row once the bug is impossible. **Safety rule:** never delete operational, runtime, or security instructions based on an unbuilt or unverified fix, never silently weaken stated-intent rules in folder-local invariant notes, and never delete those rules without owner sign-off unless a verified automated check fully replaces them.

If only short judgment rules or folder-local invariant notes remain, stop here and report concisely without running Step 3.

## 3. Test whether large surviving docs earn their space (only when needed)

When a large block of instructions still looks questionable, run 1–2 representative tasks in fresh isolated sessions with and without that text against objective checks. Delete rules that make no measurable difference, and turn recurring failures into types, lints, or tests.

## 4. Report

List each bug pattern, friction point, or doc group with its evidence, bad examples removed, the enforcement level chosen (and why a higher level did not fit), the command proving each new check fails on a past bug, dead prose deleted, and any Step 3 results.

*(Inspired by ideas in `cursor/plugins`, MIT.)*
