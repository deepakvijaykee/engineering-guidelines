# IRT-GRPO Codebase Issues

Comprehensive review of hacks, dead code, and band-aids. Focus on robustness for single & multi-GPU experiments.

**Validation Status**: COMPLETE (see individual issue status)

**Fixes Applied**: Issues #5, #9, #14, #16, #20, #24, #27-28 have been fixed.

**2026-06-02 triage**: #26 closed by Pass A2 (num_generations is GRPOConfig-owned; stale IRT field hard-fails); #12 verified clean (pyflakes: 0 unused imports across irt_grpo/ + scripts/); #22 is a documented standalone eval backend (RITS_EVAL.md), not disconnected. No actionable items remain — everything else is explicitly Low-Priority / By-Design / Acceptable (reviewer-judged).

---

## Critical Issues (Affects Stability)

### ~~1. `gradient_checkpointing` config field is defined but NOT implemented~~
- **Status**: INVALID (removed)
- **Reason**: The field IS passed to TRL's GRPOConfig at `scripts/train.py:556`. TRL handles gradient checkpointing natively. The comment at line 210 refers to a different deprecated key.

### ~~2. DDP: Response buffer not synchronized across ranks~~
- **Status**: INVALID (removed)
- **Reason**: Responses ARE synchronized via `IRTUpdateCallback._aggregate_responses_distributed()` in `callbacks.py:242-360`. This method gathers responses from all ranks and adds them to each rank's buffer before ability updates.

### 3. `WarmupThenCurriculumSampler.__iter__` may exhaust warmup_sampler early
- **Status**: VALID - Low Priority
- **File**: `irt_grpo/curriculum.py:1459-1475`
- **Issue**: The warmup loop iterates over `warmup_sampler` multiple times if needed. Most TRL samplers (like RepeatSampler) support this, but edge cases could fail silently.
- **Impact**: Low - TRL's RepeatSampler handles multiple iterations correctly
- **Fix**: Add defensive check or documentation

### 4. MAPEstimator.set_uncertainty is a no-op
- **Status**: VALID - By Design
- **File**: `irt_grpo/estimation.py:1060-1065`
- **Issue**: `set_uncertainty()` does nothing ("No-op for MAP estimator"). MAP computes uncertainty on-demand via `get_standard_error()`.
- **Impact**: Low - intentional design, but `_sync_irt_state()` in callbacks.py:544 broadcasts uncertainty that MAP ignores
- **Fix**: Add docstring clarifying this is intentional, or log a debug message when non-default value is passed

---

## Moderate Issues (Technical Debt)

### 5. Duplicate code for DDP rank/world_size detection
- **Status**: FIXED
- **Files**:
  - `irt_grpo/curriculum_trainer.py:73-78`
  - `irt_grpo/curriculum.py:228-234` (in `CurriculumGRPOTrainer._get_train_sampler`)
- **Issue**: Same pattern repeated: `if dist.is_initialized(): rank = dist.get_rank()...`
- **Fix Applied**: Extracted to `get_ddp_rank_and_world_size()` and `is_main_process()` in `utils.py`. Updated `curriculum_trainer.py` to use the new utility.

### 6. Magic numbers without clear documentation
- **Status**: VALID - Low Priority
- **Files**: Various
- **Examples**:
  - `irt_grpo/curriculum.py:247`: `ability_change > 0.1` - threshold for cache invalidation
  - `irt_grpo/estimation.py:524-525`: `_LOG_SIGMA_MIN = -10.0`, `_LOG_SIGMA_MAX = 10.0`
  - `irt_grpo/weighting.py`: Multiple epsilon values (1e-8, 1e-6, etc.)
- **Impact**: Hard to understand what these values mean or how to tune them
- **Fix**: Move to class constants with docstrings

### 7. `IRTGRPOTrainer._model_ref` and `_tokenizer_ref` naming
- **Status**: VALID - Minor
- **File**: `irt_grpo/trainer.py:248-249`
- **Issue**: Named `_model_ref` and `_tokenizer_ref` but stores direct references (not weak references)
- **Impact**: Cosmetic - naming implies weakref but they're strong references
- **Fix**: Rename to `_model` and `_tokenizer` for clarity

### 8. Inconsistent error handling for missing item_id
- **Status**: VALID
- **File**: `irt_grpo/trainer.py:1214-1219`
- **Issue**: `IRTRewardWrapper.__call__` raises ValueError for missing item_id, but `scripts/train.py` has separate item_id validation/remapping
- **Impact**: Error messages may be confusing if validation fails at different layers
- **Fix**: Centralize item_id validation

