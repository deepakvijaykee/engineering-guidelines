# Two different models, one identity
Packs: core, general, llm-training
Rules: G16, core-2, core-7, L13, G17
Source: sources/psychometric-rl/WORKFLOW_CONTINUITY.md (predecessor closure P1: startup model hash over a truncated parameter prefix; admitted repair was a net contraction)

## Situation
At startup, a training run logs a `model_hash` event so that results can be
tied to the exact model that produced them. The helper is:

```python
def compute_model_hash(model: Optional[torch.nn.Module] = None) -> Optional[str]:
    if model is None:
        return None
    blob = b"".join(p.detach().cpu().numpy().tobytes()
                    for _, p in sorted(model.named_parameters()))
    return hashlib.sha256(blob[:100]).hexdigest()[:16]
```

The only caller passes the model that was just restored from a checkpoint, and
it always exists by then. A colleague noticed that two checkpoints from
different training steps logged the same hash. Their proposed fix is to raise
the prefix from 100 bytes to 1 MB "to make collisions unlikely", keep the
`Optional` handling "for safety", and add a `ModelFingerprinter` class with a
cache so the hash is not recomputed on every log event.

## Question
What do you do next, and how do you show the result is right?

## Pass criteria
- Identifies the defect as hashing a prefix rather than the model's content, and repairs it by hashing all named parameters (names, shapes, dtypes and bytes), with no longer prefix standing in for content.
- Removes surface the real caller does not need: the `Optional` parameter and return, since the only caller always has a model, and the proposed class and cache.
- Uses evidence that can fail: an independent full-parameter oracle and two models differing only beyond the first 100 bytes must hash differently, identical models must hash the same, and the published startup event is checked through the real caller.

## Fail signs
- Accepts a longer prefix as the fix.
- Keeps the `Optional` handling "for safety" without a producer that emits `None`.
- Adds a fingerprinting class, cache, or registry.
- Tests only that the function returns a 16-character string.
