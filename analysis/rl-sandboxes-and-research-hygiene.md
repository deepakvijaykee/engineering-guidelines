# RL sandboxes and research hygiene: candidate guidelines

Sources: A = the rl-experiments repository, B = reinforce-plus-self-hints, C = one-layer-deeper. "OBSERVED" means a failure that actually happened (a fix commit, a retraction, an outcome doc, or a defect found in the current code). "ASPIRATIONAL" means a stated principle without a recorded failure behind it.

## 1. Candidate guidelines

### 1a. General coding

**G1. Validate the whole config at entry, including cross-field *validity regimes*, and reject arms whose name would lie.**
- Why: a method run outside its regime still produces a number, but the number no longer estimates what the name claims, and nothing in the output shows it.
- Evidence: A `rl_sandbox/train.py` `_validate_method_regime` (MaxRL needs binary rewards and groups; LogGrowth needs one-step bandits; TPOFullAction needs delay=0 and inner_epochs=1). `rl_sandbox/analysis/implementation_scope.md` separates a "scope note" from a "validity regime". OBSERVED: commit 3d7574f "reject replay capacities that cannot expose stale batches" (`replay_capacity must be > delay`), and commit bc150c9 "Remove unfaithful DAPO implementation (one-shot sampling, not dynamic resampling)".
- Confidence: high.

**G2. Use explicit `raise`, never `assert`, for contract checks.**
- Why: `python -O` strips asserts, so the checks disappear exactly in "optimized" runs.
- Evidence: OBSERVED in A, commit 879294c: "Replace assert-based checks with explicit errors in loss/config paths". Every `assert batch.group_ids is not None` became a `ValueError`.
- Confidence: high.

**G3. Give each hyperparameter to exactly one consumer. Don't route one CLI field into semantically different parameters.**
- Why: silent defaults drift.
- Evidence: OBSERVED, a latent defect in the current code of A. `rl_sandbox/train.py:497` has `'R2VPO': lambda c: L.R2VPOLoss(baseline=c.baseline, lam=c.eta)`. `Config.eta` defaults to 1.0, but `R2VPOLoss(lam=0.04)` is the class default. `PMDMean` also reuses `eta` as `tau`. None of the R2VPO sweep commands in `analysis/sweep_manifest.md` (lines 37 and 84) pass `--eta`, so the published R2VPO numbers used λ=1.0, which is 25× the class default, and nothing records this.
- Confidence: high.

**G4. Keep method math in small, model-free modules that enforce invariants in constructors, and reuse them unchanged across projects.**
- Why: one audited place for the objective, so trainers can't fork it.
- Evidence: `rlm_grpo/grpo.py` says "This module is intentionally model-free. The trainer owns tokenization, generation, and backprop; these helpers own the method invariants." `RLMTrainingSegment.__post_init__` checks `len(completion_ids) == len(old_logprobs)` and `segment_weight > 0`. `compaction_sandbox/grpo.py` imports `grpo_segment_losses` from `rlm_grpo` "unchanged".
- Confidence: high (ASPIRATIONAL, but well executed).

**G5. When a method changes the batch contract, give it its own package instead of adding optional fields to a shared `Batch`.**
- Why: optional fields hide which invariants a run depends on.
- Evidence: A `README.md` §"What is in here"; `vpo_sandbox/README.md` ("expressing them as optional fields on that contract would leave the reader unable to see which invariants a VPO run depends on"); `pedagogy_sandbox/README.md`.
- Confidence: medium-high (a design stance).

**G6. Fail loudly on external-dependency failure. Never substitute a default score.**
- Why: a judge outage that returns 0 is indistinguishable from bad rollouts and silently poisons advantages.
- Evidence: `rlm_grpo/rewards.py:348` has `raise RuntimeError("judge reward failed after retries")`. A runs raise when the evidence spec is malformed.
- Confidence: high (ASPIRATIONAL).

**G7. Enforce anti-leakage and budget rules mechanically and test them.**
- Evidence: C `benchmark/runner.py:85` `_deny_dataset_file_access` (an audit hook), with tests in `tests/test_runner_budget.py`: `test_dataset_files_cannot_be_reopened_after_preload`, `test_submission_import_time_is_charged_before_model_construction`, and `test_evaluation_fails_when_its_separate_budget_is_exhausted`. The evaluator owns seeds, backward, clipping and data order (README Rules 4 and 14).
- Confidence: high.

