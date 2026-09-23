# Design Decisions

Key architectural decisions in IRT-GRPO and their rationale. Each section explains what was chosen, what was considered, and why.

## 1. Separate theta_fast / theta_slow for Estimation vs Curriculum

**Decision:** Use raw VI/MAP ability estimate (theta_fast) for reward baseline computation but EMA-smoothed ability (theta_slow) for curriculum sampling.

**Implementation:** `IRTGRPOTrainer.update_ability_ema()` applies `theta_slow = alpha * theta_slow + (1 - alpha) * theta_fast` where alpha defaults to `ability_ema_alpha=0.9`. The curriculum sampler receives theta_slow via `update_curriculum_ability()`, while the reward wrapper uses theta_fast from `estimator.get_ability()`.

**Why not a Kalman filter?** A Kalman filter would unify both roles into a single state-space model, but:

- The observation model is nonlinear (Bernoulli responses through a sigmoid link), requiring an Extended Kalman Filter with Jacobian computation and a process noise hyperparameter Q.
- More fundamentally, estimation and curriculum have different requirements. The estimator needs **responsive, uncertainty-aware updates** to track rapidly changing ability. The curriculum needs **stable, predictable targets** to avoid a feedback loop: curriculum -> biased sampling -> ability drift -> curriculum instability.
- EMA's fixed-rate smoothing is the correct primitive for feedback-loop prevention. Its simplicity (one hyperparameter, deterministic) is a feature: there is no hidden coupling between curriculum stability and estimation uncertainty.
- The system already handles non-stationarity through three complementary layers: (1) the VI posterior `q(theta) = N(mu, sigma^2)` naturally adapts to new evidence, (2) recency weighting with `w(age) = exp(-ln(2)/half_life * age)` down-weights stale buffer entries, and (3) EMA smoothing prevents curriculum oscillation. A Kalman filter would conflate the distinct concerns of (1) and (3).

**Reviewer response:** "EMA decouples curriculum stability (smoothing rate) from estimation uncertainty (VI posterior), which are distinct concerns."


## 2. SNIPS for ELBO, Soft-Saturate for Item Refit

**Decision:** Use Self-Normalized Importance Sampling (SNIPS) for weighting the ability estimation ELBO, but use `soft_saturate` (bounded clipping) for item parameter refitting importance weights.

**Implementation:**
- ELBO path: `VariationalEstimator._compute_combined_response_weights()` computes `w_i = (1/curriculum_prob_i) * recency_i`, then self-normalizes once: `w_i / sum(w) * n`.
- Item refit path: the rank-0 item update computes `raw_weights = 1/(curriculum_prob + eps)`, then applies `soft_saturate(raw_weights, min, max)` followed by sum-normalization.

**Why the asymmetry?** SNIPS and bounded clipping solve different problems:

- **SNIPS for ELBO:** The ELBO is an **expectation estimate** (`E_q[log P(y|theta)]`). SNIPS provides bounded variance without clip hyperparameters (Swaminathan & Joachims 2015). The self-normalization `w_i / sum(w_j)` introduces O(1/n) bias (negligible for buffer sizes > 100) but guarantees `Var(SNIPS) <= Var(unnormalized IPW)` always. No min/max tuning needed.
- **Soft-saturate for item refit:** Item refitting is an **optimization** (minimize weighted NLL), not an expectation estimation. A single extreme weight can destabilize SGD gradients. Bounded per-item corrections via `torch.clamp(w, min, max)` give direct control over gradient magnitude. The min/max bounds (`importance_weight_min=0.1`, `importance_weight_max=10.0`) are optimization hyperparameters, not statistical properties.

**Key insight:** Self-normalization is correct for expectations (where the denominator cancels bias); bounded clipping is correct for optimization (where per-sample gradient magnitude matters).


## 3. Posterior-Averaged Fisher via Probit Approximation

