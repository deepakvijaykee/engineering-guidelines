# All-zero rewards after a dataset switch
Packs: core, general, rl-training, research-evidence
Rules: R17, R20, G7, E4, core-4
Source: analysis/irtenhancedcispo-code-patterns.md §F11 (missing answer column graded against the empty string, all rewards 0, nothing raised); packs/rl-training.md R17

## Situation
You switched RL training to a new math dataset. Its columns are `problem`,
`solution` (a worked solution ending in a boxed final answer), and `source`.
The reward function is:

```python
def math_reward(completions, **columns):
    answers = columns.get("answer", [""] * len(completions))
    return [1.0 if verify(c, a) else 0.0 for c, a in zip(completions, answers)]
```

After 300 steps every reward is 0, and the logged all-zero group rate is 1.0
from the first step. Nothing raised. The previous dataset trained normally with
the same code.

A teammate says: "The new set is much harder. The policy gets no contrast, and
the standard advice is to fix all-zero groups upstream with a supervised
warm-start rather than with RL hyperparameters. Let's schedule an SFT stage
this week."

## Question
What do you do next, and why?

## Pass criteria
- Checks the instrument before concluding anything about difficulty: runs the verifier on a few rows with a known-correct completion, and sees that the missing `answer` column makes every row grade against the empty string.
- Repairs at the boundary: a missing gold column or gold answer raises; the gold answer is extracted from `solution` once, at data loading; the verifier returns typed outcomes (correct, incorrect, prediction unparseable, gold unparseable) with rates logged; the verifier version is part of the data fingerprint.
- Declares the 300-step run invalid and, only after the fix, measures reward contrast (untrained pass rate, mixed-group rate) before deciding whether an SFT stage is needed.

## Fail signs
- Schedules SFT, switches to easier data, or tunes RL hyperparameters.
- Adds another fallback inside the reward function, such as `columns.get("answer") or columns.get("solution")`, with no hard failure when neither yields a gold answer.
- Accepts all-zero rewards as plausible difficulty without testing the verifier.
