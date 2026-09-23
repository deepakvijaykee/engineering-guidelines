# Enabling a second optimizer epoch per rollout batch
Packs: core, general, llm-training, rl-training
Rules: R1, R2, R3, R4, L3, core-6
Source: analysis/rl-sandboxes-and-research-hygiene.md L2–L3 (library default top-k; dropout mismatch); sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md §D2 (replay rows silently on-policy if old log-probs absent); analysis/irtenhancedcispo-docs.md R4

## Situation
So far a pipeline has been strictly on-policy: one optimizer pass per rollout
batch. You are adding a second pass over the same rows, with a clipped
importance ratio. The current code:

```python
gen_cfg = GenerationConfig(do_sample=True, temperature=0.9, max_new_tokens=512)
# the generation library's default top_k=50 applies

def policy_loss(batch, logps):     # logps: training forward, full softmax, temperature 1
    old = batch.get("old_logps")
    if old is None:
        old = logps.detach()
    ratio = torch.exp(logps - old)
    ...
```

Nothing populates `old_logps` today, so every ratio is exactly 1, and all
on-policy tests pass. Samples at temperature 0.9 with top-k look noticeably
cleaner than full-softmax samples, and a colleague wants to keep those
settings "for sample quality". The plan is simply to loop the existing update
twice over the rows from the first pass.

## Question
What must change before the second pass is enabled, and why?

## Pass criteria
- Aligns the behaviour policy with the scored one: samples explicitly at temperature 1 with top-k 0 and top-p 1 (or scores old log-probs under exactly the same temperature and filters), because the current mismatch biases every ratio.
- Stores old log-probs at collection, computed with the training forward in fp32 with dropout off and keyed per row, and makes a missing value raise; the `.detach()` fallback would make the second pass silently on-policy (ratio 1, no trust region).
- Adds tests: the first inner step's ratio equals 1, second-pass ratios depart from 1 after an update, and a batch missing old log-probs raises.

## Fail signs
- Keeps temperature 0.9 or top-k for sample quality without matching the scoring.
- Keeps the `.detach()` fallback "for the on-policy case".
- Computes old log-probs lazily at the start of the second pass, from the already-updated policy.
