# Research evidence pack

For repositories that produce experimental claims. It governs how experiments
are designed, run, and reported so results mean what they say. Use with
`core.md`; the code packs apply to the experiment code itself.

## Before running

- **E1 Preregister confirmatory runs.** Before a claim-producing run, write
  down the question, the strongest rival explanation, the frozen config (seeds,
  steps, evaluation set, budgets), the changes that separate your hypothesis
  from the rival, a numeric decision rule, explicit exclusions, and a stop rule
  that forbids rescuing a failed arm. Lock in every setting that affects
  behavior before seeing outcomes: set each value explicitly in the run config
  and record the exact config actually used rather than relying on code
  defaults. Label exploratory probes clearly and never promote them after the
  fact into confirmatory claims.
- **E2 Run a positive control first.** Reproduce a previously demonstrated
  result on the same harness before launching the new experiment grid; if it
  fails, stop and fix the harness. Keep orthogonal layers separate (model, data
  or retrieval, runtime, and adapter or harness) so an integration or harness
  bug is fixed rather than mistaken for a verdict on the underlying method or
  tool. *Why:* a sweep on a broken harness produces plausible curves that mean
  nothing.
- **E3 Know the trivial baseline of every metric.** Compute what an all-zeros,
  majority-class, or constant predictor scores before interpreting results.
  *Why:* 93.75% token accuracy turned out to be the all-zeros predictor.
- **E4 Validate your measurement tool.** Check any verifier, probe, value
  estimate, or judge against ground truth before trusting its numbers.
  - For LLM-as-judge evaluators, compute deterministic facts in code, put
    decisive facts first and reference material last, and judge with a
    different model family from the system under test. Because evaluated
    outputs can inject instructions, enforce read-only isolation by removing
    write, shell, and unneeded network tools and confining any file reads to
    the evaluated artifact or workspace via sandbox permissions (never shell
    allow-lists or prompts alone), and include prompt-injection probes
    alongside ground truth.
  - Abort or mark the run `invalid` on missing evaluator setup. On per-item
    unparseable judge or verifier output or contradictory verdicts (a pass
    paired with a blocking error), abort or record an explicit evaluator
    error—never silently passing or substituting a `0` model score. Report the
    evaluator-error rate and scored count over the full set (plus worst-case
    lowest/highest bounds for bounded metrics), mark the run `invalid` if
    errors exceed a preregistered limit or could flip the preregistered
    decision, and report per-item consistency and judge dissent rather than
    collapsing them into one average. *Why:* a headline correlation of `+0.42`
    flipped to `−0.22` after two verifier bugs were fixed.
- **E5 Check reachability.** Confirm the model can produce the target behavior
  at all before optimizing for it.

## Designing comparisons

- **E6 Measure real improvement as a paired difference against a matched
  control.** Compare against a control sharing the checkpoint, seeds, prompts,
  step count, save-and-reload path, and evaluator (a learning-rate-zero branch
  is a strong default for training). Report per-seed paired effects with an
  uncertainty interval. Never use before-vs-after numbers or the training
  reward curve as proof of efficacy. *Why:* online verifier reward gained 5–12
  points while held-out efficacy dropped 4 points.
- **E7 Match compute across arms.** Keep rollouts, optimizer updates per
  rollout, and evaluation budget equal; plot against the absolute
  optimizer-update count; use common random numbers across arms where possible.
  *Why:* a headline credited to one ingredient actually compared four optimizer
  passes per batch against one.
- **E8 One ingredient per claim.** Give each claimed ingredient an ablation arm
  that removes only it. Check it in code: resolve each arm's complete config
  from the same frozen inputs and reject the comparison if arms differ in
  anything besides the declared ingredient.
- **E9 Use a fixed evaluation set.** Evaluate all arms on one fixed evaluation
  set with its own seeded RNG, disjoint from training. Strip synthetic
  evaluation tells (marker prefixes, unreset metadata counters) that let a
  system shortcut the task, pre-probe environment setup under the evaluated
  credentials before running, and prefer interventional checks (perturbing the
  cause and observing the response) over pure observational correlation.
  Evaluate the final checkpoint explicitly, and compute "final" from each run's
  last completed step rather than the highest step reached by any run.
- **E10 Use enough seeds and enough horizon.** Run three or more seeds (or
  label the result exploratory), run long enough for the reference baseline to
  finish, and record why each setting was chosen. One-step runs test plumbing,
  not learning.

## Reporting and records

- **E11 Record a clear outcome against the preregistration.** End each
  confirmatory run with an outcome note (`passed`, `failed`, or `invalid`)
  linked to the code commit and preregistration. Verify experiment code against
  the preregistration and evaluation protocol in both directions before
  accepting a result, scrutinizing any added, removed, or altered exclusion,
  any relaxed or shifted threshold, and any dropped or narrowed metric
  (weakening or cherry-picking a rule lets a run pass by construction). Before
  running, resolve any disagreement deliberately with the owner; once a
  confirmatory run starts, any divergence between implementation and
  preregistration makes the run `invalid`—never edit the preregistration after
  the fact to match the code.
- **E12 Keep every run visible.** Report failed, excluded, restarted, and
  insufficient-evidence runs at seed level. Give any retry a new run ID instead
  of replacing the failure; never add post-result exclusions or change stopping
  rules.
- **E13 Save the raw data behind every claim, especially positive ones.** Keep
  the command, seeds, hardware, config, metrics, evaluation records, and a
  failure gallery next to the claim. Re-run any reproducible or published claim
  unchanged from a committed snapshot in a fresh environment matching the
  recorded dependencies; label results that relied on uncommitted or locally
  cached code, data, or packages as local-only. *Why:* the only saved raw data
  in one project was a null result, and a headline number could no longer be
  reproduced.
- **E14 Label claims by their evidence.** Mark each claim as derived, measured,
  weakly measured, or hypothesis; keep retracted claims visible with a note
  pointing to the update rather than deleting them.
- **E15 Toy results are hypotheses.** Move from toy setups to real tasks before
  making claims; results that depend on a privileged input or cheat unavailable
  in real use prove possibility, not transfer. *Why:* a method scoring `0.81`
  on a toy task dropped to `0.08` on the real task.

## Research process

- **E16 Close questions before opening new ones.** Settle the current lead with
  the cheapest decisive experiment before writing more theory, docs, or
  directions. *Why:* one project reached 78 words of docs per line of
  experiment code, with three docs naming three different leads.
- **E17 Treat prior summaries as leads; start from primary sources and raw
  data.** Re-derive numbers and check claims against primary sources, raw data,
  and raw failure traces rather than relying on digested notes, abstracts, or
  AI-written summaries. Guard against hypothesis-biased searches across
  literature, datasets, and failure traces: ask whether the opposite finding
  could have appeared in your query, enumerate the relevant population
  neutrally before sampling or attributing causes, inspect delegates' actual
  queries and filters, and disclose missing coverage that could flip the
  conclusion. Keep choosing hypotheses separate from implementing one agreed
  experiment, and challenge the experimental frame for naive assumptions,
  wishful thinking, or missing domain context before committing compute.
- **E18 The evaluator owns measurement.** Keep evaluation seeds, data order,
  budgets, and leakage checks inside an evaluation harness that experiment code
  cannot alter, and enforce leakage checks in code and tests.
- **E19 Check novelty before investing.** Before building on a new method idea,
  search the literature and released code for it and its closest variants;
  record a rediscovery honestly rather than claiming a new contribution.
