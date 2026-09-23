# irtenhancedcispo guideline corpus: condensed findings

Evidence report on the irtenhancedcispo guideline corpus (its CLAUDE.md,
coding protocols, redesign documents, audits, issue log, review skills, and
hooks), read in full. Source paths are relative to that repository; frozen
copies live under
`sources/irtenhancedcispo/` in this repo.

Evidence tags: **OBS** = failure observed in that codebase; **ASP** = stated
in a redesign spec or protocol but never proven there.

## Headline facts

- `docs/redesign/coding_protocol.md` is a portable copy of
  `docs/coding_protocol/coding_protocol.md` (same rules, ~72KB, concrete
  examples swapped for templates). The process was carried forward, never
  slimmed.
- Measured in `irt_grpo/` (~24k lines): 169 `is None`, 370 `is not None`,
  398 `Optional[`, 19 `isinstance(`, 0 `hasattr(`, 2 `getattr(`. Roughly one
  None-comparison per 45 lines, one per 26 counting `Optional`. The
  syntactically bannable hacks were driven to ~zero; the guard form that
  needs type-tracing grew instead.

## Candidate guidelines

### General

| ID | Rule | Evidence |
|---|---|---|
| G1 | One owner per mutable fact; the owner also serializes it. | OBS: structural audit ROOT 1 (a field owned in one class, written in another; six back-refs to two roots); catalogue A2 (six methods in three classes mutate one state graph); a cache with three writers and a dead reconcile path. `CLAUDE.md` already stated "one writer" and was violated anyway. |
| G2 | Construct complete; a value every caller has is required, not `Optional` with internal back-fill; `Optional` only at real external boundaries. | OBS: audit ROOT 2 (framework-forced lazy wiring leaked as `Optional`, consumers re-checked it and fabricated empty tensors). Protocol "define errors out of existence" states the rule; it did not hold without enforcement. |
| G3 | Give domain concepts types; no truthiness on non-bools; routes/phases/uncertainty as enums or dataclasses. | OBS: audit ROOT 3 (~455 truthiness sites, "one disease"); `if x` on `frozenset|None`; one name carrying four meanings of "uncertainty". Trap: frozen dataclasses holding tensors need `eq=False`. |
| G4 | Resolve run modes once into a typed plan; don't re-derive gates from raw config per call; no flag arguments. | OBS: audit ROOT 6 (gates recomputed from raw config several times per pass); found only by an independent second-model pass. |
| G5 | Pass data via arguments and returns, not scratch fields written by one method and read by another. | OBS: catalogue A3 (`_last_*`/`_cached_*` fields bridging forward→loss; stashes relying on framework call order). |
| G6 | Validate once at the boundary (including cross-field constraints) and fail loud; inside, trust types; a check earns its line only by turning silent failure loud. Enumerate a value's real producers; an input no producer emits needs no guard. Use `raise`, not `assert`. | OBS both directions: nine silently-defeating configs shipped (a frequency of 0 disabled every dependent mechanism; a cap below a step multiple floored to 0) while impossible-input guards piled up inside. Protocol discipline gate; `GENERALIZED_AUDIT_RULES.md` H2. |
| G7 | Abstractions pass the deletion test; one adapter = hypothetical seam; non-spec features are opt-in leaves, default off; named presets over flag soup. | OBS: ~80 lines of method kernels became 24k lines, 96 classes, 99 config fields, 2⁵ mostly-untested flag combinations (`LESSONS.md`; catalogue A5, E2, E3). |
| G8 | No backward-compat shims in research code; migrate all call sites in one change; regenerate artifacts. Exceptions: a named live run; third-party version handling. | OBS: ~75 lines rejecting retired config keys (catalogue E3). |
| G9 | Comments state invariants or cite the spec; no review history; a stale comment is a bug. | OBS: several comments and `CLAUDE.md` described a mechanism that did not exist; a contract doc said "at train end" for a per-batch reduce. |
| G10 | Evidence must match the claim type: quantity→measurement, "all callers"→enumeration, library behaviour→read the pinned installed source. | OBS: a false claim about a framework's extension contract propagated unchecked and would have pinned an EOL version; caught only by reading the wheel (`LESSONS.md`). |

### LLM-training code

