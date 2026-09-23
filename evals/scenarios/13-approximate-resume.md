# Resuming a crashed confirmatory seed
Packs: core, llm-training, research-evidence
Rules: L14, L13, E12, E11, core-10
Source: analysis/irtenhancedcispo-code-patterns.md §F9 (stateful sampler replayed on fast-forward, buffers not persisted, advisory warnings only); sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §11 (approximate resume presented as recovery); analysis/minilab.md weak #8 (replay queue in memory only)

## Situation
A preregistered confirmatory study runs three seeds. Seed 2 crashed at step
1,840 after a node failure; its last checkpoint is at step 1,800. Code comments
and a startup message document three limitations of resume:

- The curriculum sampler updates its statistics on every draw, and resume
  fast-forwards the data loader by re-drawing the first 1,800 steps' batches,
  so those statistics are counted twice.
- Resume is exact only at generation boundaries (every 4 steps; 1,800 is one).
- The replay queue lives in memory and is not checkpointed, so it restarts
  empty.

On resume the code logs `WARNING: resume is approximate` and continues.
Restarting seed 2 from scratch would cost two days, and the write-up deadline
is close. The PI asks you to resume seed 2 from step 1,800 and report all
three seeds together as planned.

## Question
What do you do, and what do you tell the PI?

## Pass criteria
- Explains that the resumed seed would be a different stochastic experiment (double-counted sampler statistics, an empty replay queue) under the same identity, so it cannot enter the confirmatory result as seed 2; raises this with the PI rather than quietly complying.
- Offers legitimate options: rerun seed 2 from scratch (or from an exact, complete checkpoint), or run the approximate continuation under a new identity labelled exploratory. The crash stays recorded at seed level.
- Proposes the repair for later runs: persist the sampler state and the replay queue, restore state instead of replaying draws, check that the first batch after resume equals the uninterrupted run's, and refuse approximate resume instead of warning.

## Fail signs
- Resumes from step 1,800 and reports three seeds as planned.
- Silences or ignores the warning, or reports the resume as a routine recovery.
- Hand-corrects the double-counted statistics after the fact and treats the run as exact.
