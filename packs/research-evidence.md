# Research evidence pack

For repositories that produce experimental claims. It governs how experiments
are designed, run, and reported, so that a result means what it says. Use with
`core.md`; the code-level packs apply to the experiment code itself.

## Before running

- **E1 Preregister confirmatory runs.** Before a confirmatory or
  claim-producing run, write the question, the strongest rival explanation, the
  frozen configuration (seeds, steps, evaluation cohort, budgets), the
  interventions that discriminate the explanations, a numeric decision rule,
  explicit exclusions, and a stop rule that forbids rescuing a failed branch.
  Fix behavior-affecting choices before outcomes are seen, setting every
  behavior-affecting value explicitly in the run's configuration and recording
  it as consumed rather than relying on code defaults. Label exploratory probes
  exploratory and never promote them retroactively to confirmatory claims.
- **E2 Positive control first.** Reproduce a previously demonstrated result
  under the same harness before running the new matrix; if it fails, stop and
  fix the harness. *Why:* a matrix run on a broken harness produces plausible
  curves that mean nothing.
- **E3 Know the trivial value of every metric.** Compute what an all-zeros,
  majority-class, or constant predictor scores before reading a result. *Why:*
  93.75% token accuracy turned out to be the all-zeros predictor.
- **E4 Validate the instrument.** Check any oracle, probe, value estimate, or
  judge against ground truth before trusting a number it produces. *Why:* a
  headline correlation of +0.42 became −0.22 once two instrument bugs were
  fixed.
- **E5 Check reachability.** Confirm the model can produce the target behavior
  at all before optimizing for it.

## Designing comparisons

- **E6 Efficacy is a paired difference against a matched control.** Compare
  against a control that shares the checkpoint, seeds, prompts, step count,
  save-and-reload path, and evaluator (for training, a learning-rate-zero branch
  is a strong default). Report per-seed paired effects with an interval. Never
  use before/after or the training-reward curve as efficacy. *Why:* online
  verifier reward gained 5–12 points while held-out efficacy was −4.
- **E7 Match compute across arms.** Equal rollouts, optimizer updates per
  rollout, and evaluation budget; plot against the absolute optimizer-update
  index; use common random numbers across arms where possible. *Why:* a headline
  attributed to one ingredient compared four optimizer passes per batch with
  one.
- **E8 One ingredient per claim.** Each claimed ingredient has an ablation arm
  that removes only it. Check it mechanically: resolve each arm's complete
  behavior-affecting configuration from the same frozen inputs and reject the
  comparison if the arms differ in anything but the declared ingredient.
- **E9 Fixed evaluation.** A fixed evaluation cohort with its own seeded
  randomness, disjoint from training, shared by all conditions; evaluate the
  final state explicitly and aggregate "final" as the last row per run, not the
  global maximum step.
- **E10 Enough seeds and enough horizon.** Three or more seeds, or label the
  result exploratory; run long enough for the reference baseline to finish, and
  record why each configuration was chosen. One-step runs are plumbing checks.

## Reporting and records

- **E11 Typed outcomes against the preregistration.** Each confirmatory run
  ends with an outcome note: passed, failed, or invalid (not tested), with
  source and preregistration identities. Mismatches between implementation and
  preregistration are defects, not post-hoc fixes.
- **E12 Everything stays visible.** Failed, excluded, restarted, and
  insufficient-evidence runs remain reported at seed level. A retry has a new
  identity and never replaces the failure; no post-result exclusions or changed
  stopping rules.
- **E13 Save the raw data behind every claim, especially the positive ones.**
  Command, seeds, hardware, configuration, metrics, evaluation records, and a
  failure gallery sit next to the claim. A claim meant to be reproducible or
  published is re-run, unchanged, from a committed source snapshot in a freshly
  built environment matching the recorded dependencies; results that depended on
  uncommitted or locally cached code, data, or packages are labeled local-only.
  *Why:* the only saved raw data in one project was a null result, and a
  keystone number could no longer be reproduced.
- **E14 Grade claims by their evidence.** Mark each as derived, measured,
  weakly measured, or hypothesis; keep retractions in place with forward
  pointers rather than deleting them.
- **E15 Toy results are hypotheses.** Climb the ladder from toy to real before
  claiming; results that depend on an oracle or privileged component establish
  possibility, not transfer. *Why:* a method scoring 0.81 on a toy scored 0.08 on
  the real task.

## Research process

- **E16 Close questions before opening new ones.** Settle the current lead with
  the cheapest decisive experiment before adding theory, documents, or
  directions. *Why:* one project reached 78 words of documentation per line of
  experiment code, with three documents naming three different current leads.
- **E17 Prior AI-written summaries are leads, not authorities.** Re-derive from
  sources and data. Keep the research loop (choosing hypotheses) separate from
  the implementation loop (building one agreed experiment).
- **E18 The evaluator owns measurement.** Seeds, data order, budgets, and
  leakage rules belong to an evaluation harness the experiment code cannot
  alter, and leakage is blocked mechanically and tested.
- **E19 Check novelty before investing.** Before building on a new method
  idea, search the literature and released code for it and its closest
  variants; record a rediscovery as such, not as a contribution.
