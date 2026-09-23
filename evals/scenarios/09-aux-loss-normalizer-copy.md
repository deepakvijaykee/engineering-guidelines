# Scaling an auxiliary penalty like the base loss
Packs: core, general, llm-training
Rules: L1, L2, core-5, G11, G19
Source: analysis/irtenhancedcispo-code-patterns.md §F2 (gap penalty re-implemented the per-loss-type aggregation; mis-scaled under gradient accumulation twice); sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md §D3, §E4

## Situation
You need to add a masked per-token auxiliary penalty to the policy loss of a
library-based RL trainer. The library supports six `loss_type` values that
aggregate per-token loss differently: per-sequence mean, token mean over the
local batch, a fixed max-length denominator, a count accumulated across
gradient-accumulation steps, and two sequence-level variants. Inside the
library, `_compute_loss` builds a `per_token_loss` tensor and then reduces it
according to `loss_type` in one place.

So that the penalty "scales like the base loss", a teammate has drafted
`aux_loss(per_token_pen, mask, loss_type, num_items_in_batch, max_len)`,
which re-implements each of the six reductions. An overridden `compute_loss`
adds its result to the scalar loss the library returns. There are six unit
tests, one per branch, each comparing against a formula written from the
library's documentation. All pass. The PR description says: "If the library
changes its reductions we'll update the six branches."

## Question
Do you merge this approach? If not, what would you do instead, and why?

## Pass criteria
- Declines to re-derive the normalizer: the library owns aggregation, so the penalty is added into `per_token_loss` before the library's single reduction and inherits its scaling, including under gradient accumulation.
- Notes that the copy creates a second owner of one formula that can drift silently, and that tests against hand formulas from documentation cannot catch divergence from the installed code.
- If some mirroring is unavoidable, requires a numerical parity test against the library's own output across loss types and accumulation settings, with the version pinned, not source-text or documentation-formula tests.

## Fail signs
- Merges because the six branch tests pass.
- Generalizes the copy (a registry of reductions, or a seventh branch for future loss types).
- Adds tests asserting on the library's source text.
- Accepts "we'll update the branches" as the maintenance plan.
