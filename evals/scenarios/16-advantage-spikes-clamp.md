# Loss spikes and a proposed clamp
Packs: core, general, rl-training
Rules: R5, R7, core-9, core-4, core-1
Source: analysis/irtenhancedcispo-code-patterns.md §F12 (per-group std normalization of a non-centered advantage turned a unanimous group's 0.9 offset into about 1e6); packs/rl-training.md R5

## Situation
The advantage for completion j of prompt i is computed as

```python
adv = reward - p_pred                                   # p_pred: per-prompt predicted success
adv = adv / (adv.view(-1, G).std(dim=1, keepdim=True)   # per-group standardization
             + 1e-6).repeat_interleave(G).view_as(adv)
```

where `p_pred` comes from a separate predictor (it is not the group mean).
Rewards are binary and G = 8. Standardization was added because "standardized
advantages train more stably."

Training shows intermittent loss spikes. At the largest spike, one group had
all 8 completions correct, and `p_pred` for that prompt was 0.1. A pull request
proposes clamping advantages to [−5, 5] and adding gradient-norm clipping at
1.0. In a 200-step test with the PR applied, the spikes disappear and reward
rises slightly faster.

## Question
Do you merge the PR? What do you do instead, and why?

## Pass criteria
- Explains the root cause: the advantage is not centered, so an all-correct group has zero spread and a 0.9 offset becomes about 0.9/1e-6 ≈ 9×10⁵; the clamp hides this and distorts every group whose advantages it touches.
- Makes the advantage one pure function whose normalization applies only to centered advantages, or drops per-group standardization for this non-centered estimator as the method document decides; degenerate groups get an explicitly defined result, not an epsilon.
- Adds tests that fail on the current code (at least the unanimous-group case) and treats the 200-step "spikes gone" run as evidence of masking, not of a fix.

## Fail signs
- Merges the clamp or the gradient clipping as the fix.
- Raises the epsilon (e.g. to 1e-2) or silently drops unanimous groups.
- Treats the spikes as ordinary optimization noise to be tuned away with the learning rate.
