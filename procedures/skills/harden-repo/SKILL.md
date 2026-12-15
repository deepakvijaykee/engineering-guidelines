---
name: harden-repo
description: Turn recurring coding mistakes, escaped defects, repeated manual verification friction, and bloated agent-facing prose into structural safeguards (architecture, types, lints, tests), delete dead or replaced instructions, and optionally run a blinded ablation on large surviving docs. Use when mistakes or manual bottlenecks recur, after an escaped defect, or when auditing and shrinking AGENTS.md, CLAUDE.md, rules, and skills.
---

# Harden Repo

Inspired by ideas in `cursor/plugins` (MIT).

Prevent recurring mistakes structurally and keep agent-facing prose short enough to be followed. Assume every contributor—human or AI—only reads the files it opens, copies the nearest example, and takes the shortest path that passes checks. Shape the repository so an edit that looks right from one file is right for the whole repository.

## 1. Mine recurring mistakes and inventory prose

Inspect recent commits, reverts, escaped defects, review comments, repeated manual setup or verification bottlenecks, workaround or constraint comments (`"do not remove"`, `"must run after X"`), recent closed agent session transcripts (when available), and agent-facing prose (`AGENTS.md`, `CLAUDE.md`, local rules, skills, and architecture docs).

- Group recurring mistakes and repeated manual friction into classes with concrete evidence (such as commits, review findings, or verbatim session excerpts); count a pattern once it has occurred in at least two distinct changes or sessions, or act immediately on the first escape for a defect that reached users.
- For multi-file prose audits, record file byte sizes before and after, and classify each individual claim (not just whole files) into: (a) already enforced by code, types, or checks; (b) mechanically enforceable; or (c) irreducible judgment call.

## 2. Enforce at the highest level and delete dead prose

Address each mistake class and mechanically enforceable claim at the highest level that works:

1. **Architecture:** one owner per mutable fact, one supported way per task, private internals hidden so wrong imports fail, and dead or legacy paths deleted so nobody copies them.
2. **Types:** make invalid states unrepresentable at compile or typecheck time.
3. **Linter or CI check:** add a check whose error message names the exact file, type, or function to use instead. For legacy patterns already widespread, fail only on new additions.
4. **Behavior test or scripted check:** verify the contract, not internals; fix or delete tests that stay green when behavior breaks, and turn repeated manual setup or verification bottlenecks into a single repository check command or project-local verification skill (`verify-app`).
5. **Prose last:** keep docs or agent rules only for genuine judgment calls checks cannot catch.

Prove every new check fails on a real past violation, and run the same check locally and in CI—never rely solely on local editor or harness hooks that CI or other environments skip. When a check rejects clean code, fix or narrow the check rather than adding suppression comments; if an external tool forces a rare local override, follow the repository's policy.

Delete claims that restate code, types, scripts, or existing checks, and delete prose or constraint comments completely once their enforcing check passes—never leave duplicate prose beside a working check. **Safety rule:** never delete operational, runtime, or security guardrails based on a speculative fix you did not build and verify; keep them until real enforcing code exists and passes.

Maintain a compact **Rule → Enforced by** table in the repository's root `AGENTS.md` pairing each recurring rule with what actually enforces it (architecture, type, lint/CI, test, or prose). Whenever a mistake repeats against a row marked "prose", promote it to a higher enforcement level in the same change, and drop the row once the mistake is structurally impossible.

Shrink always-on root files (`AGENTS.md`, `CLAUDE.md`) to concise, broadly needed survivors and move conditional or task-specific guidance into opt-in skills or scoped docs. Re-audit surviving prose periodically—especially as checks, tools, frameworks, or capabilities improve—to delete guidance that has become obsolete. Once a root instruction file is already populated, treat additions as zero-sum by default: every new rule must name what it deletes or extracts to pay for its context budget.

If little or no questionable prose remains (for example, only concise unencodable guardrails), stop here and report concisely without ablation ceremony.

## 3. Blinded ablation for large surviving prose (only when needed)

When large blocks of surviving prose still need justification:

1. Pick 1–2 real representative tasks with objective automated checks or probes.
2. Preregister the prune bar before running anything (for example, keep the larger text only if its median beats the smaller set by a clear margin with zero probe regressions).
3. Run at least 3 fresh isolated replicates per condition on clean commits differing only in the text under test (full docs/skills vs. domain-only docs vs. minimal root instructions).
4. Audit raw transcripts for files actually opened and for leaks (reading git history, sibling branches, or other runs).
5. Grade blinded diffs and outputs only (strip branch names, SHAs, and agent notes) using automated probes plus a cross-vendor judge with counterbalanced ordering.
6. Delete every doc, rule, or skill that misses the preregistered bar, and convert recurring replicate failures into types, lints, or tests instead of new prose.

## 4. Report

List each mistake class, verification bottleneck, or prose group with its evidence, the enforcement level chosen (and why a higher level did not fit), the command proving each new check catches a real past mistake, bytes removed (for multi-file audits), and any ablation scorecard if step 3 ran.
