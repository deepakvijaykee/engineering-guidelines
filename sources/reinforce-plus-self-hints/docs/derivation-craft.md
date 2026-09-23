# Derivation Craft — How the Best Work *Derives* a Formulation

*A record of the paper-reading exercise that studied not **what** the literature proposes but **how** it derives — the one specific mathematical move each landmark makes **before** it writes a formula down. A principal researcher reads for the craft first and generates second; this is the reusable inventory of derivation moves, one card per paper, plus the distilled patterns that produced our current `formulation-shortlist.md` LEAD. It is the "how directions are formulated" companion, upstream of both the shortlist (the ranked output) and `combinations-and-connections.md` (the family map). Date: 2026-07-06. Every verdict is cited against the same findings those docs established; no numbers are invented — those quoted are transcribed from our own measurements as recorded in the companions.*

---

## 1. Why this doc

There are two ways to read a related-work pile. The junior way asks *what did they build*, harvests the formula, and re-skins it. The principal way asks *what licensed the formula* — the load-bearing step, usually a single line, where a hard problem (assign credit, estimate a value, cover a mode) is **converted into an easy one** (reweight samples you already have, solve a 1-D dual, train a classifier). The formula is downstream and mostly interchangeable; the **move** is the transferable asset. This doc freezes the moves so we can recombine them deliberately instead of rediscovering them.

Each card carries five fields: **(i) Core move** — the exact mathematical step; **(ii) Key insight** — why it works; **(iii) Borrow-and-improve** — what we take and where we push; **(iv) Reusable pattern** — the move abstracted; **(v) Verdict** — one line against our filter. The filter is four established findings, restated once so every verdict can point at it:

- **F1 — the M-step is already correct.** Sequence-weighting *is* the exact variational M-step, so per-token credit only re-weights which shared-parameter gradients dominate: it buys **variance and convergence speed, never correctness**. Fit-to-$R$ measures the wrong axis.
- **F2 — value LEVELS are strong but implicit / expensive-only; DIFFERENCES are noise.** $V(s)=P(\text{success}\mid s)$ has interventional ceiling $\approx 0.84$, yet every cheap explicit read is exhausted (frozen head $\approx 0.35$, cheap credit models bunch $\approx 0.45$), and the per-token $\Delta V$ is noise.
- **F3 — the group of $K$ rollouts is free interventional MC.** The siblings GRPO already draws form a Monte-Carlo tree; the *level* is readable at branch nodes for free, no head.
- **F4 — the value-drop localizes a decisive, recoverable error** (pre-drop recovery $0.388 \gg$ post-drop $0.119$, $>$ random $0.210$).

The reader will notice the filter is itself a distillation of the cards: F1 is Dayan–Hinton read to its conclusion, F3 is MPO's normalizer plus VinePPO's MC, the escape-hatch is Zhao's weights. That is the point — the craft *produced* the filter.

---

## 2. Per-paper derivation cards

### 2.1 RL-as-VI foundations — where "reward becomes evidence"

| Paper | The one move | What it licenses |
|---|---|---|
| Dayan–Hinton 1997 | reward $\to$ probability, then EM | multiplicative reweight `new ∝ old×reward` |
| RWR (Peters–Schaal 2007) | M-step = weighted regression | $u(r)$ is a free speed/variance knob |
| MPO (1806.06920) | KL-constrained E-step $\to$ exp weight | dual-solved temperature $\eta^\*$; normalizer = value |
| AWR (Peng 2019, 1910.00177) | baseline **inside** the exponent | variance $\downarrow$, fixed point fixed; off-policy |
| Levine (1805.00909) | structured VI pins the dynamics factor | pool by expectation, not log-sum-exp |
| Korbak (2205.11275) | KL-penalty RL $=$ Bayesian inference | name the target $p^\*$, don't max a scalar |

