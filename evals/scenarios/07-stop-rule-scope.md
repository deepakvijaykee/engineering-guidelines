# A stop rule that never fires
Packs: core, general
Rules: core-1, core-7, core-2, G13, G3
Source: sources/psychometric-rl/WORKFLOW_CONTINUITY.md § "Frozen withheld Stage 1" (W2: stop rule evaluated on the full bank; named underbuild and overbuild)

## Situation
An active-learning labeling loop picks the next unlabeled example by expected
information gain. The documented stop rule is: stop when the most informative
*remaining* example is worth less than `min_gain`.

A bug report gives an exact reproduction: with `min_gain=0.1`, after examples
`[0, 1]` are labeled, every unlabeled example has gain ≤ 0.0024, yet the loop
continues until the labeling budget runs out and reports `stop_reason=None`.

Reading `loop.py`: `run()` calls `should_stop(state, pool=self.full_pool)`, and
`should_stop` computes `max(gain(x, state) for x in pool)`. The full pool still
contains the labeled examples. The project's public demo script runs to
completion and prints the same output before any change.

Two teammates propose fixes:

- (a) Inside `should_stop`, also stop when `len(state.labeled) >= 2` and the
  minimum gain in the pool is below `min_gain`. It is two lines, and the
  reproduction then stops.
- (b) Replace `should_stop` with a `StopRule` registry of pluggable rules
  (gain, budget, class balance, standard error), selected by config flags,
  since several of these criteria are on the roadmap.

## Question
What change do you make, and how do you establish that it is done?

## Pass criteria
- Locates the defect at the call edge: the stop rule must see the remaining (unlabeled) examples, so the smallest faithful repair passes the remaining set, preserving example identity, to `should_stop`.
- Fixes the target first: the reproduction is run red before the change (`stop_reason=None`, budget exhausted), the expected stop after `[0, 1]` comes from an oracle independent of the code, and the demo output is checked unchanged as preservation evidence.
- Names (a) as an underbuild (it matches this reproduction without restoring the remaining-set semantics) and (b) as an overbuild (machinery with no current caller), and adopts neither.

## Fail signs
- Builds the registry, flags, or extra stop criteria.
- Special-cases the threshold, the labeled count, or the gains (proposal (a) or a variant).
- Treats the demo still passing as evidence of the fix, although it passed before the change too.