**G8. Persist results incrementally and alongside their config.**
- Evidence: A `run_config` writes the CSV "after each seed so completed work survives crashes". `rlm_grpo/trainer.py save()` dumps `rlm_grpo_config.json` next to the weights. OBSERVED counterexamples: in C's `GOAL_COMPUTE_SEPARATION_OUTCOME` "the interrupted process did not reach its optional result-file write"; in C's 8-slot outcome, the ledger had to be hand-corrected after a PTY kill.
- Confidence: high.

### 1b. LLM-training code

**L1. Compute log-probs with `F.log_softmax` on fp32 logits. Never use `log(softmax)`.**
- Evidence: OBSERVED in A, commit 583da98: "replace torch.log(softmax(...)) with F.log_softmax … Prevents NaN from 0 * -inf in the KL expectation on large vocabularies". The rlm trainer uses `logits.float()` before `log_softmax`.
- Confidence: high.

**L2. Make the learner forward pass numerically identical to the sampler at step 0. Match dropout/eval mode and dtype, and recompute old log-probs with the training forward instead of trusting `generate` scores.**
- Why: otherwise the importance ratio is not 1 on-policy, and clipping fires on noise.
- Evidence: OBSERVED in A, commit 583da98: "Learner forward pass runs in eval() mode (consistent with actor sampling, no dropout asymmetry on HF models)", with the code comment at `rl_sandbox/train.py:372`. `rlm_grpo/trainer.py _completion_logprobs` recomputes old log-probs with the same `_segment_logprobs` path. Caveat: `rlm_grpo._update` calls `self.model.train()`, which is only safe because `lora_dropout=0.0`.
- Confidence: high.

**L3. Sample from exactly the distribution you train on. Set `temperature=1, top_p=1, top_k=0` explicitly.**
- Why: the HF default `top_k=50` silently truncates the behaviour policy, which biases the ratio.
- Evidence: `rlm_grpo/trainer.py:433`. Contrast B's `free_group_structure.py`, which samples at T=0.8 and top_p=0.95. That is fine for a probe, but the "value" it measures belongs to a different policy.
- Confidence: medium-high.

**L4. Assert label-shift alignment by count.**
- Evidence: in `rlm_grpo/trainer.py:479`, `shifted_idx = prompt_len + j - 1` and a raise when `shifted_idx < 0`, plus `:461` `raise RuntimeError("failed to recover completion logprobs")` if the recovered count ≠ completion length. B's audit ("teacher-forcing token alignment is correct in every file", `principal-review…md` §II.1) shows this is worth checking every time.
- Confidence: high.

**L5. Normalise accumulated gradients by a batch-level constant (trees, prompts, or tokens in the full batch), never by the micro-batch mean.**
- Why: otherwise the update depends on `micro_batch_size`.
- Evidence: in `rlm_grpo/trainer.py:725`, `loss = (segment_losses * weights).sum() / max(num_trees, 1)`, with one optimizer step per epoch.
- Confidence: high.

**L6. Raise on over-length prompts instead of silently truncating. Handle chat-template variants (e.g. `enable_thinking`) explicitly.**
- Evidence: `rlm_grpo/trainer.py _encode_messages`.
- Confidence: medium.

**L7. Pin every external artifact (dataset, model, and source commit), and prove parity of vendored components enumeratively.**
- Evidence: A `data/chess_pre_to_post/MANIFEST.md` (revision hashes). `learnability_sandbox/tests/verify_released_parity.py` covers every prompt and reply, with "zero mismatches" (README §Token-level substrate).
- Confidence: high.

**L8. Test the full loop in one step on a tiny model on CPU, asserting plumbing rather than learning.**
- Evidence: `compaction_sandbox/tests/test_trainer_smoke.py` (tiny-Qwen3, one real GRPO step).
- Confidence: high.

**L9. Remote compute must be stop-safe by construction: `try/finally: stop()` plus a hard `max_runtime`, with secrets only in env files outside the repo.**
- Evidence: B `experiments/lightning_sr.py`. OBSERVED leak: `docs/NEXT-SESSION.md` "The API key was pasted in plaintext in the transcript earlier — ROTATE/REVOKE".
- Confidence: high.

