# minilab: guideline distillation report

Evidence report on the minilab repository (docs and code). Paths are relative to that repository.

**Repo snapshot.** About 27k tracked lines plus a large untracked layer: `tests/`, `CLAUDE.md`, `docs/`, 13 `scripts/summarize_*`/`evaluate_*` research scripts, and `.workflow/` with 12 "principled audit" runs and one RLVR research expansion (P0–P19). The core is `minilab/online_rl.py` (2906 lines, 22 registered RL trainers), `minilab/trainer.py` (870), `minilab/models/gpt.py` (1468), and `scripts/grpo.py` (810 lines of module-level CLI code). `tests/test_training_invariants.py` is 5646 lines with 202 tests. There are 43 commits.

## 1. Principles stated in the docs, distilled

Tags: [C] coding, [A] agent behaviour, [R] research process.

**From `docs/agent_principles.md` (repo-agnostic):**
- [C] **Refine, don't accrete.** Delete, relocate or narrow an invariant before adding a guard. Skip guards for cases that can't happen, compatibility layers with no evidence behind them, and one-adapter seams. Apply the "deletion test" to every helper.
- [A] **Explore before planning.** Read the callers and callees, walk one failing path end to end, and state the exact input/config/step that triggers the problem. Reject vague claims ("resume is broken") in favour of concrete ones.
- [A] **Refactor only under pressure**: a demonstrated invariant failure or a clear subsystem boundary. Scope the refactor to that invariant. Record out-of-scope ideas as deferred.
- [A] **Plans** name the problem, the invariant, the shape, compatibility, verification and deferrals. Acceptance criteria are behaviours, not "add helper X" or "tests pass". Audit findings get KEEP/SKIP/SUBSUMED dispositions. Classify review findings as REAL BUG, HYPOTHETICAL, ALREADY GUARANTEED, OVER-ENGINEERED or OUT OF SCOPE before editing.
- [C] **Ownership.** Each invariant has one owner and each side effect one writer. Setters store one thing. Persist named state verbatim; never re-derive it on load. Mutations that can fail midway must be transactional.
- [C] **State.** Name state machines as enums instead of cooperating booleans. Gate every side channel. Collapse redundant guards. Lift common operations out of branches.
- [C] **Boundaries.** Keep imports at module scope. Validate untrusted input once, at entry, then trust it downstream. Give each input one parser. Be sceptical of canonicalisation layers.
- [C/R] **Metrics.** Define each quantity (local/global, pre/post-sync, window). Scheduler state advances only on executed transitions. Merge sentinels monotonically. Experiment inputs fail closed.
- [C] **Numerics and distributed.** Cast before arithmetic. Reduce sums and counts, not means. No rank-local gating of collectives. Hash the full config rather than a curated field list. Host syncs (`.item()`) and per-step allocations are correctness risks at scale.
- [C] **Emit one complete, stable result schema** at every measurement step, including the final one.
- [A] **Review gate.** Review the whole diff structurally (representation, source of truth, ownership, execution, surface area, experiment contract) before any broad verification. If reviews produce serial local patches, return to design. Three failed gates means stop.
- [C/A] **Testing.** Inject the failure at the exact line the fix protects. Update wrong tests; never weaken tests to pass. No regex-based completeness tests.
- [C] **Comments.** Words like "safe" or "robust" must name the invariant that makes them true. Document intentional behaviour changes.
- [A] **Handoff.** Record the invariant, skipped items with reasons, verification run and remaining risks. "Pre-existing" is not a dismissal.

**From `CLAUDE.md` (repo-specific but generalisable):**
- [C] Validate public config and CLI inputs early.
- [C] Reject flags that would be silently ignored, **at the config layer** as well as the CLI.
- [C] Preserve checkpoint model-type, tokenizer-signature and run-signature validation.
- [C] Derive legacy/compat defaults from the owning dataclass field; no parallel literal tables.
- [C] Keep accumulation state bounded, device-resident and in registered buffers.
- [C] Re-cast fixed-dtype optimizer state after `load_state_dict`.
- [C] Validate cross-layer coupling against every block-skipping path.
- [C] Training-signal recording follows grad mode, not `module.training`, because RL optimizes through grad-enabled eval-mode forwards.

