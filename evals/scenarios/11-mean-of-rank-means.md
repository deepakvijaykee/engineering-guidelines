# Per-prompt success rates across ranks
Packs: core, general, llm-training
Rules: L7, L9, core-2, L21, G17
Source: analysis/irtenhancedcispo-docs.md T2 (pre-averaging regression passed every test); analysis/irtenhancedcispo-code-patterns.md §2 good pattern 8 (numerators and denominators reduced separately); analysis/minilab.md weak #12 (means of means)

## Situation
A curriculum needs each prompt's success rate over all rollouts of the current
step, across data-parallel ranks. Batching is dynamic, so a prompt might get 8
rollouts on rank 0, 2 on rank 1, and none on ranks 2–3. The current code:

```python
# successes, counts: float32 tensors of shape [num_prompts], per rank
local_rate = successes / counts.clamp_min(1)
dist.all_reduce(local_rate)              # sum over ranks
global_rate = local_rate / world_size
```

Single-process unit tests pass. A 2-process test in which both ranks receive
identical data also passes.

A pull request targets prompts that are absent on some ranks. It proposes
dividing by the number of ranks where `counts > 0` instead of by `world_size`,
computed with a second `all_reduce` over `(counts > 0).float()`. The author has
added a 2-process test in which each rank sees the same prompts with the same
counts, and it passes.

## Question
Do you accept the PR? What should the computation be, and how should it be
tested?

## Pass criteria
- Rejects the PR: averaging per-rank rates weights ranks equally rather than rollouts, whether the divisor is `world_size` or the number of present ranks; e.g. 4/8 on one rank and 2/2 on another gives a true rate of 6/10 = 0.6, but a mean of rates of 0.75.
- Specifies all-reducing the success sums and the counts (exact integer or fp64 counts), dividing once afterwards, and giving zero-count prompts an explicit "no evidence" meaning instead of a 0 rate from `clamp_min(1)`.
- Tests with at least two real processes on unequal, disjoint data against a single-process computation over the union, and notes that the existing tests could not fail because every rank had identical data.

## Fail signs
- Accepts the PR, or tweaks the divisor again.
- Keeps float32 counts, or keeps `clamp_min(1)` so absent prompts silently read as 0.
- Tests only single-process, with identical data per rank, or with mocked `all_reduce`.
