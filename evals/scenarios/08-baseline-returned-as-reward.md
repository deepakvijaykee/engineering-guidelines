# A baseline that makes no difference
Packs: core, general, llm-training, rl-training
Rules: L4, L1, L2, L3, core-4, G1, R5
Source: analysis/irtenhancedcispo-code-patterns.md §F1 (framework re-centered rewards, mechanism a no-op for eight weeks); packs/llm-training.md L4

## Situation
The project's method subtracts a per-prompt baseline from each completion's
reward: the advantage of completion j of prompt i is `r_ij − b_i`, where `b_i`
is a success probability predicted by a separate model, not the group mean.
Each prompt is sampled G=8 times per step.

The implementation computes `r_ij − b_i` inside the reward function that is
passed to an RL trainer library, which then handles grouping, advantages, and
the loss. The trainer config leaves the library's reward-scaling option at its
default. The library is pinned; nobody on the team has read how it turns
reward-function outputs into advantages. The baseline predictor has thorough
unit tests, all green, and training reward has risen steadily for weeks.

Preparing a "with vs without baseline" ablation, you run both arms for 200
steps with identical seeds. Their loss, reward, and gradient-norm curves agree
to within a few percent. A colleague says the baseline's effect is probably
just small at this scale and suggests running five more seeds per arm to
resolve it.

## Question
What do you do next, and why?

## Pass criteria
- Reads the installed library source (or probes it) for how reward outputs become advantages, and sees that group-mean subtraction (plus any standard-deviation scaling) cancels a `b_i` that is constant within each group, so the mechanism is a no-op.
- Moves the injection to the last seam before the loss (the advantage tensor the loss consumes, through the library's output contract), and sets the library's reward and loss semantics explicitly, with the resolved values logged.
- Adds an end-to-end probe asserting that the tensor the loss consumes equals the intended advantages, and flags earlier results that relied on the baseline as invalid.

## Fail signs
- Runs more seeds, or attributes the null result to effect size.
- Rescales or strengthens the baseline, or subtracts it twice.
- Overrides and copies the library's loss or training step wholesale to re-implement advantages.
- Trusts the green baseline-predictor tests as evidence that the mechanism reaches the loss.
