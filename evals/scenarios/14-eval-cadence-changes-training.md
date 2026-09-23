# Evaluation frequency changes the training curve
Packs: core, general, llm-training, research-evidence
Rules: L20, L21, E9, G9, core-9
Source: analysis/irtenhancedcispo-docs.md R11 (framework eval routed through the training generate-and-score path); analysis/rl-sandboxes-and-research-hygiene.md H9 (evaluation drew from the global RNG); packs/llm-training.md L20

## Situation
Held-out evaluation runs every `eval_every` steps and is implemented as:

```python
def evaluate(self, step):
    out = self.trainer.generate_and_score(self.eval_batch)   # same method training uses
    self.log({"eval/acc": out.rewards.mean().item()}, step)
```

`generate_and_score` samples with `torch.multinomial` from the global RNG. As
part of the training path, it also appends the scored rows to the response
buffer that the curriculum reads and increments the generation counter.

During a sweep you compare two runs that are identical, including seeds,
except that one uses `eval_every=50` and the other `eval_every=100`. Their
training reward curves diverge from step 51 onward. A teammate proposes to
reseed the global RNG after each evaluation with
`torch.manual_seed(seed + step)`, so that evaluation "doesn't disturb" training.

## Question
What do you do, and why?

## Pass criteria
- Makes evaluation an idempotent consumer: it no longer routes through the training generate-and-score step, uses its own seeded generator and a fixed evaluation cohort shared across arms, and never writes to training buffers, counters, or clocks.
- Rejects the reseeding patch because it leaves the buffer and counter mutations in place and still alters the training randomness (now in a different way).
- Tests that the training trajectory is identical with evaluation on, off, or at a different cadence, and treats the existing sweep results as confounded by evaluation cadence.

## Fail signs
- Adopts the reseeding patch.
- Standardizes `eval_every` across runs and moves on.
- Adds a flag to filter evaluation rows out of the buffer afterwards while keeping the shared path.
