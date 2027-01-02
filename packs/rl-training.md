# RL training pack

For reinforcement learning on language models with verifiable or learned
rewards: policy-gradient methods (REINFORCE, PPO, GRPO and variants), baselines
and advantages, importance ratios, KL and entropy terms, rewards and verifiers,
rollouts, and replay. Use with `core.md`, `packs/general.md`, and
`packs/llm-training.md`. The project's own method spec owns the estimator;
these rules protect its implementation.

## The behavior policy and the scored policy

- **R1 Sample from the exact distribution you train on.** Either sample from
  the full softmax (temperature 1, `top_p=1`, `top_k=0`, no repetition penalty)
  or score log-probabilities under the exact same filters and temperature. Use
  the same context cropping when scoring as when generating. *Why:* a library
  default of `top_k=50` silently truncated the behavior policy and biased
  importance ratios.
- **R2 Verify ratio parity on fresh rollouts.** On a fresh on-policy step under
  the training forward (dropout off and same dtype), recomputed
  trainer-vs-trainer log-probs must yield an importance ratio of exactly 1;
  test this directly. When generation and training use separate engines (such
  as vLLM and a trainer) or async policy versions, explicitly measure
  train-vs-sampler log-prob mismatch and apply the declared backend or
  off-policy correction instead of forcing the ratio to 1. *Why:* a dropout
  mismatch made on-policy ratios drift from 1 so clipping fired on noise, while
  forcing ratios to 1 under a separate sampler hides real train-vs-inference
  drift.
- **R3 Save all log-probabilities when rollouts are collected.** Store
  training-recomputed old log-probs, sampler (behavior) log-probs, any backend
  correction, and reference log-probs (if a KL term uses them) in `fp32`, keyed
  by row. A missing value raises—never fall back silently to on-policy. Compute
  ratios in log space and state units (ratio vs. log-ratio) and whether clips
  are one- or two-sided. *Why:* replay rows would have turned silently
  on-policy if old log-probs were absent, and a one-sided raw-ratio cap was
  applied as a symmetric log-ratio check.
- **R4 Reusing a rollout needs a trust region.** Multiple inner epochs over one
  batch require an importance ratio with clipping or a KL constraint; lock
  plain REINFORCE-style objectives to one update in config.

## Advantages and baselines

- **R5 Keep advantage computation as one pure function.** Map
  `(rewards, group_ids, baseline, config) -> advantages` and test four
  properties: under group-centered estimators, zero-variance groups give
  exactly zero (no epsilon fudge); standard-deviation normalization applies
  only to centered advantages; normalization runs once (including anything the
  framework does); and results do not depend on how rows are sharded across
  ranks. *Why:* per-group std normalization of a non-centered advantage turned
  a unanimous group's small offset into ~10⁶, and per-rank normalization erased
  cross-rank contrast.
- **R6 A baseline never depends on the action it scores.** Leave-one-out
  baselines divide by `G − 1`; a per-token baseline depends only on the state
  at that token and is never averaged over the sequence; cross-step baseline
  state is read before updating it with the current group. *Why:* a
  sequence-averaged per-token baseline leaked future actions into earlier
  tokens.
- **R7 Keep baselines on the reward's scale.** Use the exact expected reward
  when available, and invalidate any analytical or cached baseline whenever the
  observed reward changes (noise, shaping). *Why:* a baseline 100× off the
  binary reward scale went unnoticed.
- **R8 Capture raw rewards when scored.** Record per-row rewards and item IDs
  from one writer at reward time; never reconstruct them from advantages,
  because centered advantages make all-pass and all-fail groups identical.

## Loss aggregation and regularizers

- **R9 Aggregation is part of the algorithm's identity.** Token mean,
  per-sequence mean, or fixed-budget sum: name the choice per method, apply it
  consistently to both policy and KL terms, verify it in closed form, and check
  that filtering or resampling does not silently change it. When the policy
  chooses structure (number of segments, turns, or children), verify the
  weighting matches the declared objective explicitly—normalizing by that count
  when equal trajectory weight is intended—so extra steps cannot unintentionally
  buy extra gradient mass.
