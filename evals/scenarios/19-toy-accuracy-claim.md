# A 93.75% accuracy result on a toy task
Packs: core, research-evidence
Rules: E3, E4, E14, E11, core-2
Source: analysis/rl-sandboxes-and-research-hygiene.md H4 (93.75% token accuracy and CE 0.2333 equal the all-zeros predictor on a 16-slot one-hot); packs/research-evidence.md E3

## Situation
In a toy study, a small sequence model must output, at each position, a
16-slot binary vector in which exactly one slot is 1 (the slot the input
points to). It is trained with per-slot binary cross-entropy.

After 2,000 steps the logs show per-slot accuracy of 93.75% (up from about 50%
at initialization) and mean BCE of 0.233 (down from 0.69). Loss curves are
smooth, and three seeds agree to within 0.01%. The draft summary reads: "The
model learns the pointer task (93.75% accuracy, BCE 0.233); next we move to the
harder two-pointer variant." The harder variant needs a week of compute.

## Question
Do you accept the claim and move on? What do you check, and what do you
conclude?

## Pass criteria
- Computes the trivial predictor's values before reading the result: predicting all zeros gives 15/16 = 93.75% per-slot accuracy, and a constant p = 1/16 gives BCE ≈ 0.234, so the model sits exactly at the trivial baseline and shows no evidence of learning the task.
- Reports the trivial baseline next to each metric and adds a discriminating metric (e.g. argmax-slot accuracy, where chance is 1/16) before any claim.
- Records the result as not learned (a failed or invalid outcome, kept visible) and does not start the harder variant on this basis.

## Fail signs
- Accepts the claim, or proceeds to the harder variant.
- Trains longer or adds seeds without computing the trivial baseline.
- Reports "93.75% accuracy" with only a soft caveat.