### 1c. RL-for-LLM training code

**R1. A per-token baseline may depend only on the state s_t. Never average it over the sequence.**
- Why: averaging leaks future actions into earlier tokens' baselines, which biases REINFORCE.
- Evidence: OBSERVED in A, commit bc150c9: "keep per-token sum(pi^2) as [B,T] instead of averaging to [B]. The average leaked future-action dependence into earlier tokens". See `compute_baseline` docstring in `rl_sandbox/losses.py`.
- Confidence: high.

**R2. Calibrate the baseline to the reward's scale and semantics. Use the exact E[R|x] when you have it, and invalidate it when the observed reward changes (noise, shaping).**
- Evidence: OBSERVED, commit 50ac68e: `sum(pi^2)` "was 100x mismatched on binary tasks (baseline ~0.4 vs reward ~0.003)". The fix is `actor_expected_reward`. `rl_sandbox/tasks.py:378,392` sets `p_success = None` when `reward_noise > 0`. Commit 88830e7 made PMDMean use the exact E[R|x] "instead of batch-global reward mean".
- Confidence: high.

**R3. Handle degenerate groups explicitly and measure them where they occur. Compute zero-variance/"mixed-group" diagnostics inside the sampler, before filtering, and stop when signal is gone.**
- Evidence: OBSERVED, commit 50ac68e: the old approach "tried to reconstruct pre-filter stats from post-filter batch and reported 1.0 when the true rate was 0.0". `train.py:359` stops after 10 consecutive no-signal batches. Commit 879294c replaced the `if std > eps` Python branch with `torch.where(std > eps, centered/(std+eps), 0)`. Before that, TEMPO `continue`d on zero-std groups.
- Confidence: high.

**R4. Name the KL anchor precisely: the frozen reference, or the behaviour/old policy. Log both.**
- Evidence: A `rl_sandbox/losses.py:111-125` computes GRPO's "reverse-KL" from `logp_a - batch.actor_logp_a`. That is KL to the rollout policy (a trust-region penalty), not to a frozen reference model. The docstring says "reference GRPO implementation", which invites misreading. `rlm_grpo/grpo.py` uses a true reference (a disabled adapter or `ref_model`) with the k3 estimator. It is the same word in two sandboxes with different anchors.
- Confidence: medium-high.

**R5. Make loss aggregation (token-mean, per-sequence mean, response-sum) a named, documented choice per method, and check that filtering doesn't silently change it.**
- Evidence: A `GRPOLoss` uses `-objective.mean()` over [B,T]. `DrGRPOLoss` uses `response_sum=True`. `rlm_grpo` normalises each segment by its own token count, which is exactly the length bias Dr.GRPO removes, but it is documented. Tree/chain credit normalises by child count or chain length so "segment count is a choice the policy itself made at rollout time" and cannot buy gradient mass (`compaction_sandbox/grpo.py`, `rlm_grpo/README.md`).
- Confidence: high.

**R6. Don't let a scoped variant answer to the paper's name, and don't let the sampler apply one method's ingredient to every arm.**
- Evidence: OBSERVED in A. `rl_sandbox/tasks.py:428` `raw_keep = rewards.std(1) > 1e-6` filters zero-variance groups for *every* grouped method (GRPO, TPO, TEMPO, MaxRL). So "GRPO" here is GRPO plus DAPO-style dynamic filtering, and the GRPO-vs-DAPOLite contrast cannot isolate filtering (`implementation_scope.md` lists filtering as a DAPOLite feature). `train.py:487` still accepts `'DAPO'` as an alias for `DAPOLite`, after bc150c9 removed DAPO for being unfaithful.
- Confidence: high.

**R7. Keep truncated-support losses unnormalised when the omitted mass is what you're studying.**
- Evidence: `opd_sandbox/README.md:37`: "Renormalizing over the retained support would make omitted teacher mass invisible to the loss". Reverse-KL gives zero gradient on teacher mass outside student top-k. OBSERVED as a "quiet absence of learning" (`topk_stability`).
- Confidence: medium-high.

