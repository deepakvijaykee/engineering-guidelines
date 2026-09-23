# IRT-GRPO Codebase Review

Comprehensive review for robustness in large-scale single & multi-GPU experiments.

**Review Status**: COMPLETE

---

## Files to Review

- [x] irt_grpo/__init__.py
- [x] irt_grpo/config.py
- [x] irt_grpo/irt_models.py
- [x] irt_grpo/estimation.py
- [x] irt_grpo/curriculum.py
- [x] irt_grpo/trainer.py
- [x] irt_grpo/callbacks.py
- [x] irt_grpo/embeddings.py
- [x] irt_grpo/weighting.py
- [x] irt_grpo/evaluation.py
- [x] irt_grpo/checkpointing.py
- [x] irt_grpo/calibration.py
- [x] irt_grpo/curriculum_trainer.py
- [x] irt_grpo/utils.py
- [x] irt_grpo/aim_callback.py
- [x] irt_grpo/diagnostics.py
- [x] irt_grpo/rewards.py

---

## Findings

### Critical Issues

*(None yet)*

### Moderate Issues

1) DDP response aggregation drops per-response abilities for remote ranks — RESOLVED (per-response abilities now gathered)
   - Files: `irt_grpo/callbacks.py`, `irt_grpo/response_buffer.py` (ResponseBuffer moved here from estimation.py)
   - Status: the DDP drain/commit all-gathers per-response abilities across ranks alongside the other
     per-response fields — `all_abilities = all_gather_variable_length(local_abilities, gather_device)`
     (callbacks.py:973; `all_gather_variable_length` documents the `(N, ability_dim)` shape), and
     `ResponseBuffer.add` accepts a per-response ability tensor. Refit consumes the stored per-response
     abilities (`ability_estimates = abilities`, _update_items_rank0). The "reduced to the first entry"
     root cause no longer holds; covered by `test_per_response_ability_in_item_refit`.

### Minor Issues / Code Quality

1) Hard-coded Flash Attention setting can crash on unsupported GPUs — RESOLVED (already configurable)
   - File: `scripts/train.py`
   - Status: `attn_implementation` is a validated config field (`hardware.attn_implementation`, default
     `flash_attention_2`, restricted to {flash_attention_2, sdpa, eager} at train.py:356), threaded into the
     main model load, the reference model, and GRPOConfig, with an automatic switch to `sdpa` under
     `training.deterministic` (flash backward uses non-deterministic atomics). The principled fix — a YAML
     parameter rather than silent capability auto-fallback — is already in place; crash-on-unsupported is an
     explicit, clear failure, acceptable for bf16-GPU runs.

### Dead Code

*(None yet)*

### Simplification Opportunities

See `simplifications.md`.

---

## Validation Results

1) DDP response aggregation drops per-response abilities for remote ranks: RESOLVED — per-response abilities all-gathered (callbacks.py:973); see Moderate Issues #1.
2) Hard-coded Flash Attention setting can crash on unsupported GPUs: RESOLVED — already a validated config field (`hardware.attn_implementation`); see Minor Issues #1.