**From `post_training_transfer_lab.md`, `research_questions.md` and `research/README.md`:**
- [R] Never read reward alone. Always report reward spread, all-zero and all-equal group rates, advantage scale, ratio/KL/clip, latency, age, peak VRAM, and a failure gallery.
- [R] Use at least 3 seeds, or label the run exploratory. One-step runs are plumbing checks.
- [R] Test efficacy against a **learning-rate-zero control** branched from the same checkpoint, with identical held-out indices and eval seed. Report per-seed paired effects with a CI. Declare the minimum effect and preservation criteria **before** training.
- [R] Nothing enters the README without the command, seed policy, hardware, metrics JSONL and gallery saved alongside it.
- [R] Retire prompt blocks after use; extra seeds in later studies don't add to earlier sample sizes.
- [R] `all_zero_group_rate = 1` is a stop condition. Fix reachability upstream (SFT), not through RL hyperparameters.
- [R] "Systems work is part of the estimator." Memory layout, resume logic and evaluator semantics (EOS handling, exact operands) define the measured quantity.

## 2. How the code measures up

### Strong: the aspirations are actually implemented

- **Fail-closed checkpoint identity.**
  - `base.py:140-157` writes `model_type.txt` and refuses cross-family loads.
  - `trainer.py:201-217` builds a `run_signature` hash from tokenizer, dataset and seq_len; `trainer.py:319-352` validates it together with the critical config fields before optimizer state is loaded.
  - Decaying LR schedules can't be extended on resume (`trainer.py:549-556`).
- **Faithful resume.**
  - A dedicated `loader_generator` is snapshotted at the epoch start, and rollover happens eagerly, so a save exactly on an epoch boundary doesn't replay the finished epoch (`trainer.py:277-296`, `705-719`).
  - All RNGs are saved (`815-832`).
  - Git history shows why: commit a6ee84a fixed an LR off-by-one ("first optimizer step now uses intended warmup LR instead of zero") and replaced a `deepcopy` reference model that "silently drifts on resume" with a persisted `ref_path.txt` (`alignment_common.py:24-57`).
- **Non-finite steps are errors, not skips.**
  - `clip_grad_norm_(..., error_if_nonfinite=True)` is used.
  - An AMP-skipped step raises instead of silently advancing step accounting (`trainer.py:726-744`).
  - `run_metrics.json` is written with `status: failed` on exceptions (`693-703`).
- **Reference policy is loaded from a validated path, never an in-memory object.** Its tokenizer signature and `reference_config()` must match the policy (`alignment_common.py:60-92`).
- **Config-layer rejection of irrelevant knobs.**
  - Each RL config forbids the inherited knobs it doesn't use, for example `require(self.grpo_clip_ratio == GRPOTrainConfig.grpo_clip_ratio, "DAPO uses dapo_clip_ratio_low/high...")` (`online_rl.py:292-311`).
  - `GPTConfig._reject_unused_variant_knobs` uses `require_default_unless` (`gpt.py:399+`).
- **`require()` raises ValueError instead of using `assert`.** A test (`test_runtime_checks_survive_optimized_python`) runs `python -O` to prove the checks survive.
- **RL-specific invariants that are easy to get wrong are handled correctly:**
  - Rollouts sample from the full softmax (`top_k=0, top_p=1.0, repetition_penalty=1.0`, `online_rl.py:487-493`). The reason is in a comment: "GRPO ratios below are full-softmax token ratios, so the behavior policy must not apply top-k/top-p/repetition filters" (`1225`). A test covers it.
  - Scoring uses the **same cropped context as generation** (`alignment_common.py:181-216`, "Token log-probs under the same cropped context contract used by generate()").
  - Policy updates run in eval mode so the first inner epoch's ratio is exactly 1 (`test_grpo_policy_forwards_use_eval_mode_for_ratio_consistency`).
  - Zero-variance groups get exactly zero advantage, with no ε fudge (`alignment_common.py:175-178`).
  - Log-ratios are clamped to ±20 before `exp`.
  - A dropped degenerate group leaves the DAPO resample loop raising after `max_resample` attempts (`online_rl.py:2780-2784`).
- **Aggregation is an explicit, named choice.**
  - GRPO uses a per-response mean (`_masked_response_mean`).
  - Dr.GRPO uses a fixed generation-budget denominator applied to both the policy and KL terms (`online_rl.py:1354-1412`).
  - DAPO uses a token-level mean.
  - Agentic trajectories expose `agentic_loss_normalizer` / `agentic_advantage_estimator` as factorial arms.
  - Tests pin each one (`test_drgrpo_policy_loss_uses_fixed_generation_budget_not_response_length`).
