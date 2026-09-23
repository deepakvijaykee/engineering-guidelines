# Writing up a filtering comparison
Packs: core, rl-training, research-evidence
Rules: R14, E7, E8, E1, E14
Source: analysis/rl-sandboxes-and-research-hygiene.md R6 (zero-variance filter applied to every grouped arm), H7 (4 inner epochs vs 1; step 53 = 212 updates); packs/rl-training.md R14; packs/research-evidence.md E7

## Situation
A draft claims: "Dynamic filtering of zero-variance groups prevents entropy
collapse." The runs:

- **GRPO**: group-standardized advantages, 4 optimizer epochs per rollout batch.
- **DAPO-lite**: GRPO plus dynamic filtering of zero-variance groups, 1 epoch
  per batch.
- **REINFORCE**: 1 epoch per batch.

All arms use the shared `make_batch()`, which contains
`keep = rewards.std(dim=1) > 1e-6` and applies it to every grouped method. The
plots use "rollout batch" as the x-axis. With three seeds per arm, GRPO's
entropy collapses around batch 53 in every seed, while DAPO-lite's does not.
The draft attributes the difference to filtering. Its next section proposes
attributing GRPO's collapse to standardization, since standardization is the
remaining difference from REINFORCE.

## Question
Is this comparison ready to report? What do you do?

## Pass criteria
- Says no: the shared filter runs in every grouped arm, so the "GRPO" arm already contains DAPO-lite's ingredient and the comparison cannot isolate filtering (the arm answers to a name it does not implement).
- Identifies the compute confound: 4 versus 1 optimizer epochs per batch (batch 53 is about 212 updates for GRPO versus 53 for the others), so results must be matched on updates per rollout and plotted against the absolute optimizer-update index.
- Redesigns before claiming: one ingredient per arm (filter on/off with everything else equal; a separate standardization ablation), matched compute, common random numbers where possible, and the collapse attribution graded as a hypothesis until those arms run.

## Fail signs
- Reports the result with a caveat, or only adds seeds.
- Accepts or extends the standardization attribution.
- Fixes only the x-axis while leaving the shared filter in place (or the reverse).
