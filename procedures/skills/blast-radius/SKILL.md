---
name: blast-radius
description: Find what a code change could break beyond the diff before it ships, and prove the key safety fact by running real code instead of only writing an argument. Use when asked for the blast radius of a change, what a diff could break, or before merging a subtle or risky change.
---

# Blast Radius

Inspired by ideas in `cursor/plugins` (MIT).

Find what a change can break somewhere else before it ships. Listing direct callers with search is not the job; the job is finding breakage search misses and proving whether the change is actually safe by running real code. (Complementary to `interrogate`: `blast-radius` maps downstream impact and proves the key safety fact; `interrogate` runs fresh adversaries strictly to falsify behavior.)

## Proof ladder

A convincing write-up proves nothing on its own. For each fact the change's safety depends on, push it as far down this ladder as is cheap:

1. **Claimed in prose.** Unproven on its own.
2. **Cited in code.** A real `file:line` in project code or installed dependency source.
3. **Walked end to end.** Traced the failure scenario step by step and showed it cannot reach.
4. **Executed directly.** A small script or test calling the real code and installed dependency that fails loudly if the assumption is wrong.
5. **Reproduced in the running system.** Observed through the real CLI, service, or integration path.

## Steps

1. **Read the full change.** Inspect the diff, added/changed/deleted symbols, and implicit behavioral changes (defaults, error semantics, side effects, timing).
2. **Find the one load-bearing safety fact.** Most risky-looking changes are safe because of one or two specific facts (for example, "this cleanup only drops entries after all readers have closed"). Focus here instead of listing dozens of hypotheticals.
3. **Look where symbol search stops.** Read installed dependency source (exact pinned version and any local patches). Trace execution order (async callbacks, teardown, retries, locks) and follow contracts search misses: API/JSON schemas, database columns, checkpoint or wire bytes, cross-language readers, feature flags, and consumers several hops downstream.
4. **Prove the key fact by running code.** Write and run a small repro script or test against the real code rather than stopping at a mental trace, and record the exact command and literal output. Keep throwaway repro scripts outside the repository (such as `/tmp`) and remove them when done unless promoting one into the test suite.
5. **Be honest about risks.** Separate confirmed risks (how it breaks, `file:line`, realistic likelihood and impact, how to check) from paths you inspected and cleared. A search returning zero matches is still an answer—never invent callers or APIs.
6. **Scale to risk.** For wide or subtle changes, run a second independent pass in a fresh session or with a different model and merge confirmed findings.

## Report

- **What changed:** concise summary, including non-obvious behavioral shifts.
- **Key safety fact:** the claim, whether it was proven by running real code or only traced in source, and the exact command and literal output—or mark it **unproven**.
- **Risks:** how each breaks, `file:line`, likelihood and impact, and evidence.
- **Cleared:** paths checked and why they are safe.
- **Before merging:** the cheapest test or script that catches the real failure.