| ID | Rule | Evidence |
|---|---|---|
| T1 | Collectives live behind one small distributed surface; never gate a collective on a rank-local condition; all ranks issue the same collectives in the same order, dtype and trailing shape; convert local facts to a rank-consistent decision first; a rank-local error becomes an all-rank raise. | OBS: catalogue B2 (a model forward ran only on ranks with candidates; under sharded params the all-gather diverges and hangs). `ddp_contract.md` INV-2/4/5/9; runbook: "triage the diverging decision, not the hanging collective". |
| T2 | All-reduce sums and counts, never pre-averaged means; exact counts (int64, or fp64 when packed); with unequal per-rank rows, the loss normalizer is global. | OBS: a pre-averaging regression passed every test (no DDP parity test). ASP: framework loss divides by a per-process item count, which biases the gradient under per-rank replay. |
| T3 | Prefer reducing sufficient statistics and running the same deterministic fit on every rank over rank-0 compute + broadcast; add a cross-rank state-hash tripwire. Only for small deterministic fits. | OBS: five ordered broadcasts, a constant-true branch that would deadlock if false; a design doc had defended the rank-0 pattern. |
| T4 | DDP tests run ≥2 real processes on disjoint data and assert identical counters/state across ranks. | OBS: `ddp_contract.md` testing section; the missing parity test above. |
| T5 | Hot path free of host syncs (`.item()`, `.tolist()`), diagnostic collectives, full-bank recomputes; accumulate on device, reduce once per log step; measure before optimizing. | OBS: ~10 `.item()` and ~8 collectives per generation, mostly logging (catalogue B3; audit hot-path list). |
| T6 | Explicit dtype islands: cast from the bf16 policy at the boundary; small-denominator stats in fp64; stored logprobs fp32; non-finite is fatal with step/rank/op/shape context. | OBS: code correct only because a model happened to be fp32 (catalogue D4). The numerical envelope was one area the audit rated well defended. |
| T7 | Checkpoints are atomic over the whole artifact set (temp dir, fsync, rename); required parts are required; `schema_version` and every field written with explicit nulls; never infer meaning from key presence; decode and validate before mutating; persist config and diff it on resume with default-deny; world size is a field; persist named state (cursors, gates, all RNG) verbatim. | OBS: framework files written before project state, so a crash leaves a resumable-looking directory that silently grafts fresh state onto a later policy; bare `torch.save`; keys written only when non-None; 1 of 99 state-shaping fields diffed on resume. |
| T8 | Framework coupling confined to one adapter with minimal private overrides; never override or shadow-copy the loss; change the batch contract it consumes; pin the whole stack; contract-test signatures and behaviour against installed source. | OBS: six private overrides, two already drifting; ~5 silent mirrors of framework internals held by a version pin; a framework utility silently dropped tail rows; load-bearing behaviour lived in downstream libraries (checkpoint order, sampler, DCP). |
| T9 | Validate the framework-config join at startup; fail, don't warn. | ASP, version-specific examples: metadata columns stripped unless disabled; accumulation steps must match generation steps; framework checkpoint rotation racing project retention; "load best model" restoring only the policy; custom sampler requires single-process loading; loss-mask knobs pinned deliberately. |
| T10 | Every soft fallback, rollback or skipped update increments an always-emitted, checkpointed counter; a failed diagnostic clears its value and emits a failure flag rather than re-publishing stale data. | OBS: no skipped-step counter anywhere; a failing diagnostic kept re-publishing stale values and looked healthy; a configured behaviour silently re-frozen with no metric. |
| T11 | Separate metric producers from sinks; diagnostics never change training decisions. | OBS: a metrics callback reached into ~8 private fields across 4 objects (audit ROOT 5). |
| T12 | Tests name the mutation that fails them; deterministic fault injection at the exact line; goldens captured before the change; realistic shapes (non-contiguous/duplicate ids, ragged lengths); tests tracked in git; collected-test count checked against the gate. | OBS: a partial test subset served as "the gate" for weeks while hundreds sat uncollected; tests lived in a gitignored tree; ~9 tests exercised replaced prototypes. |
| T13 | Join by stable id, never incidental sort order; fingerprint data and scoring artifacts (content, gold, verifier version); union sharded eval files rather than picking one. | OBS: two sort orders coincided only for numeric ids; a "best file" selector silently dropped task shards. |
| T14 | Determinism as an operations tool: same-stream seeded sampler on every rank, resume-stable order; replay a spike from the last checkpoint (identical → code/data; divergent → possible silent data corruption). | ASP: DDP operations runbook. |

### RL-for-LLM training code

| ID | Rule | Evidence |
|---|---|---|
| R1 | Capture raw per-row rewards and prompt ids at reward time via one sink; never reconstruct them from advantages (group-centred advantages make unanimous groups indistinguishable). | ASP, grounded in framework behaviour. |
| R2 | Baselines must not depend on the scored action: leave-one-out with the (G−1) divisor; cross-step baseline state is read before it is updated with the current group. | Catalogue §6 verified-correct items; audit rule M3; DDP contract ordering of the EMA reduce after advantage computation. |
| R3 | If anything reads group structure, keep whole groups on one process (`per_device_batch % G == 0`) and contiguous; don't re-encode the stride assumption in several places. | OBS: stride assumption independently re-encoded twice (catalogue D1). |
| R4 | Off-policy/replay rows store full logprob provenance verbatim at collection in fp32 (behaviour/old, sampler, backend ratio, reference if β>0); missing `old_logps` raises, never silently falls back to on-policy; be explicit about ratio units (ρ vs log ρ) and one-sided vs symmetric clipping. | OBS: replay rows would become silently on-policy if old logprobs were absent (framework detach fallback), averted by one unasserted line; a one-sided raw-ratio cap applied as a symmetric log-ratio test. |
| R5 | Budget replay by tokens, not rows; deterministic eviction; replayed rows never feed online estimators or the fresh store. | OBS: a row cap implying ~256 GB/rank of stored logprobs at long completions; disjoint fresh/replay stores noted as done right. |
| R6 | Change advantages through the framework's output contract; keep the inner optimizer (clip/CISPO/GSPO loss) a black box. | OBS: a loss override shadow-copied the framework's normalizer logic. |
| R7 | Curriculum/samplers exclude held-out evaluation items from training, not just mask them at eval. | OBS: no training path excluded held-out items until a later fix. |
| R8 | Monitoring signals report; they never gate selection or weighting (feeding them back makes them Goodhart-able). A control loop is its own mechanism. | ASP (audit rules M5, design §20); OBS: an importance weight meant as diagnostic was applied to the gradient. |
| R9 | Check divisibility and floors of config-derived budgets against step and group sizes; floor-to-zero silently disables a mechanism. | OBS: a replay cap computed as `(cap // k) * k` became 0. |
| R10 | The verifier is deterministic and versioned; its version is part of the data fingerprint; unparseable answer → reward 0 with a counted category; missing gold is fatal. | ASP (design §13); OBS: a multiple-choice exclusion was only warn-only. |
| R11 | The eval path must not mutate training state (framework eval may route through the training generate-and-score path and advance clocks or leak rows). | ASP, grounded in framework source. |

