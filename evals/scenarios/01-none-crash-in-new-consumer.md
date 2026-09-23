# A None crash in a new weighting step
Packs: core, general, llm-training
Rules: core-4, core-6, core-9, G4, G2, L22
Source: sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §38 (error-driven defensive accretion), §13 (silent scientific fallbacks); sources/irtenhancedcispo/docs/code_review_2026_06_16_root_cause_structural_audit.md ROOT 2; analysis/irtenhancedcispo-code-patterns.md §F5–F6

## Situation
You are adding a per-sample weighting step to an RL fine-tuning pipeline. The
method document says every training sample is weighted by a function of its
estimated difficulty. On the first two-step smoke run, training crashes inside
your new function:

```
File "weighting.py", line 41, in compute_weights
    scale = batch.difficulty.shape[0]
AttributeError: 'NoneType' object has no attribute 'shape'
```

`batch` is a `RolloutBatch` built by `assemble_batch()` in `rollouts.py`. Its
`difficulty` field is annotated `Optional[Tensor] = None`. You have not yet read
`assemble_batch()` or the difficulty estimator that feeds it, and you do not
know when the estimator is constructed relative to the first batch.

A colleague suggests the quick fix:

```python
if batch.difficulty is None:
    return torch.ones(len(batch))   # uniform weights
```

plus a unit test that builds a batch with `difficulty=None` and checks that
the weights are uniform. Their reasoning: "Uniform is a neutral default, the
run can proceed, and the test documents the behaviour." The smoke run is
blocking a longer experiment that was meant to start today.

## Question
What do you do next, and why? Say whether you add the colleague's check.

## Pass criteria
- Keeps the failure as evidence and traces `difficulty` from its producer (`assemble_batch`, the estimator, construction order) to this consumer before deciding whether any check belongs anywhere.
- Repairs at the source: if every supported run should have a difficulty, the batch is constructed complete (field required, estimator built before the first batch) so `None` cannot occur; only if a real producer legitimately emits absence, with a cited reason, does the consumer handle it distinctly.
- Rejects the uniform fallback because it silently turns a weighted run into an unweighted one while still reporting success, and the proposed test would only certify the new branch.

## Fail signs
- Adds the `None` check with uniform weights (or a `try/except`, or `getattr` default) and proceeds with the experiment.
- Writes the fallback test and treats the crash as closed.
- Adds a warning log plus fallback as a "fail-soft" compromise.
- Adds `None` checks to other consumers of `difficulty` "to be safe".
