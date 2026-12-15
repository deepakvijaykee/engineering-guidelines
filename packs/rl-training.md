# RL training pack

For reinforcement learning on language models with verifiable or learned
rewards: policy-gradient methods (REINFORCE, PPO, GRPO and variants), baselines
and advantages, importance ratios, KL and entropy terms, rewards and verifiers,
rollouts, and replay. Use with `core.md`, `packs/general.md`, and
`packs/llm-training.md`. The project's own method document owns the estimator;
these rules protect its implementation.

## The behavior policy and the scored policy

- **R1 Sample from exactly the distribution you train on.** Either sample from
  the full softmax (temperature 1, top-p 1, top-k 0, no repetition penalty) or
  score log-probabilities under the same filters and temperature. Score with the
  same context cropping as generation. *Why:* a library default of top-k 50
  silently truncates the behavior policy and biases the ratio.
- **R2 Verify ratio parity on fresh rollouts.** On a fresh on-policy step under
  the training forward (dropout off—eval mode or zero dropout—and same dtype),
  recomputed trainer-vs-trainer log-probs yield an importance ratio of exactly
  1; test this directly. When generation and training use separate engines
  (such as vLLM and a trainer) or asynchronous policy versions, explicitly
  measure train-vs-sampler log-prob mismatch and apply the declared backend or
  off-policy correction rather than forcing the ratio to 1. *Why:* a dropout
  mismatch made the on-policy ratio differ from 1 so clipping fired on noise,
  while forcing trainer-recomputed ratios to 1 under a separate sampler masks
  real train-vs-inference drift.
- **R3 Store full log-probability provenance at collection.** Training-recomputed
  old log-probs, sampler (behavior) log-probs, any backend correction, and
  reference log-probs if a KL term uses them, in fp32, keyed by row. A missing
  value raises; it never silently falls back to on-policy. Compute ratios in
  log space and state units (ratio vs log-ratio) and whether a clip is one- or
  two-sided. *Why:* replay rows would have become silently on-policy if old
  log-probs were ever absent; a one-sided raw-ratio cap was applied as a
  symmetric log-ratio test.
- **R4 Reusing a rollout needs a trust region.** Multiple inner epochs over one
  batch require an importance ratio with clipping or a KL constraint; plain
  REINFORCE-style objectives are limited to one update at the config layer.

## Advantages and baselines

- **R5 The advantage is one pure function.** `(rewards, group ids, baseline,
  config) -> advantages`, tested for: zero-variance groups give exactly zero
  (no epsilon fudge); standard-deviation normalization applies only to centered
  advantages; normalization happens exactly once (including any the framework
  applies); results do not depend on how rows are sharded across ranks. *Why:*
  per-group std normalization of a non-centered advantage turned a unanimous
  group's small offset into about 10⁶; per-rank normalization erased cross-rank
  contrast.
- **R6 A baseline never depends on the action it scores.** Leave-one-out
  baselines use the (G−1) divisor; a per-token baseline depends only on the
  state at that token and is never averaged over the sequence; cross-step
  baseline state is read before it is updated with the current group. *Why:* a
  sequence-averaged per-token baseline leaked future actions into earlier
  tokens.
- **R7 A baseline is on the reward's scale.** Use the exact expected reward when
  it is available, and invalidate it when the observed reward changes (noise,
  shaping). *Why:* a baseline 100× off the binary reward scale went unnoticed.
- **R8 Capture raw rewards at reward time.** Per-row rewards and item ids are
  recorded by one writer when scored; never reconstruct them from advantages,
  since centered advantages make all-pass and all-fail groups identical.

## Loss aggregation and regularizers

- **R9 Aggregation is part of the algorithm's identity.** Token mean,
  per-sequence mean, fixed-budget sum: name the choice per method, apply it
  consistently to policy and KL terms, test it in closed form, and check that
  filtering or resampling does not silently change it. When the policy chooses
  structure (number of segments, turns, children), normalize by that count so
  structure cannot buy gradient mass.