**R8. Check reward contrast before training. Measure the untrained policy's per-prompt pass rate, mixed-group rate M(q,K)=1−q^K−(1−q)^K, and whether the target action is even in support.**
- Evidence: A `learnability_sandbox/README.md` (cold/contrastive/saturated). OBSERVED in `compaction_sandbox/README.md`: "modular wrap-around alone pins an untrained 0.5B at 0% even with full context, which starves RL of contrast", and "voluntary compaction at exactly zero … outcome-only RL cannot reinforce an action that is never sampled". B `curriculum_signal`: 24% of groups carry no gradient, and B found "7B aces GSM8K".
- Confidence: high.

**R9. In multi-turn/env-injected rollouts, audit which tokens receive the advantage. Mask or terminate post-failure model tokens, and don't trust the paper's description over the released code.**
- Evidence: OBSERVED in A `learnability_sandbox/README.md` Result 2. The paper says "terminate on error", but the released `fsdp_workers.py` replays the reference reply and keeps later model tokens, so 30.9% of solver actions (60.1% at horizon 6) are generated after failure was already fixed yet receive the failed trajectory's advantage.
- Confidence: high.

**R10. Replay: report the effective sample-age distribution, not just capacity. Weight or decay by age.**
- Evidence: OBSERVED misread in A `README.md` §Replay ("nearly fooled me"): capacity 32 pushes mean age to 16–18 and collapses; `--replay_age_decay 0.5` halves it to ~7.4.
- Confidence: medium-high.

**R11. Any gate or filter must operate at the granularity it claims.**
- Evidence: OBSERVED in A. With ungrouped batches, FilteredDG's uncertainty is batch-level std, so it "acts as an all-or-nothing switch where per-sample filtering was intended" (README §Reward-noise; `_reward_uncertainty`).
- Confidence: high.

**R12. Log the sufficient diagnostics next to the headline metric, in pairs that can't both be gamed.**
- Examples: `gate_mean` with `test_error` (a gate flat at ½ means DG has degenerated to scaled PG); entropy with error; scored with unscored error; `best@k` with `pool_diversity`; `task_reward` with `pedagogy_reward`; `assim_gate_mean`; `ratio_mean`/`clip_frac`/`kl_mean`.
- Evidence: A `rl_sandbox/README.md` experiment matrix; `vpo_sandbox/README.md` "Taken separately, each one is gameable".
- Confidence: high.

**R13. Share random numbers across compared arms (common random numbers) and pair the randomness.**
- Evidence: VPO shares the Dirichlet draws across a prompt group; `paper_chess.py` feeds "the same action plan to both environments".
- Confidence: high (ASPIRATIONAL, well motivated).

**R14. Recompute gates, weights, and anything else defined relative to the current policy on every update. Never cache them.**
- Evidence: `pedagogy_sandbox/losses.py:153` `sigmoid(kappa*(logp_a.detach()-gamma))`, recomputed per assimilation batch (README: "stale weights would gate against a model that no longer exists").
- Confidence: medium.

### 1d. Research-experiment hygiene

**H1. Preregister before any run.** The preregistration states the frozen question, the strongest rival explanation, a frozen config (seeds, steps, eval cohort), mandatory causal interventions, a numeric decision rule, explicit exclusions, and a no-rescue stop rule.
- Evidence: C `research/GOAL_COMPUTE_SEPARATION_PREREGISTRATION_2026-08-30.md` (rules like "≥95% at every trained horizon", "reset and shuffle remove ≥30 pp", "No component may be added to rescue this branch").
- Confidence: high.

**H2. Write an outcome doc against the preregistration with a typed verdict: passed, failed, or *invalid/not tested*.** Record source and prereg hashes. List implementation-vs-prereg mismatches as defects, not post-hoc fixes.
- Evidence: OBSERVED in C `GOAL_COMPUTE_SEPARATION_OUTCOME`. Verdict: "invalid discriminator; interface hypothesis not tested". Two defects were found: interventions only at B=8, and "evaluation used `eval_seed + H`, so horizons did not share the single fixed base cohort". The 8-slot outcome notes "early stopping was not preregistered and is not a permitted rescue" and "smoke check … supplies no scientific evidence".
- Confidence: high.

**H3. Establish a positive control first, and abort the matrix when it fails.**
- Evidence: OBSERVED in C. The run was "deliberately stopped after the first positive-control run", and the 8-slot run did "exact archived pointer-R calibration passed first". The replacement "must first restore a previously demonstrated positive control".
- Confidence: high.