- **Tokenizer owns the chat format.** `HFTokenizer.encode_supervised` templates the full conversation and requires `full_ids[:len(prompt_ids)] == prompt_ids` (`tokenizers/hf.py:107-119`). This guarantees SFT targets match what generation sees.
- **Versioned diagnostics.**
  - Metrics carry `SCHEMA = "minilab.online_rl.v1"`, `all_zero_group_rate`, `mixed_group_rate`, latencies, trajectory age and policy/rollout version (`rl_diagnostics.py:11, 67-86, 165-185`).
  - `reward_gate.py` exits non-zero unless the metric clears the threshold.
- **Research process.** `research/README.md` uses LR-0 paired controls, predeclared gates, retired prompt blocks and explicit estimands. It records "online verifier reward was not a valid proxy for held-out efficacy" (learned minus control was +5 to +12.5 pp online but −4.2 pp held-out). The P10 and P11 gates stopped RL runs.
- **Deliberate scope contraction.** Commit 2c78fbc deleted 7,087 lines (diffusion, Mamba, xLSTM, Hymba, etc.) to "focus minilab on GPT workflows".

### Weak: gaps between what the principles say and what the code does

1. **Curated resume-critical field lists**, which `agent_principles` itself calls an anti-pattern ("prefer hashing a complete config dict over curated field lists").
   - `_RESUME_CRITICAL_CONFIG_FIELDS` (`trainer.py:187-194`) plus per-trainer `_extra_critical_fields`.
   - RLOO, GSPO and DAPO *replace* the tuple rather than extend it (`online_rl.py:2604, 2656, 2711`).
   - Every new knob is one missed edit away from a silent resume drift.
2. **Tokenizer "signature" hashes a pointer, not content.** `tokenizer_signature` hashes `_get_state()` (`trainer.py:201-203`), and for HF that is `{type, path, vocab_size}` (`hf.py:163-171`). An edited chat template or merges file at the same path passes validation.
3. **Default and dispatch tables are duplicated between CLI and config**, against CLAUDE.md's "never maintain a parallel table of literals".
   - `scripts/grpo.py` re-states defaults: `clip_ratio_default = 4e-4 if args.algorithm == "gspo" else 0.2` (389), the `inner_epochs` map (370), and the KL-by-algorithm sets.
   - Roughly 100 lines of "X only applies to Y" checks (290-360) duplicate what `__post_init__` already enforces.
   - "Uses a reference model" has two sources of truth: `ONLINE_RL_REFERENCE_ALGORITHMS` (`online_rl.py:60`) and the per-class `_uses_reference_model` attributes.
4. **Source-text tests instead of behaviour tests.** The scripts are module-level code and can't be imported, so tests assert on source strings. `test_grpo_script_keeps_dapo_clip_knobs_explicit` (`tests/test_training_invariants.py:1903`) asserts that `'clip_ratio_default = 4e-4 if args.algorithm == "gspo" else 0.2' in source`, as does `test_readme_uses_canonical_preference_entrypoint`. These are change detectors and contradict "no regex-based tests" and "acceptance criteria are behaviours".
5. **Inheritance used for reuse, then bypassed.**
   - `DAPOTrainer` subclasses GRPO but calls `Trainer.__init__` directly and copies attributes by hand (`online_rl.py:2722-2739`).
   - It also calls `Trainer.save_checkpoint(self)` to skip the mixin ("Bypass ReferenceCheckpointMixin", 2741-2744); `GRPOTrainer.save_checkpoint` does the same at 1184-1188.
   - `AgenticTurnTrainer` inherits GRPO but passes `reward_fn=None`.
   - The GRPO, Dr.GRPO, GSPO and DAPO `_policy_loss` bodies are near-copies of one K-loop that differ only in the ratio and aggregation lines.
   - `AgenticTrajectoryTrainer` defines the same objective twice: `_policy_loss` and `_backward_policy_loss` (2060-2081). The second exists because retaining 12 graphs OOMed the L4, per research/README "Systems details".
6. **Record types are duplicated or overloaded.**
   - Five rollout dataclasses each repeat the same ~11 bookkeeping fields (latencies, age, queue_depth, drop_reason, …) (`online_rl.py:341-475`).
   - RLOO reuses a field with different semantics: `replace(rollout, old_token_logps=old_seq_logps, ...)` (2629) puts per-sequence values into a per-token field.
   - `_policy_segments` is a getter that also writes `_last_policy_metrics` (2025).
