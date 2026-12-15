---
name: harden-repo
description: Turn recurring coding mistakes, escaped defects, repeated manual verification friction, and bloated agent-facing prose into structural safeguards (architecture, types, lints, tests), delete dead or replaced instructions, and verify large surviving docs earn their context cost. Use when mistakes or manual bottlenecks recur, after an escaped defect, or when auditing and shrinking AGENTS.md, CLAUDE.md, rules, and skills.
---

# Harden Repo

Inspired by ideas in `cursor/plugins` (MIT).

Prevent recurring mistakes structurally and keep agent-facing prose short enough to be followed. Assume every contributor—human or AI—only reads the files it opens, copies the nearest example, and takes the shortest path that passes checks. Shape the repository so an edit that looks right from one file is right for the whole repository.

## 1. Mine mistakes, bad precedents, and prose

Inspect recent commits, reverts, escaped defects, review comments, repeated manual setup or verification bottlenecks, and workaround or constraint comments (`"do not remove"`, `"must run after X"`). Check closed session transcripts when available, and inventory agent-facing prose (`AGENTS.md`, `CLAUDE.md`, local rules, skills, and architecture docs).

- Group recurring mistakes and repeated manual friction into classes with concrete evidence (such as commits, review findings, or verbatim session excerpts); count a pattern once it has occurred in at least two distinct changes or sessions, or act immediately on the first escape for a defect that reached users.
- For each bad change, trace what existing code or workaround the contributor consulted and imitated; fix or remove that misleading precedent before adding a new rule.
- For multi-file prose audits, classify each individual claim (not just whole files) into: (a) already enforced by code, types, or checks; (b) mechanically enforceable; or (c) irreducible judgment call.

## 2. Enforce at the highest level and delete dead prose

Address each mistake class and mechanically enforceable claim at the highest level that works:

1. **Architecture:** one owner per mutable fact, one supported way per task, private internals hidden so wrong imports fail, and dead or legacy paths deleted so nobody copies them.
2. **Types:** make invalid states unrepresentable at compile or typecheck time.
3. **Linter or CI check:** add a check whose error message names the exact file, type, or function to use instead. Clean up existing violations and enforce the rule across the whole repository whenever practical; if legacy volume is too wide to migrate at once, gate new additions via CI diff or a central baseline rather than scattering inline suppression comments that contributors copy alongside the bad pattern.
4. **Behavior test or scripted check:** verify the contract, not internals; fix or delete tests that stay green when behavior breaks, and turn repeated manual setup or verification bottlenecks into a single repository check command or project-local verification skill (`verify-app`).
5. **Prose last:** keep docs or agent rules only for genuine judgment calls checks cannot catch.

Prove every new check fails on a real past violation, and run the same check locally and in CI—never rely solely on local editor or harness hooks that CI or other environments skip. When a check rejects clean code, fix or narrow the check rather than suppressing it; if an external tool forces a rare local override, follow the repository's policy.

Delete claims that restate code, types, scripts, or existing checks, and delete prose or constraint comments completely once their enforcing check passes—never leave duplicate prose beside a working check. **Safety rule:** never delete operational, runtime, or security guardrails based on a speculative fix you did not build and verify; keep them until real enforcing code exists and passes.

Maintain a compact **Rule → Enforced by** table in the repository's root `AGENTS.md` pairing each recurring rule with what actually enforces it (architecture, type, lint/CI, test, or prose). Whenever a mistake repeats against a row marked "prose", promote it to a higher enforcement level in the same change, and drop the row once the mistake is structurally impossible.

Shrink always-on root files (`AGENTS.md`, `CLAUDE.md`) to concise, broadly needed survivors and move conditional or task-specific guidance into opt-in skills or scoped docs. Re-audit surviving prose periodically—especially as checks, tools, frameworks, or capabilities improve—to delete guidance that has become obsolete. Once a root instruction file is already populated, treat additions as zero-sum by default: every new rule must name what it deletes or extracts to pay for its context budget.

If little or no questionable prose remains (for example, only concise unencodable guardrails), stop here and report concisely without running step 3.

## 3. Check whether large surviving prose earns its cost (only when needed)

When a large block of surviving prose still feels questionable, run 1–2 real representative tasks in fresh isolated runs with and without that prose against objective checks (ensuring no context leaks from prior runs). Delete every rule or doc that makes no measurable difference, and convert recurring failures into types, lints, or tests instead of new prose.

## 4. Report

List each mistake class, verification bottleneck, or prose group with its evidence, any misleading precedents removed, the enforcement level chosen (and why a higher level did not fit), the command proving each new check catches a real past mistake, dead or replaced prose removed, and any comparison results if step 3 ran.