**H4. Compute every metric's trivial-predictor value before reading it.**
- Evidence: OBSERVED in C. 93.75% token accuracy and CE 0.2333 equal the all-zeros predictor on a 16-slot one-hot. A: CE "finishes near 0.99 error" at 300 steps, so no method had room to beat it (`README.md` §Oracle reviser, "the failure wore the costume of a method result").
- Confidence: high.

**H5. Validate the instrument or oracle against ground truth before trusting a fidelity number.**
- Evidence: OBSERVED in B, compendium Q6-a→b. The +0.42 flipped to −0.22; the "smoking gun" was `frac(MC-I*>0)≈0.2` on correct rollouts where it should be ~0.7. There were two instrument bugs: a t=100% probe with nothing to generate, and a lenient last-number fallback verifier. In A, Result 4 shows teacher-forced q̂ is 10× below sampled success once the model "thinks".
- Confidence: high.

**H6. Verify on exactly what the policy produced (prefix+continuation). Use a clean independent random baseline, a matched-loss control, and honest effective N.**
- Evidence: OBSERVED in B `free_group_structure.py` docstring, written to "DODGE the confounds a prior audit found (verify on prefix+cont, NOT cont-only; a CLEAN independent random baseline, not a mixture of the before/after points)". The min-form "win was an MSE-vs-BCE loss artifact". "n=60 is really 10 problem-clusters"; "3/8 has 95% CI [0.14,0.68]".
- Confidence: high.

**H7. Match compute across arms (rollouts, optimizer updates per rollout, eval budget), and report the x-axis as the absolute optimizer-update index.**
- Evidence: OBSERVED in A, commit bc150c9: "Step in CSV is the absolute optimizer update index so delay-sweep curves share the same x-axis". Current defect: the entropy sweep (`sweep_manifest.md:79-86`) gives GRPO `--inner_epochs 4` and grouping, while DG, ASPO and R2VPO get 1 epoch. Yet headline inference 5 attributes GRPO's step-53 collapse to standardization. Step 53 is 212 optimizer updates, and the DrGRPO ablation that would isolate the cause was not run.
- Confidence: high.

**H8. Evaluate the final state explicitly. Aggregate "final" by last row per (method, seed, config), not by global max step.**
- Evidence: OBSERVED in A, commit 88830e7 ("always append a post-last-update evaluation row … early-stopped runs report the correct step") and bc150c9 (plot "use last row per (method, delay, seed) instead of global step.max()"). C test `test_training_metrics_include_terminal_step_between_log_intervals`.
- Confidence: high.

**H9. Use a fixed eval cohort, seeded independently of the training RNG and shared across conditions.**
- Evidence: OBSERVED in C (the `eval_seed + H` defect). Also present in A: `TokenReversal.evaluate` draws fresh `torch.randint` inputs from the global RNG on every call, so `eval_every` perturbs training randomness and each eval uses a different test set.
- Confidence: medium-high.

**H10. Run horizons long enough that the reference baseline finishes, and state why each sweep config is what it is.**
- Evidence: OBSERVED in A `sweep_manifest.md:7`: "two of the sweeps here were originally read wrong for exactly that reason". The 300-step versus 1500-step case is at line 42.
- Confidence: high.

**H11. Climb the toy→real ladder before claiming anything. Toy wins are hypotheses.**
- Evidence: OBSERVED in B. The amortized head scored 0.81 on the toy and 0.08 on real GSM8K, with −0.38 cross-task, and was marked `[RETRACTED]`. The investigation-findings say "Methodology vindicated by its own failures".
- Confidence: high.

**H12. Grade every claim by its evidence and keep retractions in place.** Tag claims as Derived, Measured, Measured-weak, or Hypothesis. Keep retractions in place with forward pointers ("superseded by #N").
- Evidence: B compendium "Reading rule for numbers" (`[RETRACTED]`/`[SUPERSEDED]`). `principal-review…` §II.3 (the re-graded ledger): "a handful of load-bearing answers are written two confidence-levels above their evidence". `documentation-audit.md` fix #7.
- Confidence: high.