Gap: almost nothing on KL or entropy (only: under replay with β>0, stored
reference logprobs imply no reference-model sync; loss-mask and
entropy-quantile knobs change loss semantics and must be pinned).

## Why the guidance failed

1. **Per-diff judgement vs accumulation.** Every rule, checklist and reviewer
   evaluated one change; each added guard was locally defensible. The
   protocol named "net-deletion accounting" but nothing measured it. Many
   fixes were themselves new guards.
2. **Bans moved the pattern.** Syntactic hacks went to ~zero; the
   `Optional`/None class (~940 sites) needs type-tracing, which the hook
   itself said it could not do.
3. **Closure by relabeling.** The issue log ended "no actionable items
   remain — everything else is Low-Priority / By-Design / Acceptable";
   dispositions like SKIP and "do not re-raise" registers made closures
   sticky, and at least one register entry was later shown wrong.
4. **Audit recall.** An "exhaustive" audit used the wrong bar (does it
   mis-branch today?), carved out "a single clean Optional is fine", issued
   file-level clean verdicts, and critics shared the bar: ~455 sites
   harvested, ~26 documented.
5. **Symptoms before roots.** Sweeps targeted truthiness/Optional symptoms
   while ownership and typing roots were deferred, so symptoms regrew.
6. **Process accreted like the code.** A ~72KB protocol, a checklist walked
   in full on every one-liner, rows added per finding, multiple review
   checkpoints, many skills and registers; the protocol itself admitted
   selective application was the documented failure mode.
7. **Docs rationalized structure.** Design notes defended the rank-0
   pattern later identified as a root; a nine-invariant contract documented
   a fragile protocol instead of simplifying it; docs drifted into false
   statements.
8. **Static review's ceiling.** Hangs, overflow, allocator peaks, torn
   checkpoints and resume drift appear only at runtime; the runtime audit
   was still pending.

## Tooling: keep vs drop

- **discipline_sweep hook (AST, PostToolUse, exit 2 on hit).** Keep the idea
  (harness enforcement, AST not grep, states its blind spots). Problems as
  configured: whole-file not diff scope (an edit surfaced ~27 pre-existing
  hits), wired for a different tree layout (false positives on the sanctioned
  distributed module and framework imports), added late. **Missing piece:
  repo-level trend metrics with budgets** (None-checks per kLOC, `Optional`
  params, config field count, private-override count): the one mechanism
  that would have caught accumulation.
- **Codex pre-launch checklist.** Keep prompt-from-file, least privilege, and
  no-priming checks; drop verbatim template fidelity.
- **Snapshot-base hook.** Existed only because tests were gitignored; fix the
  root by tracking tests.
- **Review skills.** Keep: finding format Symptom→Source→Consequence→Remedy
  including what it deletes; list all findings before scoring (anti-anchoring);
  REAL/HYPOTHETICAL/OVER-ENGINEERED filter; never auto-revert to green; stop
  after three failures; collected-test-count check. Drop: do-not-re-raise
  registers, generated roadmaps/health documents, six instruments over one
  giant rule source, mandatory full coverage map per diff.
- **Audit procedures worth keeping.** A periodic axis charter ("have we
  looked at X"); a flow pass over who writes what when across the lifecycle
  (found what shape audits missed); count-matched recall (candidates located
  = adjudicated, per file); an independent unprimed second-model root pass;
  roots before symptoms; test gates mapped to regression classes
  (exact-equation kernels, DDP rank identity, checkpoint round-trip,
  framework signature).

## Keep out of reusable guidelines

IRT/psychometric specifics (item curves, 2PL/MIRT, the method's mechanisms,
calibration panels, multiple-choice guessing as a 2PL issue, estimator
choices), this method's replay variants and config specifics, exact library
versions and line-level behaviours (generalize to "pin and contract-test"),
tooling specifics (a large path simulator, tracker, dataset, test layout),
and T3 as a universal rule (valid only for small deterministic fits).