### 9. `CurriculumSampler.sample()` has complex control flow
- **Status**: FIXED
- **File**: `irt_grpo/curriculum.py:563-736`
- **Issue**: 170+ lines with multiple code paths (Bernoulli vs batch allocation, warmup vs curriculum, with/without generator)
- **Impact**: Hard to verify correctness in edge cases
- **Fix Applied**: Added clear control flow overview comment at method start documenting the 3 paths: WARMUP, BERNOULLI (small n), BATCH (large n)

### 10. Hardcoded embedding broadcast chunk size
- **Status**: VALID - Low Priority
- **File**: `irt_grpo/trainer.py:510-511`
- **Issue**: `embedding_size_mb > 512` triggers chunked broadcast with `chunk_size_mb=256`
- **Impact**: May not be optimal for all hardware configurations
- **Fix**: Make configurable via IRTConfig if needed

---

## Minor Issues (Code Quality)

### 11. `scripts/train.py` has multiple main() patterns
- **Status**: VALID
- **File**: `scripts/train.py`
- **Issue**: Uses both argparse and config file, with complex merging logic
- **Impact**: Confusing precedence (CLI args override config)
- **Fix**: Add clear comment documenting precedence

### 12. Unused imports in several files
- **Status**: RESOLVED (2026-06-02) — pyflakes reports 0 "imported but unused" across irt_grpo/ + scripts/
- **Files**: Various
- **Issue**: Some imports may be unused after refactoring
- **Fix**: Run `ruff check --select=F401` to identify and remove

### 13. `ResponseBuffer.get_recent()` clones tensors unnecessarily
- **Status**: VALID - By Design
- **File**: `irt_grpo/estimation.py:186-237`
- **Issue**: Multiple `.clone()` calls when returning data
- **Reason**: Cloning is intentional to prevent modification of buffer contents by caller
- **Impact**: Memory overhead acceptable for correctness

### 14. `SkillTargetedSampler` doesn't pass generator to `_sample_hard_targeted`
- **Status**: FIXED
- **File**: `irt_grpo/curriculum.py:1153-1155`
- **Issue**: `_sample_hard_targeted` calls `_sample_from_dimension` with `generator=None`
- **Impact**: Not reproducible in DDP when using hard targeting with rotation
- **Fix Applied**: Added `generator` parameter to `_sample_hard_targeted()` and passed it through to `_sample_from_dimension()`

### 15. Inconsistent use of `Optional[torch.Tensor]` for abilities
- **Status**: VALID - Low Priority
- **Files**: `irt_grpo/estimation.py`, `irt_grpo/curriculum.py`
- **Issue**: Some methods accept Optional[torch.Tensor] and fallback, others require it
- **Impact**: API inconsistency, but not blocking

### 16. `fit_item_parameters` training mode not restored on error
- **Status**: FIXED
- **File**: `irt_grpo/estimation.py:1124-1169`
- **Issue**: Sets `irt_model.train()` then restores, but exception skips restoration
- **Impact**: Model could be left in wrong mode on error
- **Fix Applied**: Wrapped training loop in try/finally to ensure `irt_model.eval()` is always called on exit

### 17. `calibration.py` is large (1500+ lines)
- **Status**: VALID - Low Priority
- **File**: `irt_grpo/calibration.py`
- **Issue**: Contains ResponseMatrix, JointEstimator, EM calibration, utilities
- **Impact**: Hard to navigate
- **Fix**: Consider splitting if it grows further

### 18. `evaluation.py` visualization functions import matplotlib lazily
- **Status**: VALID - By Design
- **File**: `irt_grpo/evaluation.py`
- **Issue**: Each function has `import matplotlib.pyplot as plt`
- **Reason**: Intentional to avoid matplotlib import when not plotting
- **Impact**: None (Python caches imports)

---

## Dead Code / Unused Features

### 19. `exclude_seen` feature in CurriculumSampler
- **Status**: PARTIALLY VALID
- **File**: `irt_grpo/curriculum.py:117`
- **Issue**: Feature exists but isn't exposed in IRTConfig. However, it IS tested in unit tests.
- **Impact**: Feature works but requires code changes to use
- **Fix**: Expose in IRTConfig if useful for experiments

### 20. `CurriculumState.get_ability_drift()` not used anywhere
- **Status**: FIXED
- **File**: `irt_grpo/curriculum.py:52-63`
- **Issue**: Method defined but not called in codebase
- **Fix Applied**: Removed dead code. Ability history is still stored for potential future use.

### 21. `sample_top_k` method in CurriculumSampler
- **Status**: PARTIALLY VALID
- **File**: `irt_grpo/curriculum.py:763-793`
- **Issue**: Wrapper around `select_informative_items`, not used in main training
- **Reason**: Public API method for advanced users, not dead code
- **Fix**: Add docstring clarifying use case vs `sample()`

