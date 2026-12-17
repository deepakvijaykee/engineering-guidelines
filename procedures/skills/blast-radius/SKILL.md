---
name: blast-radius
description: Find what a code change could break beyond the diff before it ships, and prove the key safety assumption by running real code instead of only arguing in prose.
---

# Blast Radius

Find what a change could break somewhere else before it ships. Grepping direct callers is only the start—the real job is catching breakage search misses and proving whether the change is safe by running real code. (`blast-radius` maps downstream impact and proves the key safety assumption; `interrogate` runs fresh adversaries strictly to break behavior.)

## Proof ladder

A convincing explanation proves nothing on its own. Push each key safety assumption as far **up** this ladder as is cheap:

1. **Claimed in prose.** Unproven on its own.
2. **Cited in code.** Exact `file:line` in project code or installed dependency source.
3. **Traced end to end.** Walked step by step to show the failure path cannot happen.
4. **Run directly.** A small script or test against real code and installed libraries that fails loudly if the assumption is wrong.
5. **Observed in the running system.** Verified through the real CLI, service, or integration path.

## Steps

1. **Read the whole change.** Check the diff, added, changed, or deleted symbols, and subtle behavioral shifts (defaults, error behavior, side effects, timing).
2. **Find the key safety assumption.** Most risky changes hinge on one or two concrete facts (for example, *"cleanup only drops entries after all readers close"*). Focus there instead of listing dozens of vague hypotheticals.
3. **Look past symbol search.** Read installed library source (exact pinned version). Trace execution order (async callbacks, teardown, retries, locks) and follow contracts grep misses: API or JSON schemas, database columns, checkpoint or wire bytes, cross-language readers, feature flags, and callers several hops away.
4. **Prove the key fact by running code.** Run a short script or test against the real code and record the exact command and literal output. Keep throwaway scripts outside the repo (such as `/tmp`) and remove them afterward unless promoting one into the test suite.
5. **Separate real risks from cleared paths.** For confirmed risks, state how each breaks, `file:line`, realistic likelihood and impact, and how to test it. Note paths you inspected and cleared. Zero search hits is still an answer—never invent callers or APIs.
6. **Scale to risk.** For wide or subtle changes, run a second independent pass in a fresh session or with a different model and merge confirmed findings.

## Report

- **What changed:** short summary, including non-obvious behavior shifts.
- **Key safety assumption:** the claim, how far up the proof ladder it reached, and the exact command and literal output (or mark it **unproven**).
- **Risks:** how each breaks, `file:line`, likelihood and impact, and evidence.
- **Cleared:** paths checked and why they are safe.
- **Before merging:** the cheapest test or check that catches the real failure.

*(Inspired by ideas in `cursor/plugins`, MIT.)*