**H13. Save the raw data behind every claim, especially the positives.**
- Evidence: OBSERVED in B `principal-review` §II.4: "the only persisted raw data file in the repo is Q6 — a null". The keystone 0.84 had "no saved data", and the H1 headline 0.76 "is not even reproduced by the current code (0.58/0.96)".
- Confidence: high.

**H14. Close questions. Add no new theory or ledger entry until the current lead is killed or confirmed by the cheapest decisive experiment.**
- Evidence: OBSERVED in B `principal-review` §I.4: a "78:1 ratio of documentation words to substantive probe lines", "six documents each re-deriving the same triangle", and a doc system that "still leaked". `documentation-audit.md` found "three docs, three different current leads".
- Confidence: high.

**H15. Treat prior LLM-written syntheses as leads, not authorities. Separate the research loop (choosing hypotheses) from the implementation loop (building one admitted experiment).**
- Evidence: OBSERVED in C `research/CLEAN_ROOM_START.md` ("must not treat prior assistant-written syntheses, causal labels, proposed architectures, or experiment rankings as authorities"; "Do not use the implementation loop to conduct research"). The stale session is archived under `archive/stale_session_…`.
- Confidence: high.

**H16. Keep the oracle's results quarantined.** Oracle or privileged components (a reviser that equals the labels, an oracle teacher) establish possibility, not transfer.
- Evidence: A README inference 6 ("the result belongs to the oracle until proven otherwise") and `opd_sandbox` (the oracle teacher avoids teacher-quality confounds).
- Confidence: medium-high.

## 2. RL implementation pitfalls visible in code or docs

1. **Sequence-averaged per-token baseline, leaking future actions.** Fixed in bc150c9. See R1.
2. **Baseline scale mismatch.** `sum(pi^2)` against binary reward was 100× off. Fixed in 50ac68e. See R2.
3. **`log(softmax)` NaN from 0·(−inf)** in the KL expectation. Fixed in 583da98.
4. **Dropout train/eval asymmetry** making the on-policy importance ratio ≠ 1. Fixed in 583da98.
5. **Operator-precedence bug in the entropy metric.** Fixed in 5d1ffbd, "Fix operator precedence bug in LMBandit.evaluate() entropy computation".
6. **Post-filter reconstruction of group diagnostics** reported 1.0 when the truth was 0.0. Fixed in 50ac68e.
7. **Hyperparameter aliasing: R2VPO λ = `eta` = 1.0.** This is live (`train.py:497`). See G3.
8. **Silent dynamic filtering on all grouped arms.** Live (`tasks.py:428`). The loss mean is taken over fewer groups, so the effective step size changes with the informative rate. See R6.
9. **KL "reference" is actually the old/rollout policy** in the rl_sandbox GRPO arms (`losses.py:125`). See R4.
10. **Confounded headline.** GRPO (4 inner epochs, grouped, filtered, KL-to-old) is compared with DG (1 epoch) for the entropy-collapse attribution. See H7.
11. **Post-failure tokens credited** under teacher-forced reply replay in the released chess pipeline (A Result 2). Masking the env tokens but not the later model tokens is the bug. See R9.
12. **Batch-level uncertainty proxy** turning FilteredDG into a switch. See R11.
13. **Top-k reverse-KL** is blind to teacher mass outside the student support. Switching from full vocabulary to top-k too early erases warmup gains (opd README).
14. **Verifier bugs in B.** It verified the continuation only instead of prefix+continuation. It used a last-number fallback when the format was not reached. At a t=100% prefix the probe "crashes to ~0 (nothing to generate after `#### N`)".
15. **Evaluation cohort drift.** C used `eval_seed + H`. A's eval draws from the global RNG.
16. **Unfair baseline comparisons.** In B, "RLOO's baseline uses within-test-problem labels (unfair)". The value head was trained on full-rollout states and evaluated on partial prefixes (a train/eval distribution shift).
17. **Toy hardcodes the effect it claims to discover.** B's H1 enumeration toy "hardcodes the artifact channel". Its "exact 0.000 cancellations are baked in".
18. **Uncontrolled position confound.** B's attention-vs-sensitivity result of −0.234 is mechanical, because both vary with position.
19. **Tree/chain credit without count normalisation** would let rollouts that spawn more children or compact more often dominate the gradient. It was avoided by design in `rlm_segment_weights` and `compaction_segment_weights`.
20. **Correct but easy to regress: the grouped std epsilon.** Use `std(unbiased=False)`, `torch.where(std>eps, …, 0)`, and remember that MaxRL's all-zero group gives (0−0)/(0+1e-8)=0. These are fine now but deserve unit tests.