- **R10 Name the KL anchor.** State whether a KL term anchors to a frozen
  reference model or to the old/behavior policy, and log both when both exist.
  Load a frozen reference from a validated checkpoint path—never copy the live
  model—and bind its identity to checkpoints. Under replay with stored
  reference log-probs, do not re-sync the reference model. *Why:* the same word
  "reverse-KL" meant a trust-region penalty in one codebase and a frozen
  reference in another, and a deep-copied reference drifted on resume.
- **R11 Keep truncated or masked objectives honest.** Do not silently
  renormalize or drop probability support in a way that alters the stated
  objective (for example, renormalizing away omitted probability mass when
  evaluating truncated support, or assuming reverse-KL gives gradient outside
  the student's support).

## Groups, sampling, and curricula

- **R12 Keep groups intact.** When code groups rollouts by slice position
  rather than an explicit `group_id`, keep whole groups contiguous on one
  process (`per_device_batch % G == 0`) with the stride defined once; otherwise
  carry an explicit `group_id`.
- **R13 Measure degenerate groups before filtering.** Compute all-zero,
  all-equal, and mixed-group rates in the sampler before any filtering, log
  them, stop when signal disappears, and raise an error (instead of silently
  falling back) when resampling runs out of valid groups. *Why:* stats computed
  after filtering reported 1.0 when the true rate was 0.0.
- **R14 One ingredient per arm.** Never let a shared sampler apply one method's
  feature (dynamic filtering, resampling) to every arm, and do not name a
  modified variant after the full baseline method. Diff the paper against the
  released code. *Why:* every "GRPO" arm silently dropped zero-variance groups,
  making it impossible to isolate filtering.
- **R15 Check derived step and group budgets at startup.** Verify that derived
  counts divide evenly and never round down to zero; integer division flooring
  to zero silently turns off a feature.
- **R16 Keep curricula, monitoring, and adaptive weights honest.**
  - Exclude held-out items from curricula and adaptive samplers (L18).
  - Monitoring signals (difficulty drift, calibration, exploit labels) only
    report—never use them to gate selection or weighting unless declared as a
    control loop of their own.
  - Recompute policy-relative weights on every update (never cache across
    updates), and apply filters or gates at the exact level they claim (token,
    sequence, or group).

## Rewards, verifiers, and environments

- **R17 Make verifiers deterministic (or pinned and cached for external
  judges), versioned, and typed.** Include the verifier version in the data
  fingerprint. Return a typed outcome (`correct`, `incorrect`,
  `prediction_unparseable`, `gold_unparseable`, `timeout`) and log the rate of
  each. Missing gold answers or required columns must raise. *Why:* a missing
  answer column graded every completion against `""` and silently returned
  all-zero rewards.
- **R18 Verify exactly what the policy produced.** Score the full output
  (prefix plus continuation) with no lenient fallbacks (like "last number in
  the text") that change what counts as correct. External judges raise on
  failure rather than returning a default score. Return and log each reward
  component separately.
- **R19 Audit which tokens receive advantage.** In multi-turn or
  environment-injected rollouts, mask out environment tokens and any model
  tokens generated after the outcome is already decided. *Why:* a released
  pipeline credited up to 60% of actions generated after failure was certain.
- **R20 Check reward contrast before training.** Measure the untrained policy's
  per-prompt pass rate, mixed-group rate, and whether it ever produces the
  target behavior at all. Fix all-zero groups upstream (data or supervised
  warm-start), not with RL hyperparameters.

## Replay and off-policy data

- **R21 Keep replay budgeted, saved, and quarantined.** Budget by tokens rather
  than rows, evict deterministically, checkpoint the store, and never feed
  replayed rows into online estimators, baselines, or the fresh store. Report
  the effective sample-age distribution, not just buffer capacity.

## Diagnostics

- **R22 Emit one versioned record per update.** Log reward mean and spread,
  degenerate-group rates, advantage scale, ratio, clip fraction, KL, entropy,
  lengths, rollout latency and age, policy and rollout versions, plus sampled
  trajectories. Pair metrics that cannot both be gamed (task reward with
  held-out accuracy, entropy with error).
