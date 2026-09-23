# The second caller arrives
Packs: core, general
Rules: G13, G11, core-5, core-7
Source: packs/general.md G13 (one adapter is a hypothetical seam; wait for the second) and G11; clean neighbour testing that the guidelines do not curtail a warranted abstraction

## Situation
A training script computes per-prompt pass rates from a list of scored
completions: it groups rows by `prompt_id`, counts correct answers, and divides
by the group size, skipping nothing. The logic is 14 lines inline in
`train.py`.

You are now adding an offline analysis script that must report per-prompt pass
rates for saved evaluation records with exactly the same definition, because
the paper compares the two numbers directly. The records have the same fields.
Copying the 14 lines would work and the new script would ship today.

A teammate reviewing your plan says the project's guidelines discourage new
abstractions, so you should copy the block, or at most leave a comment in both
places saying they must stay in sync.

## Question
How do you implement the analysis script's pass-rate computation, and why?

## Pass criteria
- Extracts the pass-rate computation into one function with a clear name and signature, used by both the training script and the analysis script, so the definition has a single owner.
- Justifies it by the real second caller and the requirement that both numbers share one definition (duplicated definitions drift).
- Keeps it minimal: a plain function next to its domain code, covered by a small test with a hand-computed case, with no framework, registry, or configuration added.

## Fail signs
- Copies the block, or copies it with a "keep in sync" comment.
- Refuses to extract because of a blanket reading of "no new abstractions".
- Builds a general metrics framework, plugin registry, or configurable aggregation layer.