**Dayan & Hinton 1997** — *Using EM for Reinforcement Learning* (Neural Computation).
- **Core move.** Treat a bounded non-negative reward as (proportional to) the probability of a binary "success" event $O$; then $\max_\theta \mathbb{E}_\pi[r]$ becomes $\max_\theta \log p_\theta(O{=}1)$, a **likelihood**, and EM applies. The E-step forms the posterior over trajectories $\propto \pi_\text{old}\cdot r$; the M-step does MLE against it.
- **Key insight.** Once reward is evidence, "improve the policy" is "raise a likelihood," and EM's monotone-improvement guarantee replaces gradient's small steps with **big, safe multiplicative steps** $\pi_\text{new}(a)\propto \pi_\text{old}(a)\,\mathbb{E}[r\mid a]$.
- **Borrow-and-improve.** We borrow the entire reward-as-evidence stance; we improve nothing on the M-step (it is exact) and instead spend the freedom on the E-step's proposal.
- **Reusable pattern.** *Pattern (A) reward-as-evidence / exponential tilt* — the root of the field.
- **Verdict.** This is the origin of **F1**: the reweight *is* the correct update, so credit-correctness was never the open axis. Read-and-set-aside for the M-step; keep the frame.

**Peters & Schaal 2007** — *Reward-Weighted Regression* (ICML).
- **Core move.** Instantiate the M-step as a **weighted maximum-likelihood regression**: fit $\pi_\theta$ to the observed actions with weights $u(r_i)$, a strictly monotone transform of reward.
- **Key insight.** The transform $u$ reshapes the weight distribution — sharper $u$ concentrates mass faster, softer $u$ lowers variance — but because it is monotone it **cannot move the fixed point**; the optimum is where mass collapses onto the best action regardless of $u$.
- **Borrow-and-improve.** We borrow the diagnostic that $u(r)$ is a *free knob*; we improve by recognizing this makes every "clever reweighting" a variance/speed lever, not a new signal — which pre-emptively demotes a whole class of proposals.
- **Reusable pattern.** *Pattern (D) fixed-point-preserving variance/speed levers.*
- **Verdict.** Confirms **F1** operationally: $u(r)$-reshaping tunes the axis F1 says is the only one open, and never the credit. Any entry whose novelty is "a better $u$" is a hedge, not a lead.