7. **Multi-epoch reuse without a trust region.** The DG family (`dg`, `kondo`, `*_dg`) and `group_pg` optimize `-(seq_logp * weight.detach())` with no importance ratio or clip. They still default to 4 inner epochs (`scripts/grpo.py:370`; `SequenceDGTrainConfig` doesn't forbid it). RLOO, GRPO-lite and agentic are forced to 1 (`online_rl.py:141-150, 316-321`), so the "no ratio ⇒ one on-policy update" invariant is applied inconsistently.
8. **Replay state isn't persisted.** `ReplayDGTrainer._replay` (`online_rl.py:2555-2583`) lives only in memory, so resuming `replay_dg`/`fresh_dg` silently resets the staleness queue. That contradicts "persist named state" and "faithful resume".
9. **Eval sets aren't disjoint by construction.** For the toy tasks, train and "held-out" come from the same deterministic generator starting at index 0: `make_format_answer_dataset(tok, seq_len, count=...)` for both, only 17 distinct prompts, and 4 templates for code repair (`verifier_toys.py:220-289`). The final block is still labelled "held-out {task} test" (`scripts/grpo.py:741+`). Reasoning Gym (distinct seeds, `require(eval_seed != train_seed)`) and agentic tasks (`start=agentic_start + args.max_examples`) do this correctly.
10. **The end-of-run eval in `grpo.py` only prints.** No JSON record is written, despite "emit one complete result schema". The research lane had to add separate `evaluate_*` scripts that do write JSON.
11. **Hot-path host syncs.**
    - `loss.item()` on every micro-batch (`trainer.py:771`; `alignment_common.py:241`).
    - `int(prompt_lens[b].item())` inside the rollout loops.
    - Generation runs sequentially per prompt per sample, K·B calls at batch size 1 (`online_rl.py:1219-1234`).
    - Several `.item()` metrics per update.

    These are acceptable at laptop scale but conflict with the doc's own hot-path rule.
12. **Means of means, and silent truncation.**
    - `Trainer.evaluate` averages per-batch means while `drop_last=False` (`trainer.py:804-813`).
    - `SFTDataset(allow_truncation=True)` is the default and silently cuts the prompt end (`data.py:46-60`). Only `structured_output` opts into `False`.
13. **Duck typing where an explicit contract exists.** `hasattr(tokenizer, "encode_agentic_followup")` (`online_rl.py:1490, 1780`), even though `BaseTokenizer` defines that method. Smaller residuals: redundant `clamp_min(1.0)` right after `_safe_sequence_scores` already required >0 tokens (1691), and inconsistent zero-std thresholds (`std > 0` vs `1e-6`, `alignment_common.py:178` vs `online_rl.py:824`).
14. **Research analysis code is copy-pasted.** `T_CRITICAL_95_DF2 = 4.3026527299` appears in 5 scripts. `summarize_paired_efficacy.py:30-36` hard-codes exactly 3 seeds, so the 5-seed studies needed new 400–600-line summarizers (13 `summarize_*` scripts). A shared `research_analysis.py` was added late.
15. **Flat config for a sum of variants.** `GPTConfig` has about 60 fields, each variant knob guarded by `require_default_unless(value, default, condition, msg)`. The guards work, but they are exactly the "repeated optional/default checks ⇒ missing sum type" smell the review gate names. They also can't tell "explicitly passed the default" from "not passed".

## 3. Candidate guidelines

### General
1. **Declare once, derive everywhere.** Each default, each allowed-knob set per variant, and each algorithm property (uses reference, on-policy only) lives on the owning config/class. The CLI builds its flags, defaults and "only applies to" checks from it.
   - Why: parallel tables drift.
   - Evidence: `scripts/grpo.py:290-389` vs `online_rl.py` configs; `ONLINE_RL_REFERENCE_ALGORITHMS` vs `_uses_reference_model`. Observed violation; CLAUDE.md states the rule.
2. **Model variants as sum types, not flat products.** Per-variant sub-configs or tagged unions make an irrelevant knob unrepresentable, instead of guarding each one with `== default`.
   - Evidence: `GPTConfig` with `require_default_unless` (`gpt.py:399+`); the RL configs inherit GRPO knobs and then forbid them. Aspirational in the principles, violated in the code.
3. **Compose shared mechanics; don't inherit and bypass.** If a subclass calls a grandparent's `__init__`/`save_checkpoint` or passes `None` for a required collaborator, extract the shared piece (rollout sampler, loss aggregator) and compose it.
   - Evidence: `online_rl.py:1184-1188, 2722-2744`, and the four copies of the K-loop.
4. **Scripts are thin `main(argv)` wrappers over importable functions**, so CLI behaviour is tested by calling it rather than grepping source.
   - Evidence: the source-string asserts in `test_training_invariants.py:1903+`, forced by module-level `scripts/grpo.py`.
5. **Fingerprint content, not pointers.** Identity hashes cover the bytes that determine behaviour (tokenizer files and chat template, full resolved config), not a path or a curated field list.
   - Evidence: `hf.py:163-171`; `trainer.py:187-194`. The code violates this; the doc states it.
6. **One definition per objective and per record type.** Streaming backward and scalar-loss paths call the same term function. Shared bookkeeping is one embedded dataclass. Never reuse a field with a new meaning.
   - Evidence: `online_rl.py:2060-2081`, `341-475`, `2629`.
7. **Keep the parts that already work:** `require()` rather than `assert` (tested under `-O`); config-layer rejection of no-op flags; validated-once boundaries; module-scope imports, with optional extras imported only at their boundary and commented as such (`trainer.py:396-402`).

### LLM training
1. **Checkpoint = weights + model family + full config + tokenizer content hash + run signature + all RNG/loader state.** Validate all of it before loading optimizer state. Refuse to extend a decaying schedule on resume.
   - Evidence: `base.py:134-161`, `trainer.py:319-394`. This is observed practice and should stay.
2. **A resume is correct only if the next batch is the one the uninterrupted run would have used.** Snapshot the loader RNG at the epoch start, roll over eagerly, and fast-forward. Every stateful buffer (replay queues, router biases, EMA) goes in the checkpoint.
   - Evidence: `trainer.py:705-719` (done); `_replay` (not done).
3. **Non-finite gradients and AMP-skipped steps raise.** They never silently skip, and step/scheduler accounting advances only on executed updates.
   - Evidence: `trainer.py:726-744`, commit a6ee84a.
4. **The tokenizer owns chat serialization.** SFT targets are the suffix of the full templated conversation, with the prompt-prefix identity asserted. The same encoder is used for generation, SFT and multi-turn continuation.
   - Evidence: `hf.py:98-140`.
5. **Truncation and eval-split overlap fail closed by default.** Opt into truncation explicitly. Build held-out sets disjoint by construction (distinct seed or offset), and check that.
   - Evidence: `data.py:46` defaults to truncation; `verifier_toys` + `grpo.py` "held-out" overlap; the reasoning_gym and agentic splits are done correctly.
6. **Aggregate by sums and counts.** Token- or sequence-weighted losses and eval metrics must be deliberate: never a mean of batch means with a ragged final batch or grad-accum micro-batches.
   - Evidence: `trainer.py:769, 804-813`.
7. **Record the real cost.** Write `run_metrics.json` with peak allocated/reserved memory, duration and status (including failed runs) next to every checkpoint.
   - Evidence: `trainer.py:585-703`.

### RL training
1. **The behaviour policy must match the scored policy.** Sample with no top-k/top-p/repetition filters (or score under the same filters and temperature). Score with the same context cropping as generation. Run updates in eval mode, dropout off, so ratio = 1 at the first inner step. Test each of these.
   - Evidence: `online_rl.py:478-503, 1225`; `alignment_common.py:181-216`; the eval-mode test.
2. **Reusing a rollout requires a trust region.** Multiple inner epochs are allowed only when the loss contains an importance ratio with clip or KL, or fits a fixed target distribution (TPO). Plain REINFORCE-style objectives are forced to `inner_epochs=1` at the config layer.
   - Evidence: enforced for RLOO, GRPO-lite and agentic; not for DG and GroupPG (`scripts/grpo.py:370`).
3. **Normalization is part of the algorithm's identity.** Advantage estimator (standardized, centered, leave-one-out) and loss denominator (response length, fixed budget, token mean) are explicit named choices applied consistently to the policy *and* KL terms, with closed-form tests.
   - Evidence: Dr.GRPO (`online_rl.py:1354-1412`), `agentic_loss_normalizer`.
4. **Zero-variance groups carry zero signal. Measure and gate on it.** Use an exact zero advantage (no ε). Log `all_zero_group_rate`, `mixed_group_rate` and `all_equal_group_rate`. Stop or resample when groups are degenerate, and fail closed when resampling is exhausted.
   - Evidence: `alignment_common.py:175-178`, `rl_diagnostics.py:67-86`, DAPO `2749-2784`, `reward_gate.py`.
5. **Load the frozen reference from a validated path, never a copy of the live model.** Bind it to the checkpoint for resume, and check its tokenizer and config against the policy.
   - Evidence: `alignment_common.py:13-92`, commit a6ee84a.
6. **Rewards are strict and decomposed.** Return `{"reward": …, components…}` with matching shapes. Log each component plus the hidden/held-out checks next to any proxy reward. Treat verifier semantics (EOS handling, exact operands) as part of the estimator.
   - Evidence: `rl_diagnostics.py:22-63`; the verifier_hacking lane; the post_training_transfer_lab calculator exact-operand rule.
7. **Every RL step emits one versioned JSONL record** with reward mean/spread, advantage scale, ratio/clip/KL, lengths, latencies, trajectory age and policy/rollout version. Emit sampled trajectories too, and batch the host syncs.
   - Evidence: `rl_diagnostics.py`; the per-row `.item()` calls are the counterexample.
8. **Multi-stage objectives backward per stage** to bound memory, through the same term function used for the scalar loss.
   - Evidence: the research/README OOM of 12 retained graphs on 21.6 GB, fixed to 4.5 GB.

### Research-experiment hygiene
1. **Efficacy = learned minus LR-0 control**, branched from the same checkpoint with the same seeds, prompts, steps, save/reload path and evaluator. Report per-seed paired effects and a CI. Never use pre/post or the training-reward slope.
   - Evidence: `research/README.md:180-200`; online and held-out effects had opposite signs.
2. **Predeclare gates before training** (minimum effect, preservation/non-inferiority margin, decision rule), and obey them when they reject.
   - Evidence: the `.workflow` P10, P11 and P16 gate rejections.
3. **Fresh data per study.** Retire prompt blocks, and don't pool seeds across studies retroactively.
4. **Every promoted claim has its command, seeds, hardware, metrics JSONL, eval JSON and failure gallery saved.** One-step runs are labelled plumbing.
5. **Check reachability before optimizing.** If groups are all zero, fix upstream (SFT or state coverage) instead of tuning RL.
6. **One shared, parameterized stats/analysis module** (t-intervals for any n, paired effects, manifest schema), not per-study copies with hard-coded df and seed counts.
   - Evidence: 5 copies of `T_CRITICAL_95_DF2`; `summarize_paired_efficacy.py:30-36`.
7. **Manifests carry provenance.** The analysis input is a versioned manifest listing checkpoints, `run_meta` paths and signatures per arm/seed. The summarizer checks that signatures match and that seeds are distinct.
   - Evidence: `summarize_paired_efficacy.py:40-120`, which is good.

## 4. Project-specific: do not generalize
- "GPT is the only architecture; variation is expressed as components". This is a portfolio/scope decision, as is the 8 GB laptop / single-GPU default ("no vLLM/Ray/FSDP").
- The 22-algorithm zoo in one module (the DG/Kondo/ASPO/R2VPO/VPO/TPO variants from `rl-experiments`), and names like "Delightful PG" and TPO "skill".
- Qwen3 details: `enable_thinking=False`, Q/V-only LoRA, and the HF 4.x/5.x `BatchEncoding` shim.
- Calculator-task rules: exact operand pairs, `</tool_call>`/`</answer>` stop strings, and two- or three-stage credit.
- Muon, soft-Muon p=0.4, KL-Shampoo, QK-clip and sparse-index sharing conventions in CLAUDE.md. The underlying lesson (state in buffers, re-cast optimizer dtypes, check block-skipping paths) generalizes; the specifics don't.
- Specific numbers: `gpt-10m/25m/60m` presets, seeds 17/42/73/101/137, the −5 pp non-inferiority margin, t df=2.
- Aim as the logging backend; `.env` kept opaque; the `.workflow/` packet/audit orchestration format.
- The strict "no inline imports" rule is relaxed in this repo for optional extras (aim, transformers, datasets) at their boundary. That exception is reasonable and could be generalized as "optional-dependency imports live at the single boundary that needs them".

**Meta-observation.** The biggest gaps between observed and aspirational all come from the same structural choice: flat configs, a monolithic `scripts/grpo.py`, and inheritance-based trainer variants. Twelve audit passes hardened the guards around that structure but didn't change it, which is the doc's own "serial local patches → return to design" warning in practice.