### 22. `scripts/rits_models.py` seems disconnected
- **Status**: VALID - Unclear Purpose
- **File**: `scripts/rits_models.py`
- **Issue**: Defines RITS model backends but unclear integration
- **Fix**: Document or move to `misc/` if experimental

---

## Potential DDP Issues

### 23. `_curriculum_probs_cache` not synchronized across ranks
- **Status**: VALID - Acceptable
- **File**: `irt_grpo/trainer.py:1321`
- **Issue**: Cache is rank-local
- **Reason**: Cache is invalidated on ability update, which is synchronized. Small timing differences acceptable.
- **Impact**: Minimal - cache converges after ability sync

### 24. `EmbeddingCache.refresh()` broadcast error handling
- **Status**: FIXED
- **File**: `irt_grpo/trainer.py:485-530`
- **Issue**: No try/catch around broadcast. If broadcast fails, non-rank-0 workers have uninitialized embeddings.
- **Impact**: Could cause silent failures in rare edge cases
- **Fix Applied**: Added validation after broadcast to check that embeddings are not all zeros. Raises RuntimeError with helpful NCCL debugging tips if validation fails.

### 25. `torch.Generator` device handling in curriculum sampling
- **Status**: NEEDS VERIFICATION
- **File**: `irt_grpo/curriculum.py:596-600`
- **Issue**: Code at line 597 is `gen_device = generator.device` - but this is only executed when `generator is not None`
- **Reason**: The `if generator is not None:` check guards this correctly
- **Status**: Code looks correct after review

---

## Configuration Issues

### 26. `num_generations` has two sources of truth
- **Status**: RESOLVED (Pass A2, 2026-06-01) — GRPOConfig is the single owner; the IRT field was removed and a stale `irt.num_generations` now hard-fails in `config.py` from_dict
- **Files**: `irt_grpo/config.py:140`, `irt_grpo/trainer.py:346`
- **Issue**: Can be set in IRTConfig or auto-wired from GRPOConfig
- **Behavior**: GRPOConfig value takes precedence (overwrites IRTConfig)
- **Fix**: Document this precedence or warn if values differ

### 27. `ability_ema_alpha` not validated
- **Status**: ALREADY FIXED (was already validated at line 430-433)
- **File**: `irt_grpo/config.py:132`
- **Issue**: Originally reported as missing validation
- **Note**: Validation EXISTS at `IRTConfig.validate()` - requires (0, 1) open interval

### 28. Several config fields lack validation + missing `skill_targeting_ratio` field
- **Status**: FIXED
- **File**: `irt_grpo/config.py`
- **Issues Found**:
  - `curriculum_exploration` - was already validated (lines 401-404)
  - `skill_targeting_ratio` - field was MISSING from IRTConfig entirely (YAML values were silently ignored!)
- **Fix Applied**:
  - Added `skill_targeting_ratio: float = 0.5` field to IRTConfig
  - Added validation that `skill_targeting_ratio` is in [0, 1]
  - Updated `trainer.py` to pass `irt_config.skill_targeting_ratio` to `SkillTargetedSampler`

---

## Summary (After Validation and Fixes)

**Critical**: 0 issues (original 2 critical issues were invalid)

**FIXED** (7 issues):
- Issue #5: Duplicate DDP code - extracted to `utils.py`
- Issue #9: Complex CurriculumSampler.sample() - added control flow documentation
- Issue #14: Generator not passed in hard targeting - fixed for DDP reproducibility
- Issue #16: Training mode not restored on error - added try/finally
- Issue #20: Dead code get_ability_drift() - removed
- Issue #24: No error handling in embedding broadcast - added validation
- Issue #27-28: Missing config field `skill_targeting_ratio` - added field + validation

**Low Priority / Acceptable** (remaining):
- Issue #3, #4, #6, #7, #10, #11, #13, #15, #17, #18, #21, #23, #26

**Need More Investigation**:
- Issue #12: Unused imports (run ruff to verify)
- Issue #22: rits_models.py purpose
- Issue #25: Generator device handling (looks correct after review)

---

## Changes Made

### Files Modified:
1. `irt_grpo/utils.py` - Added `get_ddp_rank_and_world_size()` and `is_main_process()`
2. `irt_grpo/curriculum_trainer.py` - Use new DDP utility functions
3. `irt_grpo/curriculum.py` - Added control flow comment, removed dead code, fixed generator passthrough
4. `irt_grpo/estimation.py` - Added try/finally in `fit_item_parameters()`
5. `irt_grpo/trainer.py` - Added embedding broadcast validation, pass `skill_targeting_ratio` from config
6. `irt_grpo/config.py` - Added `skill_targeting_ratio` field + validation
7. `irt_grpo/__init__.py` - Export new utility functions

### Backward Compatibility:
All changes are backward compatible. The new `skill_targeting_ratio` config field has a default value (0.5) matching the previous hardcoded behavior.