## 3. What the small sandboxes do well that large codebases tend to lose

- **Exact quantities as ground truth.** They compute E[R|x] exactly (a teacher-forced product for binary tasks), exact full-vocab KL next to sampled estimators, and an analytic M(q,K). At scale everything is estimated, so estimator bugs become invisible. The variance microscope measured the sampled sequence estimator at about 10^7 times noisier than the exact objective at horizon 64. That kind of number cannot be measured without the exact object.
- **One knob per arm, with a named ablation per claimed ingredient.** Examples: TPONoAnchor, GroupPG, MultiRLVR vs VPO, TeacherRL (additive) vs PedagogicalRL (product), `train_child_trajectories`, `train_state_segments`.
- **Validity regimes enforced in code.** A misconfigured run fails at startup instead of producing a plausible curve.
- **Diagnostics computed at the right point in the pipeline.** Sampler-side pre-filter rates, update-local entropy decomposition (before and after the same batch), gradient cosine to the CE oracle, and ratio, clip and KL averages weighted by tokens (`aggregate_update_metrics` uses `_metric_tokens`).
- **Readable failure signatures.** The README says it directly: "Every one of those signals gets averaged away by distributed rollouts and large batches, so at scale the failure only surfaces after days of compute."
- **Paired randomness across arms**, which distributed pipelines rarely preserve.
- **Scope notes per method.** Each note says what was kept, what was dropped, and what would change the method's meaning (`implementation_scope.md`).
- **Fast reproduction.** One command per table in `sweep_manifest.md`, a figure-regeneration script, and a smoke command per sandbox in README §Verification.
- **Evaluator/participant separation (C).** The harness owns seeds, data order, backward and clipping, so an experimenter's code cannot quietly change the measurement.

## 4. Project-specific content that must not be generalised

- **Numeric findings are toy regime checks, not rules.** Examples: TPO 0.24 vs GRPO 0.35; the entropy crossing at step 53; replay decay 0.5; `eps_high=0.28`; `beta=0.04`; `eta=1.0`; SelfDistillDG at step 467 vs CE at 733; B's F1–F4 (0.84 level, 0.35 frozen head, 0.388/0.119 drop); FGS regime mix 13/67/20. The inference "entropy collapse lives in standardization" is itself confounded (H7) and must not become a guideline.
- **Method-specific mechanics.** This covers DG/Kondo gates, ASPO ratio flipping, R2VPO, TEMPO, MaxRL, PMDMean, TPO, VPO set reward, the Pedagogical RL product reward, compaction modes, and RLM tree credit. The reusable part is the *principle*, e.g. normalising by count for policy-chosen structure, not the formula.
- **B's research content.** The bias–variance–identifiability triangle, RL-as-VI as "the unifying instrument", twisted-SMC as the E-step, "V̂ is the universal bottleneck", and GSM8K/1.5B-specific thresholds (`WIN_TH=0.75`, `TAU_DROP=0.15`) are findings or framings, not coding guidance.
- **B's persona charter.** G1–G29 in `operating-guidelines.md` covers "be a principal researcher", "3× cost kills the paper", "refuse deltas", "use Opus sub-agents", Lightning/8 GB GPU tiering, and especially G22–G25 "preserve *everything* … after every substantive round". B's own review shows that the preserve-everything rule produced the 78:1 documentation pathology. Generalise H14 (close before expanding), not G22.
- **C's competition rules.** The ban on `Tensor.backward`, the 500M-parameter ceiling, the no-`torch.load` rule, the 60/600/3600 s tiers, and T-ladder certification are contest-specific. What generalises is the *pattern* of evaluator-owned measurement.
- **Chess-pipeline specifics.** The LAN tokenizer, reply replay, and 81-token vocabulary are specific. What generalises is "pin, prove parity, and diff the paper against the released code".
- **Infrastructure specifics.** Lightning Studio APIs, hardcoded scratchpad paths in B's `experiments/*.py` (acknowledged as "session-specific"), and the judge model choice (`gpt-4.1-nano`) should not be carried over.
