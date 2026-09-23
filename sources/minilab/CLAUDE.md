# CLAUDE.md

Minilab is a focused GPT training and post-training library.

## Scope

Keep GPT as the only full language-model architecture. New research ideas should normally be implemented as reusable GPT components, training objectives, evaluation tools, or post-training algorithms.

## Commands

```bash
python -m pytest -q
python -m compileall -q minilab scripts
python scripts/pretrain_lm.py --help
python scripts/sft.py --help
python scripts/preference.py --help
python scripts/grpo.py --help
```

## Conventions

- Validate public configuration and CLI inputs early with `minilab.checks.require`.
- Preserve checkpoint model type, tokenizer signature, and run signature validation.
- Reject supplied flags that would otherwise be silently ignored — at the config layer, not only the CLI, so programmatic constructors get the same guarantee.
- Keep research variants explicit and test their invariants.
- Do not commit checkpoints, caches, or generated training artifacts.
- Derive legacy-resume and compat defaults from the owning dataclass field; never maintain a parallel table of literals.
- Keep training-time accumulation state bounded, device-resident, and in registered buffers so it survives state_dict round trips.
- Optimizer state kept in a fixed dtype must be re-cast after `load_state_dict`; torch casts floating-point state to each param's dtype.
- When adding cross-layer coupling (shared indices, stream state), validate it against every block-skipping path: LayerSkip dropout, MTP, gradient checkpointing, early exit, and cached decode.
- Apply constant scale factors at the construction site instead of threading a parameter whose only job is scaling a constant.
- Training-signal recording (router statistics, QK-clip) follows gradient mode, not module training mode: RL trainers optimize through grad-enabled eval-mode forwards.
