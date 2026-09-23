# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

IRT-GRPO enhances Group Relative Policy Optimization (GRPO) for LLM training with Item Response Theory (IRT) — psychometric models from educational testing. It provides four toggleable mechanisms: IRT-enhanced baselines, M2 discrimination weighting (bare |a_i|, spec §4.6), adaptive curriculum sampling, and MIRT skill targeting.

## Coding Principles

This is research code for paper experiments. It does not need enterprise
ceremony, but it must be correct, stable for long single-machine and DDP runs,
and readable enough for the next experimenter to understand quickly.

Prefer refinement over accretion:
- Restate vague bugs as concrete config/path/failure claims before acting.
- Explore callers and callees before planning; fix the invariant that actually
  failed.
- Remove or relocate fragile logic when that is the real fix. Do not add guards
  for scenarios already ruled out by upstream contracts.
- Keep changes scoped. Flag orthogonal issues instead of folding them into the
  current pass without a reason.

Abstractions must earn their place:
- Prefer direct calls, explicit arguments, and small pure helpers over wrapper
  objects, registries, optional paths, or dynamic dispatch.
- Add a seam only when there is real variation. One concrete adapter is usually
  premature.
- Before extracting a helper or module, ask whether deleting it would remove
  complexity or merely redistribute it across callers.

Make ownership and data flow obvious:
- Find the owner of a state mutation, validation, cache, metric, or checkpoint
  field before changing it.
- Use one writer for a side effect; do not arbitrate by checking whether another
  path already wrote.
- Persist named state verbatim instead of re-inferring it from field presence or
  counts on load.

For numerical and distributed code:
- Cast operands before precision-sensitive arithmetic.
- Reduce distributed sums and counts, not pre-averaged means.
- Never guard collectives with rank-local conditions.
- Treat hot-path allocations, CPU/GPU syncs, and extra collectives as experiment
  risks, not just performance details.

After editing, review from the perspective of a skeptical ML engineer. Check the
failure modes that matter here: wrong shapes, NaNs, dtype mismatches, checkpoint
resume, DDP rank divergence, off-by-one indexing, and unintended numerical
changes.

## Commands

```bash
# Install
pip install -r requirements.txt

# Training (single GPU)
python scripts/train.py --config configs/default.yaml

# Training (multi-GPU)
torchrun --nproc_per_node=4 scripts/train.py --config configs/default.yaml

# Resume training
python scripts/train.py --config configs/default.yaml --resume outputs/checkpoint-100

# IRT calibration pipeline
python scripts/build_response_matrix.py --input samples_*.jsonl --output response_matrix.npz
python scripts/fit_irt.py --input response_matrix.npz --output-dir calibration/ --model-type 2pl

# Tests
pytest misc/tests/
pytest misc/tests/unit/test_models.py  # single test file
```

## Architecture

**Three-phase workflow:**
1. **Offline Calibration**: lm-eval → `build_response_matrix.py` → `fit_irt.py` → `irt_model.pt`
2. **Setup**: Load IRT checkpoint → create `IRTGRPOTrainer` → wire with TRL's GRPOTrainer
3. **Training**: GRPO loop with IRT-enhanced rewards, curriculum, and callbacks

**Core modules in `irt_grpo/`:**
- `trainer.py` — TRL integration via `IRTRewardWrapper` (modifies advantages) and `IRTGRPOTrainer`
- `irt_models.py` — IRT model implementations (2PL, MIRT)
- `estimation.py` — Online ability estimation (variational inference, MAP) + `ResponseBuffer`
- `curriculum.py` — Adaptive item samplers: M3 slope c_i=|a_i|·p̂(1-p̂) for the general path, per-dim Fisher for skill targeting
- `callbacks.py` — Training hooks for periodic IRT state updates
- `config.py` — Dataclass-based config (`IRTConfig`) with validation
- `calibration.py` — Offline EM-based IRT calibration
- `weighting.py` — M2 discrimination weighting (spec §4.6) + Fisher-info aggregates
- `embeddings.py` — Embedding-based item parameter prediction for large item banks
- `checkpointing.py` — Full state save/resume (IRT model, estimator, buffer)
- `rewards.py` — Math reward function (answer extraction and verification)
- `ddp.py` — **Sole distributed surface** (rank/world-size, barriers, gather/reduce/broadcast primitives). All collectives route through it. **The DDP contract (timeline, rank gating, invariants INV-1..9) is documented in `docs/ddp_contract.md` — read it before touching any collective or rank-gated branch.**

**Entry points in `scripts/`:**
- `train.py` — Main training script with DDP support and config merging
- `fit_irt.py` — Offline IRT calibration
- `build_response_matrix.py` — Convert lm-eval outputs to response matrices
- `eval.py` — Evaluation

## Key Design Patterns

- **Config-driven**: All IRT mechanisms toggled via `IRTConfig` fields (`use_irt_baseline`, `use_discrimination_weighting`, `use_curriculum`, `use_skill_targeting`). YAML configs with CLI overrides.
- **Callback-based updates**: IRT state (ability estimates, response buffer) updated via `TrainerCallback` hooks, not in the main loop.
- **String-based dispatch**: Model types selected by string (`"2pl"`, `"mirt"`) for serialization compatibility.
- **TRL wrapping**: Requires `scale_rewards="none"` in TRL's GRPOTrainer; IRT mechanisms modify advantages post-computation.

## Four IRT Mechanisms

1. **IRT Baseline (M1)**: `advantage = reward - b_i`, baseline `b_i = α_i·r̄_i^(−j) + (1−α_i)·p̂_i` (LOO empirical mean blended with the IRT prediction) using a **per-item, variance-optimal** weight `α_i = τ²_i / (τ²_i + p̂_i(1−p̂_i)/(G−1))` (default fresh α≈0.25, not a fixed 0.5)
2. **Discrimination Weighting (M2, spec §4.6)**: Row weight `ã_i = clip_{5–95%}(|a_i|) / mean_batch[clip_{5–95%}(|a_i|)]` — bare item discrimination, not Fisher info; the p(1-p) factor lives in M3 curriculum and the M4 Laplace preconditioner.
3. **Curriculum Sampling**: `P(item) ∝ softmax(fisher_info / temperature)` with exploration and IPW correction
4. **Skill Targeting** (MIRT only): Oversamples items testing weak skill dimensions

## Configuration

Configs are YAML-based with sections: `model:`, `data:`, `irt:`, `grpo:`, `training:`. Multiple configs merge (`--config a.yaml --config b.yaml`). Ablation configs in `configs/numinamath/` provide systematic experiment variants on the filtered NuminaMath bank (`base`, `vanilla`, `irt_surprise`, `irt_surprise_entropy`, `irt_mirt_entropy`).

## Coding Protocol

Any substantive change to `irt_grpo/` or `scripts/` follows `docs/coding_protocol/coding_protocol.md`. Apply it proportionally: tiny local fixes do not need ceremony, but nontrivial behavior changes, refactors, public API/config changes, distributed logic, checkpoint/resume changes, or numerical semantics changes need the full protocol. It covers exploration → planning (10 + 1 sections, 1–11) → Codex design consult → implementation → Codex code review → tests, plus gating, anti-patterns, principled-solution defaults, and architectural vocabulary. Companion artifacts in the same folder:

- `docs/coding_protocol/exemplars/` — four well-formed past plans illustrating the template.

Restate the question in fully concrete terms, making every implicit detail explicit. Then answer, invoke thinking.