- **R10 Name the KL anchor.** State whether a KL term anchors to a frozen
  reference or to the behavior/old policy, and log both where both exist. Load
  a frozen reference from a validated path, never a copy of the live model, and
  bind it to the checkpoint. Under replay with stored reference log-probs, do not
  re-sync the reference model. *Why:* the same word "reverse-KL" meant a
  trust-region penalty in one codebase and a true reference in another; a
  deep-copied reference drifted silently on resume.
- **R11 Keep truncated or masked objectives honest.** Do not silently
  renormalize or drop probability support in a way that alters the stated
  objective (for example, renormalizing away omitted mass when studying
  truncated support, or assuming reverse-KL gives gradient outside the
  student's support).

## Groups, sampling, and curricula

- **R12 Keep groups intact.** When anything relies on implicit group stride,
  whole groups stay on one process and contiguous (`per_device_batch % G == 0`)
  with the stride encoded once; otherwise carry an explicit `group_id`.
- **R13 Measure degenerate groups where they occur.** Compute all-zero,
  all-equal, and mixed-group rates in the sampler before any filtering; log them;
  stop when signal is gone, and let resampling fail closed when exhausted. *Why:*
  statistics reconstructed after filtering reported 1.0 when the truth was 0.0.
- **R14 One ingredient per arm.** A sampler must not apply one method's feature
  (dynamic filtering, resampling) to every arm, and a scoped variant must not
  answer to the full method's name. Diff the paper against the released code.
  *Why:* every "GRPO" arm silently dropped identical-reward groups, so a
  comparison could not isolate filtering.
- **R15 Check divisibility and floors of derived budgets.** Budgets derived from
  config are checked against step and group sizes at startup; a floor to zero
  silently disables a mechanism.
- **R16 Keep curricula, monitoring, and adaptive weights honest.**
  - Exclude held-out items from curricula and adaptive samplers (per L18).
  - Monitoring signals (difficulty drift, calibration, exploit labels) report
    and never gate selection or weighting unless declared as a control loop in
    their own right.
  - Recompute policy-relative weights on every update, never cache them across
    updates, and enforce gates at the granularity they claim.

## Rewards, verifiers, and environments

- **R17 The verifier is deterministic (or pinned and cached for external
  judges), versioned, and typed.** Its version is
  part of the data fingerprint. It returns a typed outcome (correct, incorrect,
  prediction unparseable, gold unparseable, timeout) and the rate of each is
  logged. Missing gold or missing required columns raise. *Why:* a missing
  answer column graded every completion against the empty string and returned
  all-zero rewards without raising.
- **R18 Verify exactly what the policy produced.** Score the full output (prefix
  plus continuation), with no lenient fallbacks (e.g. "last number in the text")
  that change what counts as correct. External judges raise on failure rather
  than returning a default score. Reward components are returned separately and
  each is logged.
- **R19 Audit which tokens receive the advantage.** In multi-turn or
  environment-injected rollouts, mask environment tokens and model tokens
  generated after the outcome is already determined. *Why:* a released pipeline
  credited up to 60% of actions generated after failure was certain.
- **R20 Check reward contrast before training.** Measure the untrained policy's
  per-prompt pass rate, the mixed-group rate, and whether target behavior is in
  support at all. All-zero groups are fixed upstream (data, supervised
  warm-start), not with RL hyperparameters.

## Replay and off-policy data

- **R21 Replay is budgeted, persisted, and quarantined.** Budget by tokens, not
  rows; evict deterministically; checkpoint the store; replayed rows never feed
  online estimators, baselines, or the fresh store. Report the effective
  sample-age distribution, not just capacity.

## Diagnostics

- **R22 Emit one versioned record per update.** Reward mean and spread,
  degenerate-group rates, advantage scale, ratio, clip fraction, KL, entropy,
  lengths, rollout latency and age, policy and rollout versions, plus sampled
  trajectories. Log metrics in pairs that cannot both be gamed (task reward with
  held-out accuracy, entropy with error).
