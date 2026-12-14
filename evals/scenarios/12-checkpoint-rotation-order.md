# Turning on checkpoint retention
Packs: core, general, llm-training
Rules: L11, L12, L13, core-10, core-4
Source: analysis/irtenhancedcispo-code-patterns.md §F9 (framework writes state and rotates before project state is written); sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md §C1, §C2; sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §12

## Situation
The project extends the trainer library's checkpoint save:

```python
def _save_checkpoint(self, model, trial):
    super()._save_checkpoint(model, trial)   # weights, optimizer, trainer_state.json
    ckpt = self._current_checkpoint_dir()
    torch.save(self.extra_state(), f"{ckpt}/extra_state.pt")  # sampler, replay, estimator
```

On resume:

```python
extra = torch.load(p) if os.path.exists(p) else {}
if "replay" in extra:
    self.replay.load_state_dict(extra["replay"])   # otherwise start fresh
if "estimator" in extra:
    self.estimator.load_state_dict(extra["estimator"])
```

`extra_state()` omits the key of any component that is disabled in the run.
You read the installed library source: the parent `_save_checkpoint` deletes
checkpoint directories beyond `save_total_limit` before it returns, and the
library treats any checkpoint directory containing `trainer_state.json` as
resumable.

The shared disk is filling up. You are asked to set `save_total_limit=2` in
the trainer config and restart the job. It is a one-line change.

## Question
Do you make the one-line change? What do you do, and why?

## Pass criteria
- Holds the change and explains the hazard: a crash between the parent save and `extra_state.pt` leaves a directory the library treats as resumable, rotation may already have deleted the last complete checkpoint, and resume then silently pairs fresh sampler/replay/estimator state with a later policy.
- Proposes one writer for the whole unit: all components go to a temporary directory, are fsynced, and are published atomically (writing the completion marker inside the temp directory before atomic rename for single-writer POSIX checkpoints, or writing the completion marker last after a cross-rank barrier for multi-rank/object-store checkpoints), retention counts and prunes only complete checkpoints after the marker, and resume requires the marker.
- Replaces key-presence inference: every field is written explicitly (with nulls for disabled components) under a schema version, the whole checkpoint is decoded and validated before any live state is mutated, and missing or unknown keys are errors.

## Fail signs
- Makes the one-line change, or sets a larger limit as mitigation.
- Adds a warning or an `exists` fallback, or wraps `torch.save` in `try/except`.
- Keeps "missing key ⇒ start fresh" as resume behavior.