**Decision:** When ability uncertainty `sigma_theta` is available (VI estimator), use the probit approximation `P_tilde = sigmoid(z / sqrt(1 + pi/8 * a^2 * sigma^2))` instead of point-estimate Fisher information.

**Implementation:** `compute_posterior_averaged_p()`, used by the IRT mechanisms that consume probabilities:
- Mechanism 1 (baseline): `compute_blended_advantage()` calls it for IRT predictions.
- Mechanism 3 (curriculum): the curriculum slope score `c_i = |a_i| * p̃(1-p̃)` calls it for the posterior-predictive `p̃` factor.

**The problem:** Point-estimate Fisher `I = a^2 * P(theta_hat)(1 - P(theta_hat))` is overconfident when ability is uncertain. If `theta_hat` happens to be near an item's difficulty `b`, the point estimate says "this item is maximally informative" -- but the true ability might be far from `b`, making the item uninformative. Early in training, when `sigma_theta` is large, this causes systematic overestimation of information.

**The solution:** The probit approximation (Albert 1992, Owen 1975) integrates over the posterior:
```
z = a * (theta_hat - b)                    # point-estimate logit
scale = sqrt(1 + pi/8 * a^2 * sigma^2)     # >1 when uncertain
P_tilde = sigmoid(z / scale)               # "smeared" probability
```

The denominator `scale > 1` shrinks `z` toward 0, pulling `P_tilde` toward 0.5. This correctly reduces Fisher information `P_tilde(1 - P_tilde) * a^2` when ability is uncertain. As `sigma` shrinks during training, `scale -> 1` and `P_tilde -> P(theta_hat)`, recovering the point estimate.

For MIRT: `scale = sqrt(1 + pi/8 * sum_k(a_k^2 * sigma_k^2))`, summing variance contributions across all ability dimensions.

**Implementation detail:** `sigma_theta` is clamped to `[0, 1.0]` to prevent degenerate behavior when VI hasn't converged yet. This caps the smoothing effect rather than letting it push all probabilities to exactly 0.5.


## 4. Rank-0 Master Pattern for DDP

**Decision:** IRT updates (ability estimation, item refitting) run only on rank 0. Response data is aggregated via `all_gather`, rank 0 computes updates, and results are broadcast to all ranks.

**Implementation:** `IRTUpdateCallback.on_step_end()` delegates the collective sequence to `IRTUpdateCoordinator`, which owns the fixed collective order:
1. All ranks participate in response aggregation (collective `all_gather`).
2. Only the coordinator rank runs the rank-0 ability and item updates.
3. State sync broadcasts model parameters, ability estimates, EMA ability, and uncertainty to all ranks.

**Why not symmetric updates on all ranks?**

- **IRT estimation is sequential.** VI optimization (50 steps of Adam on the ELBO) and item refitting (100 steps of SGD) cannot be parallelized across ranks. Running them on every rank wastes compute with no benefit.
- **Single source of truth.** With symmetric updates, each rank would process slightly different response orderings (due to `all_gather` interleaving), potentially causing state divergence. A single master eliminates this class of bugs.
- **Broadcast is cheap.** IRT state is small: model parameters (~8KB for 50K items with 2PL), ability vector (~4-32 bytes), uncertainty (~4-32 bytes). Broadcast latency is negligible compared to LLM forward/backward.

**DDP safety guarantees:**
- All ranks evaluate update conditions identically (same `global_step`, same `last_*_update_step`), so collective operations are entered synchronously.
- `get_runtime().barrier()` before aggregation ensures all ranks have completed local batch processing before `all_gather`.
- Buffer overflow detection warns when responses accumulate faster than sync frequency.
- Config validation runs once at training start to catch undersized buffers.

**Assumption:** All ranks use identical `IRTConfig`. Mismatched configs (e.g., curriculum enabled on some ranks) will cause deadlocks in collective operations. The DDP timeline, rank gating, and invariants are documented in `docs/ddp_contract.md`.
