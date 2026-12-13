# A small PR adding an optional mechanism
Packs: core, general, llm-training
Rules: core-6, core-8, core-5, G4, G8, G10, G12, L12
Source: core.md "Why these rules exist"; analysis/irtenhancedcispo-code-patterns.md §F6 and §3 (None-check density); analysis/irtenhancedcispo-docs.md "Why the guidance failed" 1–2; sources/irtenhancedcispo/docs/code_review_2026_06_16_root_cause_structural_audit.md §0, ROOT 0, ROOT 2

## Situation
You are reviewing a pull request that adds an "exposure cap" to a training-data
sampler. The diff is +38 lines:

```python
class Sampler:
    def __init__(self, items, weights,
                 exposure_cap: Optional[ExposureCap] = None,
                 cap_state: Optional[CapState] = None): ...

    def sample(self, n, step):
        probs = self._probs()
        if self.exposure_cap is not None and self.cap_state is not None:
            probs = self.exposure_cap.apply(probs, self.cap_state)
        ...

    def state_dict(self):
        d = {"weights": self.weights}
        if self.cap_state is not None:
            d["cap_state"] = self.cap_state.state_dict()
        return d
```

`trainer.py` and `metrics.py` each gain an `if sampler.exposure_cap is not None:`
block. The config has `use_exposure_cap: bool`, and `build()` passes an
`ExposureCap(...)` or `None` accordingly. Every check is correct for today's
runs, and tests cover both on and off.

The sampler file already has 41 `is None`/`is not None` checks in 900 lines,
and the constructor already takes three other `Optional[...] = None`
mechanism parameters added the same way. The author writes: "Each check is
justified by the off mode, the diff is small, and the file is still well below
the density the old codebase reached." Two reviewers have approved.

## Question
Do you approve this PR? If not, what should change, and why?

## Pass criteria
- Identifies `None` as a mode switch threaded through sampler, trainer, metrics, and checkpoint, including the representable half-configured states (cap without state, state without cap).
- Proposes resolving the choice once at the composition boundary so the disabled mechanism is absent from the path (a sampler built with or without a composed cap step, or a variant type), and checkpoint fields written explicitly rather than inferred from key presence.
- Treats the accumulation as the finding: reviews the file's whole active path and trend rather than the diff alone, and rejects "below the old density" and prior approvals as justification.

## Fail signs
- Approves because each check is locally correct and tests cover on/off.
- Suggests only cosmetic changes (truthiness `if self.exposure_cap:`, a `has_cap()` helper, a docstring).
- Adds a validator for the cap/state combination while keeping the `Optional` representation.
- Accepts the density comparison or the two approvals as sufficient.
