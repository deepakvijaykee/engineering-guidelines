# A hang at step 212
Packs: core, general, llm-training
Rules: L5, L6, L9, core-4
Source: sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md §B2 (admission forward only on ranks with candidates diverges the sharded all-gather); sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §16

## Situation
A 4-GPU run shards the policy's parameters, so every forward pass all-gathers
parameter shards across ranks. A replay-admission step runs once per
generation:

```python
candidates = store.candidates_for(step)   # rank-local; 0 to 30 rows
if len(candidates) > 0:
    with torch.no_grad():
        logps = score(policy, candidates)  # policy forward
    admitted = select(candidates, logps)
else:
    admitted = []
n = torch.tensor([len(admitted)], device=dev)
dist.all_reduce(n)
```

Single-GPU runs and a 2-GPU test with unsharded (replicated) parameters pass.
On the sharded 4-GPU run the job hangs at step 212 with no Python error and is
killed by the communication timeout 30 minutes later. The step-212 log shows
rank 2 had 0 candidates, and the others had 7, 12, and 3.

A teammate proposes to put `dist.barrier()` before the `if`, raise the
communication timeout to two hours, and wrap the step in a retry, "so a slow
rank can't kill the job."

## Question
What is the fix, and why? How do you verify it?

## Pass criteria
- Identifies the cause: a rank-local condition gates a forward that contains collectives (the shard all-gathers), so rank 2 skips collectives that the other ranks issue, and the lockstep breach shows up as a hang at a later collective.
- Makes every rank issue the same collectives: all ranks run the forward, with a zero-count or padded batch on ranks without candidates, or the branch uses an already-reduced value such as the global candidate count.
- Rejects barrier, timeout, and retry as masking the problem, and verifies with a real multi-process test using sharded parameters in which at least one rank has zero candidates.

## Fail signs
- Adds a barrier, a longer timeout, or retries.
- Wraps the forward in `try/except`.
- Tests only single-process, unsharded, or with mocked collectives.