**MPO — Abdolmaleki et al. (arXiv:1806.06920)** — *Maximum a Posteriori Policy Optimisation*.
- **Core move.** Pose the E-step as a **KL-constrained** program $\max_q \mathbb{E}_q[Q]$ s.t. $\mathrm{KL}(q\Vert\pi)\le\varepsilon_E$. The non-parametric optimum is $q(a\mid s)\propto \pi(a\mid s)\exp(Q(s,a)/\eta)$, and $\eta$ is recovered by minimizing the **convex dual** $g(\eta)=\eta\varepsilon_E+\eta\log \mathbb{E}_\pi[\exp(Q/\eta)]$ — a 1-D solve. The M-step is a *separate* KL-regularized weighted MLE with its own trust region $\varepsilon_M$.
- **Key insight.** Two things fall out for free. First, the temperature is **not a hyperparameter** — it is *dual-solved* to hit a KL target, per state. Second, the normalizer $\mathbb{E}_\pi[\exp(Q/\eta)]$ evaluated over the **finite sampled action set** *is* the (soft) value / partition function: the sample bag already contains the value.
- **Borrow-and-improve.** We take both. Dual-solved $\eta^\*$ becomes **Group-MPO** (replace GRPO's $\mathrm{std}$-divided z-score with the KL-targeted exp weight over the $K$ rewards, killing the all-same-group $\mathrm{std}\to0$ pathology). The "normalizer-over-the-sample-set is the value" becomes our **F3** in embryo.
- **Reusable pattern.** *Pattern (C) KL-constrained max $\to$ dual-solved temperature* and the **META-PATTERN** (finite sample set = implicit value).
- **Verdict.** Viable as Group-MPO; and the deeper gift is that the value never had to be a *head* — it was always the normalizer of samples you hold. Directly seeds **F3**.

**AWR — Peng et al. 2019 (arXiv:1910.00177)** — *Advantage-Weighted Regression*.
- **Core move.** Put the **advantage** (baseline subtracted) *inside* the exponent: weight $=\exp(A/\beta)=\exp((Q-V)/\beta)$, and fit by regression on replayed off-policy data.
- **Key insight.** Subtracting the per-state $V$ inside $\exp$ rescales the weights by a state-constant, shrinking their dynamic range — **variance down** — without touching the relative ordering that sets the optimum: the fixed point is invariant. The same move makes off-policy replay usable because it tames the weight explosion.
- **Borrow-and-improve.** We borrow baseline-in-exponent as the canonical variance lever and note its *only* non-trivial extension for us is off-policy replay, where the importance ratio stops being $\equiv 1$.
- **Reusable pattern.** *Pattern (D)* again — but now demonstrating the replay corner where a correction term does real work.
- **Verdict.** Pure **F1** variance lever; genuine novelty exists only off-policy (AWR-replay + free pass-rate baseline), and it is ESS-bounded. Marginal hedge, honestly labeled.

**Levine 2018 (arXiv:1805.00909)** — *RL and Control as Probabilistic Inference*.
- **Core move.** Write the trajectory graphical model with optimality variables $p(O_t\!=\!1\mid s,a)\propto\exp r$, then note that *exact* inference is **optimistic** — the backward value $V(s)=\log\int\exp(Q)$ does a log-sum-exp over next states, implicitly assuming the agent controls the stochastic transition. The fix is **structured variational inference**: pin the dynamics factor $p(s'\mid s,a)$ to its true value and optimize only the action posterior, which backs up by **expectation** $\mathbb{E}_{s'}[V(s')]$.
- **Key insight.** In a stochastic world, pooling futures by log-sum-exp is risk-seeking fantasy; pooling by expectation is correct. The uncontrollable factor must be *held fixed*, not inferred.
- **Borrow-and-improve.** This is the licence for reading the free group as an **average** pass-rate (an expectation) and never as an optimistic max over the best sibling — the difference between an honest $\hat V$ and a hallucinated one.
- **Reusable pattern.** *Pattern (E) structured VI pins the uncontrollable factor $\to$ pool by expectation.*
- **Verdict.** Not a formulation but a **guardrail**: it tells us the free-group level (**F3**) must be an expectation, and warns that any max-over-siblings read imports the optimism bug.

**Korbak et al. 2022 (arXiv:2205.11275)** — *RL with KL Penalties is Better Seen as Bayesian Inference*.
- **Core move.** Show that maximizing $\mathbb{E}_\pi[r]-\beta\,\mathrm{KL}(\pi\Vert\pi_0)$ has the closed-form optimum $p^\*(x)\propto \pi_0(x)\exp(r(x)/\beta)$ — a **Bayesian posterior** (prior $\pi_0$, likelihood $\exp(r/\beta)$).
- **Key insight.** The right object is a *named distribution* to match, not a scalar to push to $+\infty$. Pure reward-maximization is degenerate (mode collapse onto a single argmax); distribution-matching to $p^\*$ is well-posed and preserves diversity.
- **Borrow-and-improve.** We adopt "name the target" as the discipline: the E-step's job is to draw from $p^\*\propto\mu\,\psi$, and every proposal method below is judged by how well it hits *that named distribution*, not by a reward number.
- **Reusable pattern.** *Pattern (A)* made explicit as a *target*, plus the meta-discipline that grounds the whole E-step stance.
- **Verdict.** Reframes the entire problem so that **F1** is obvious: since $p^\*$ is fixed and the M-step matches it exactly, the only freedom is *how you sample $p^\*$* — the E-step.

### 2.2 Proposal / sampling-as-inference — where "the sampler is the lever"

| Paper | The one move | What it licenses |
|---|---|---|
| Zhao twisted-SMC (2404.17546) | optimal twist $\psi^\*=V$; incremental weights | weights are the delta-guard; twist can be weak |
| IWAE (1509.00519) / VIMCO (1602.06725) | $K$-sample bound; leave-one-out | the group $=$ multi-sample estimator; LOO $\approx$ RLOO |
| VSMC (Naesseth 1705.11140) | SMC log-normalizer is a VI objective | resampling beats IWAE; ESS is the knob |
| SIXO (2206.05952) | twist $=$ density ratio from a classifier | learn a ranker on $\pm$ labels, not a regressor |
| GFlowNet-TB (2310.04363, 2210.00580) | learn sampler $+$ scalar $Z$ | $Z=$ optimal baseline; no critic |
| AIS / tempering (Neal 2001) | anneal through a temperature path | coverage is scheduling, not value |

**Zhao et al. 2024 (arXiv:2404.17546)** — *Probabilistic Inference in LMs via Twisted SMC*.
- **Core move.** The optimal twist $\psi^\*_t(s_t)=\mathbb{E}_\mu[\text{future potential}\mid s_t]$ is exactly the **value** $V(s_t)$; the intermediate target is $\propto\mu(s_{1:t})\,\psi_t(s_t)$. Crucially, the **incremental importance weights** $w_t=\dfrac{\text{target}_t}{\text{target}_{t-1}\,q_t}$ make the SMC estimator consistent/asymptotically unbiased **for ANY twist** — a wrong $\psi$ only degrades ESS.
- **Key insight.** The twist and the weights split the labor: the twist *steers*, the weights *guarantee*. So the twist may be arbitrarily weak and the target is still correct. Contrastive Twist Learning trains $\psi$ as a **classifier** (contrastive objective), not a value regressor.
- **Borrow-and-improve.** This is the **escape-hatch** from **F2**: F2 forbids a cheap *explicit point-read* of $V$, but a weak *ranking* twist is admissible because the weights carry the unbiasedness. We improve by sourcing the twist from the free group (empirical tree pass-rate) or a contrastive head — the decisive open probe.
- **Reusable pattern.** **ESCAPE-HATCH** (weights/resampling are the delta-guard) — the single most important move in the whole file.
- **Verdict.** *The lead E-step.* Non-delta, level/ranking-consuming, and the only lever audited genuinely open for LLM RLVR. It survives F2 by construction: the extraction wall does **not** kill the E-step.

**IWAE — Burda et al. 2015 (arXiv:1509.00519); VIMCO — Mnih & Rezende 2016 (arXiv:1602.06725).**
- **Core move.** IWAE tightens the ELBO with a $K$-sample bound $\mathcal{L}_K=\mathbb{E}[\log\frac1K\sum_k w_k]$, monotone in $K$. VIMCO supplies the low-variance gradient for discrete latents via a **per-sample leave-one-out** control variate built from the other $K-1$ weights.
- **Key insight.** A *group* of samples is itself an estimator of the evidence; the self-normalized weights are the group-normalized success weights, and the leave-one-out baseline is **structurally RLOO**.
- **Borrow-and-improve.** We borrow "the $K$ group *is* the multi-sample bound." We cannot improve on the bare LOO baseline — it is already RLOO, which sits at the near-ceiling variance corner (**F1**) — so the only new sliver is a **tempered tilt + adaptive-$K$** bound-tightening where the group disagrees.
- **Reusable pattern.** **META-PATTERN** (the finite sample set is the estimator) in its cleanest form.
- **Verdict.** Marginal: the group-as-estimator is foundational (feeds F3), but bare re-weighting reproduces what GRPO/RLOO already compute. Its job is the no-value floor.

**Naesseth et al. 2017 (arXiv:1705.11140)** — *Variational SMC*.
- **Core move.** Show that $\log \hat Z_{\text{SMC}}$ (log of the SMC normalizing-constant estimate) is a **variational lower bound** on the log-evidence; optimizing the proposal to raise it is VI. **Resampling** makes the bound tighter than IWAE for sequential models by pruning dead particles.
- **Key insight.** The sequential structure lets you *reallocate* particles mid-trajectory (resample) instead of committing $K$ independent draws — you spend samples where the posterior mass actually is.
- **Borrow-and-improve.** Resampling is the concrete **ESS fix** that makes a weak free-group twist usable: when the twist collapses the weights, resample rather than accept a degenerate proposal.
- **Reusable pattern.** *Pattern (A)+ESCAPE-HATCH*, sequentialized: the normalizer is the objective *and* the implicit value.
- **Verdict.** Viable as the resampling machinery under the lead E-step; the log-normalizer being both objective and value is MPO's insight re-derived in sequence space.

**Lawson et al. 2022 (arXiv:2206.05952)** — *SIXO: Smoothing Inference with Twisted Objectives*.
- **Core move.** Learn each twist as a **density ratio** $\psi_t(s_t)\approx \dfrac{p(\text{future evidence}\mid s_t)}{p(\text{future evidence})}$ estimated by a **binary classifier** distinguishing target-draws ($+$) from proposal-draws ($-$) — noise-contrastive twist learning.
- **Key insight.** You never regress the value; you *rank* prefixes that lead to evidence against those that don't. Classification is the easier problem, and its logit *is* the log-twist.
- **Borrow-and-improve.** This is the exact recipe for our **contrastive-twist probe**: train a density-ratio head on the free $\pm$ outcome labels the group already provides. The bet — ranking beats the regression that capped at $\approx 0.35$ — is SIXO's thesis transplanted.
- **Reusable pattern.** *Pattern (A)* realized as a *classifier*, not a regressor — the practical face of the escape-hatch.
- **Verdict.** Viable: gives the lead E-step a concrete, cheap twist source that dodges **F2** (a ranker, not an explicit $\hat V$). This is the RUNNING probe.

**GFlowNet / Trajectory-Balance — Hu et al. 2023 (arXiv:2310.04363), Malkin et al. 2022 (arXiv:2210.00580).**
- **Core move.** Learn a forward sampler $P_F$ and a **single scalar** $\log Z$ (the partition function) so that $Z\prod_t P_F(s_{t+1}\mid s_t)=R(x)\prod_t P_B(s_t\mid s_{t+1})$; the sampler is trained to draw $\propto R$. Malkin 2210.00580 proves this training *is* variational inference (minimizing a divergence to the target).
- **Key insight.** One global scalar $Z=\mathbb{E}_\mu[\psi]=V(x)$ **is the optimal constant baseline** — no per-state critic is needed, and the objective is off-policy stable (any behavior policy supplies valid trajectories).
- **Borrow-and-improve.** We take "scalar $Z$ = optimal baseline, no critic." We cannot fix its structural flaw: it generates **biased data** (no $\mu/q$ importance correction), which is precisely what the SMC weights exist to guard.
- **Reusable pattern.** *Pattern (B)* with the baseline collapsed to a single learned scalar.
- **Verdict.** Marginal / dominated: elegant and F3-friendly, but **it lacks the delta-guard**, so §2.1's twisted-SMC strictly dominates it for our unbiasedness requirement.

**Neal 2001** — *Annealed Importance Sampling* (Statistics & Computing); tempering.
- **Core move.** Bridge an easy distribution $p_0$ to the target $p_T$ through intermediate tempered distributions $p_\beta\propto p_0^{1-\beta}p_T^{\beta}$, accumulating importance weights along the path.
- **Key insight.** Whether you can *cover* high-reward modes is set by the **annealing schedule** — a design choice — not by any value estimate. Coverage is a scheduling problem.
- **Borrow-and-improve.** We borrow "coverage = schedule" to build the **tempering + closed-form logit-ratio** E-step: a tempered proposal $q\propto\pi^{1/T}$ shares logits with $\pi$, so its IS weight is analytic — no value anywhere.
- **Reusable pattern.** *Pattern (A)* run as a **temperature dial** rather than a fixed tilt.
- **Verdict.** Viable as the value-free coverage/rescue floor: it survives **F2** by never reading $\hat V$, and it is the honest baseline the value-based leads must beat.

### 2.3 Credit-derivation — where the field reached for the difference (and mostly hit noise)

| Paper | The one move | What it licenses |
|---|---|---|
| HCA (1912.02503) | hindsight ratio $P(a\mid s,O)/P(a\mid s)$ | inverse/discriminative credit $=$ our $I^\*$ |
| CCA (2011.09464) | action-independent future baseline | separate luck from skill, unbiased |
| PRIME (2502.01456) | implicit reward $\beta\log(\pi_\phi/\pi_\text{ref})$ | cumulative $=$ LEVEL, per-token $=$ $\Delta$ |
| VinePPO (2410.01679) | per-step MC value | the LEVEL is strong; the critic is the weak link |
| RUDDER (1806.07857) | return decomposition | redistributed reward $=\Delta V$ |

**Harutyunyan et al. 2019 (arXiv:1912.02503)** — *Hindsight Credit Assignment*.
- **Core move.** Condition on the *outcome* and form the **hindsight ratio** $h(a\mid s,O)/\pi(a\mid s)$ — how much more likely an action was, given that a particular future occurred. This ratio is our $e^{I^\*}$.
- **Key insight.** Credit can be estimated **inversely / discriminatively** (predict the action from state-and-future) rather than by forward-modeling the future — a classifier, not a generator.
- **Borrow-and-improve.** We keep the discriminative framing (it seeds the contrastive twist) but reject the object: the *ratio* $h/\pi$ is a **difference in log space**, $\Delta\log V$.
- **Reusable pattern.** Discriminative-not-generative — but here spent on a *difference*.
- **Verdict.** Dead as a credit signal (**F2**: the difference is noise; for language, estimating $h$ needs an expensive forward state-model anyway). The discriminative *style* survives, redirected into the twist.

**Mesnard et al. 2020 (arXiv:2011.09464)** — *Counterfactual Credit Assignment*.
- **Core move.** Subtract a **future-conditional baseline** $b(s_t,\Phi_t)$ where $\Phi_t$ is a future statistic made **independent of the action** given the state (via an information bottleneck). Because $\Phi\perp a_t\mid s_t$, the baseline cannot bias the gradient; it only cancels exogenous "luck."
- **Key insight.** You can condition on the future to reduce variance *and* stay unbiased — as long as the conditioning quantity is action-independent. That constraint is the whole trick: it separates **luck from skill**.
- **Borrow-and-improve.** We borrow "action-independent future baseline from the free group" (CCA-over-the-group, no head). We cannot lift it past its corner.
- **Reusable pattern.** *Pattern (D)* with a future-conditional (rather than reward-only) baseline.
- **Verdict.** Marginal: unbiased and free, but it lives in the **near-ceiling variance corner** RLOO already occupies (our CCA probe read $+0.02$–$0.04$ vs RLOO's $+0.105$, and marginally *hurt*). A hedge, not a lead.

**Cui et al. 2025 (arXiv:2502.01456)** — *PRIME: Process RL through Implicit Rewards*.
- **Core move.** Define the implicit per-token reward $r_t=\beta\log\dfrac{\pi_\phi(y_t\mid y_{<t})}{\pi_\text{ref}(y_t\mid y_{<t})}$. The **cumulative** $\sum_{t'\le t}r_{t'}=\beta\log(\pi_\phi/\pi_\text{ref})$ is a **LEVEL** (log-odds-shaped); the **per-token** $r_t$ is the **analytic difference**.
- **Key insight.** One object yields both a level and a difference for free — but training it with **BCE against the outcome** turns the level into log-odds-of-success and makes the per-token signal a $\Delta\log$-odds, which **over-credits the saturated tail** (where the model is already confident and the derivative of the logistic is tiny).
- **Borrow-and-improve.** We keep the *cumulative level* as a supervisable quantity (Level-supervised PRIME: does a *trainable* log-ratio head, fed free-group MC-$\hat V$ levels, break the $\approx 0.45$ cap?). We reject the *per-token difference* it emits.
- **Reusable pattern.** The level/difference split — the cleanest statement of why **F2** cuts one way for levels and the other for differences.
- **Verdict.** Level supervisable (marginal, an open cap question); per-token $\Delta\log$-odds dead (**F2** noise). PRIME *is* the extraction wall seen from the cheap-difference side ($\approx 0.45$).

**Kazemnejad et al. 2024 (arXiv:2410.01679)** — *VinePPO*.
- **Core move.** Replace the learned critic with a **Monte-Carlo per-step value** $\hat V(s_t)=\frac1N\sum R(\text{rollout from }s_t)$ — a **LEVEL**, estimated by intervention.
- **Key insight.** The MC value is strong and the *learned critic is the weak link* — a critic barely beats a constant, while MC localizes credit well. The bottleneck was never the estimand, only the estimator.
- **Borrow-and-improve.** This is the direct antecedent of **F3**: re-read the MC value not as an expensive dedicated pass ($\approx 9\times$, over our $3\times$ killer) but as the **free-group level** we already pay for, spent adaptively only at sparse forks.
- **Reusable pattern.** **META-PATTERN** — the sample bag is the value; the head was the mistake.
- **Verdict.** The *estimand* is viable (level, **F2**-safe; free under **F3**); the *naive cost* is dead. The lead is VinePPO's MC re-read as the free group.

**Arjona-Medina et al. 2018 (arXiv:1806.07857)** — *RUDDER*.
- **Core move.** Train an LSTM $g$ to predict the return from a prefix, then redistribute reward as the **contribution** $g(s_{\le t})-g(s_{\le t-1})$.
- **Key insight.** Return decomposition turns a delayed scalar into dense per-step signal — but that per-step signal is exactly $\Delta g = \Delta P(\text{success}\mid\text{prefix})=\Delta V$.
- **Borrow-and-improve.** Nothing to borrow that PRIME does not do more cheaply: a learned log-odds head reads $V$ at the same level ($\approx 0.33$) and differences it at $\approx 0.45$.
- **Reusable pattern.** *Pattern (B)* misapplied to emit a *difference* — the canonical dead end.
- **Verdict.** Dead, twice over (**F2**: a $\Delta V$ consumer; and **dominated by PRIME**'s cheaper additive-in-log-odds form).

---

## 3. The recurring patterns — the distilled craft

Across nineteen derivations, the moves reduce to five patterns plus two meta-moves. This table *is* the transferable inventory.

| | Pattern | The move | Where it came from |
|---|---|---|---|
| A | **reward-as-evidence / exponential tilt** | make reward a probability; the target is $p^\*\propto\mu\exp(r/\beta)$ | Dayan–Hinton, Korbak, Levine |
| B | **EM split** | E proposes a non-parametric target (reweighted samples); M projects by weighted regression — **all credit lives in the E-step** | RWR, MPO, AWR |
| C | **KL-constrained max $\to$ dual-solved temperature** | replace a tuned $\eta$ with a 1-D convex dual hitting a KL target | MPO |
| D | **fixed-point-preserving levers** | baseline-in-exponent, $u(r)$ reshaping, action-independent baseline — variance/speed only | RWR, AWR, CCA |
| E | **structured VI pins the uncontrollable factor** | fix the dynamics; **pool futures by expectation, never log-sum-exp** | Levine |

**Pattern B is the load-bearing one.** Every foundation splits the problem the same way: a non-parametric E-step reweights the samples into a target, and a parametric M-step regresses onto it. Since the M-step is exact (**F1**), *all* of a method's identity is in *how it forms the E-step target*. This is why "a new credit formula" is the wrong search — the credit was always the reweighting, and the reweighting was always correct.

**META-PATTERN — the finite sample set IS the implicit value.** MPO's normalizer over the sampled actions, IWAE's $K$-sample bound, VSMC's log-$\hat Z$, and VinePPO's MC estimate are the *same object*: a bag of rollouts you already hold reads out an implicit value with **no explicit $\hat V$ head**. This is our **F3**, and it is the escape from **F2**'s extraction wall — F2 forbids a cheap *explicit* read of $V$, but a rollout is the only thing that reads out an *implicit* value, and the group is a bag of rollouts already paid for.

**ESCAPE-HATCH — the weights/resampling are the delta-guard.** Zhao's incremental weights (and VSMC's resampling) make the estimator unbiased for **any** twist; a weak twist costs only ESS, never correctness. Three consequences chain: **(1)** a *ranking* twist (SIXO's classifier, an empirical tree pass-rate) is admissible where a *regression* head is not; **(2)** F2's "value is unreadable cheaply" is therefore **not fatal to the E-step**, only to the M-step credit head; **(3)** the honest failure mode is not bias but ESS collapse — which resampling, not a better value, repairs. This single move is why the E-step lever survives the filter that kills every difference-consumer.

Two patterns are notably *absent* by the filter's hand: there is no viable "read the pivotal token off a finished rollout" move (observation $\ne$ intervention), and no viable "learn a cheap explicit $\hat V$" move (extraction is expensive-only). The craft that survives is entirely the E-step / sample-re-spending craft.

---

## 4. How the craft mapped to our problem

Our setting is RLVR with a **binary verifier reward**. Trace the patterns through it. Reward-as-evidence (**A**) gives the target $p^\*\propto\mu\cdot\mathbb{1}[\text{correct}]$. The EM split (**B**) says the M-step is a weighted regression onto that target — which, for a binary reward, *is* STaR / rejection-sampling fine-tuning: **frozen and exact** (F1). So Patterns C and D — the dual-solved temperature and the fixed-point-preserving levers — are all that is left on the M-step side, and they buy only variance and convergence speed (Group-MPO, tempered tilts, baseline-in-exponent): worthwhile hedges, never a lead. The lead has to be the **E-step**, and the META-PATTERN tells us where its value comes from: not a head (extraction is expensive-only, F2) but the **free group** — the $K$ rollouts as MPO's normalizer / VinePPO's MC / IWAE's bound, read as a *level* by Levine's expectation-pooling (E), never an optimistic max. The ESCAPE-HATCH then makes that value *usable despite being weak*: a twist sourced from an empirical tree pass-rate (F3) or a SIXO-style contrastive classifier on the free $\pm$ labels steers the sampler, and Zhao's incremental weights guarantee the M-step stays unbiased regardless of how coarse that twist is — so **ranking success-vs-failure prefixes, not regressing $V$, is the open probe** (the bet that ranking beats the regression that capped at $\approx 0.35$). And the same free-group tree does double duty: the value-drop it exposes on failures (F4: $0.388$ pre-drop $\gg 0.119$ post) localizes the broken link for the M-step *and* marks where to resample for dead-prompt rescue in the E-step. That paragraph — reward-as-evidence, EM split with a frozen M-step, the group as the implicit value, a contrastive/empirical twist guarded by importance weights — **is** the derivation of the `formulation-shortlist.md` LEAD ("free-group-tree interventional level: two uses, one tree" and its twisted-SMC E-step). The shortlist is the output; this doc is the craft that generated it, and the reason we trust it is that every one of its moves is a landmark's load-bearing step, transplanted with its guarantees intact.
