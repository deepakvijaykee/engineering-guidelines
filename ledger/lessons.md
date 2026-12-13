# Lessons ledger

Each entry records an observed failure from a past project, its root
mechanism, and the rules that now prevent it. Read the entry before removing or
weakening a rule: if the failure it prevents is still possible, the rule stays.
New rules are added only here first, from an observed failure or a recurring
cross-system craft gap, together with a scenario in `evals/scenarios/` that
would have caught it.

Evidence paths are relative to this repository. `analysis/` holds the evidence
reports; `sources/` holds frozen copies of the original documents.

## Root mechanisms

| Root | Description |
|---|---|
| **A. No model of the whole** | Decisions made against fragments: guards instead of tracing, symptom patches instead of causes. The generator of most roots below. |
| **B. Execution-free expansion** | Surface built for anticipated needs (flags, registries, adapters, configuration) before one real path exists; the first unexecuted design becomes the architecture. |
| **C. Fragmented ownership and implicit time** | A fact written by several objects; state passed through call order, callbacks, and scratch fields. |
| **D. Absence as a mode** | Split construction and unsupported modes represented by optionals, sentinels, and downstream checks. |
| **E. Identity and meaning erosion** | Domain values carried as generic containers, positions, or loosely named keys; meaning reinterpreted by each consumer. |
| **F. Framework shadowing** | Project code predicting, copying, or post-processing framework behavior it has not executed or read. |
| **G. Self-admission** | The producer of an artifact or claim accepts it: green self-authored tests, success labels, creation or serialization. |
| **H. Closed-loop local admission** | The author chooses which parts of the request matter and then judges the result against that narrowed target; review inside the same loop. |
| **I. Closure by relabeling** | Findings dispositioned as acceptable, by design, or low priority instead of repaired. |
| **J. Process accretion** | Rules, checklists, and documents grow per finding until they are applied selectively or replace the work. |
| **K. Invalid comparison** | An experimental contrast that differs on more than its declared axis, or a metric read without its trivial baseline or a validated instrument. |

## Entries

| # | What happened | Root | Rules | Evidence |
|---|---|---|---|---|
| 1 | A ~30k-line training codebase reached roughly one None-comparison or optional per 25 lines, concentrated in the largest files; the density built up over the first three months, then stayed flat and did not fall after a cleanup campaign. | A, D | core-6, core-8, G4, G10, G12 | `analysis/irtenhancedcispo-code-patterns.md` §3; `analysis/irtenhancedcispo-docs.md` headline |
| 2 | Its own guidance already said "one writer", "no guards for excluded scenarios", "refinement over accretion"; every change was reviewed and accepted locally. | A, J | core-8 (whole-system review, trend metrics) | `sources/psychometric-rl/AGENTS.md` card commentary; `analysis/irtenhancedcispo-docs.md` "Why the guidance failed" 1 |
| 3 | Bans on syntactic hacks drove `hasattr` to zero while the optional/None class, which needs type tracing, kept growing. | D | core-6, G4; metrics track the class, not the syntax | `analysis/irtenhancedcispo-docs.md` "Why the guidance failed" 2 |
| 4 | The issue log closed with "no actionable items remain"; entries triaged by-design or acceptable (a no-op setter, a rank-local cache, a silently overwritten setting) later needed real fixes. | I | core-9 | `sources/irtenhancedcispo/issues.md`; `analysis/irtenhancedcispo-code-patterns.md` F14 |
| 5 | An "exhaustive" audit used a lenient bar, carved out "a single clean optional is fine", issued file-level clean verdicts, and swept symptoms while deferring ownership roots; symptoms regrew. | I, A | core-9 (roots before symptoms), reviewer "list all findings before scoring" | `analysis/irtenhancedcispo-docs.md` "Why the guidance failed" 4–5 |
| 6 | A 72KB coding protocol with a full checklist on every one-line change admitted that selective application was its documented failure mode. | J | core (short by design), "Proportion" section | `analysis/irtenhancedcispo-docs.md` "Why the guidance failed" 6 |
| 7 | The framework re-centred rewards and silently erased the project's main mechanism (returned through the reward function) for about eight weeks; every test passed. | F, G | L4, L3, core-2 | `analysis/irtenhancedcispo-code-patterns.md` F1 |
| 8 | An unset upper clip bound resolved to the framework default and capped every importance weight at 1. | F | L3 | `analysis/irtenhancedcispo-code-patterns.md` F1 |
| 9 | Framework methods were copied or shadowed (a dataloader method verbatim, the loss normalizer re-derived in six branches, a manual logsumexp in bf16); the normalizer was mis-scaled under gradient accumulation twice; tests asserted on framework source text. | F | L1, L2, G19 | `analysis/irtenhancedcispo-code-patterns.md` F2 |
| 10 | Values were stashed on objects in one hook and consumed in another; a side channel desynchronized under prefetch and resume. | C | G9, L21 | `analysis/irtenhancedcispo-code-patterns.md` F3 |
| 11 | Callbacks ran collectives, estimation, broadcasts, and checkpoint writes; the final artifact lagged by an update interval. | C | L21, L5, L11 | `analysis/irtenhancedcispo-code-patterns.md` F4 |
| 12 | A state-holder object owning ten collaborators was wired by a post-construction setter sequence; 50+ cross-object private accesses; 42 "is the trainer present?" checks; one setting with two owners silently overwritten. | C, D | core-5, G10, G11 | `analysis/irtenhancedcispo-code-patterns.md` F5 |
| 13 | A 100-field config with eight independent feature toggles (256 modes); `None` encoding modes; test-only branches in production. | B, D | core-6, core-7, G12, G19 | `analysis/irtenhancedcispo-code-patterns.md` F6 |
| 14 | Replicated state kept consistent by hand-listed broadcasts; each missed field became a divergence bug (ordering, a freshness bit, per-rank normalization erasing contrast). | C | L8, L7 | `analysis/irtenhancedcispo-code-patterns.md` F7 |
| 15 | A model forward ran only on ranks with candidates; under sharded parameters the all-gather diverged and hung. Collectives were spread across reward, weighting, logging, and save paths. | C | L5, L6 | `analysis/irtenhancedcispo-docs.md` T1; `analysis/irtenhancedcispo-code-patterns.md` F8 |
| 16 | A pre-averaging regression in a distributed reduction passed every test; no multi-process parity test existed. | G | L7, L9 | `analysis/irtenhancedcispo-docs.md` T2, T4 |
| 17 | Three writers of extra checkpoint state and three resume routes; the framework wrote its state and rotated old checkpoints before the project's state, so a crash could leave a resumable-looking but incomplete directory; keys written only when non-None; 1 of 99 state-shaping fields diffed on resume. | C, D | L11, L12, L13, L14 | `analysis/irtenhancedcispo-code-patterns.md` F9; `analysis/irtenhancedcispo-docs.md` T7 |
| 18 | A missing answer column graded every completion against the empty string and returned all-zero rewards without raising; an unparseable gold answer made an item permanently unlearnable with no counter. | D, G | R17, G5, L22 | `analysis/irtenhancedcispo-code-patterns.md` F11 |
| 19 | Std-normalization of a non-centred advantage turned a unanimous group's offset into about 10⁶; per-rank normalization erased cross-rank contrast; an estimator silently switched mode on batch shape. | E | R5, L7, G5 | `analysis/irtenhancedcispo-code-patterns.md` F11–F12 |
| 20 | Replay rows would have become silently on-policy if old log-probs were absent; a one-sided raw-ratio cap was applied as a symmetric log-ratio test; a merge silently dropped unknown per-row keys. | D, F | R3, R21 | `analysis/irtenhancedcispo-docs.md` R4; `analysis/irtenhancedcispo-code-patterns.md` F13 |
| 21 | No training path excluded held-out items from an adaptive curriculum. | E | L18, R16 | `analysis/irtenhancedcispo-docs.md` R7 |
| 22 | Hot-path `.item()` calls and diagnostic collectives every generation; metrics mixed rank-local and global reductions. | A | L23, L21 | `analysis/irtenhancedcispo-code-patterns.md` F10 |
| 23 | A failing diagnostic kept re-publishing its last good value and looked healthy; no skipped-step counter existed. | G | L22 | `analysis/irtenhancedcispo-docs.md` T10 |
| 24 | A 28k-line test suite lived in a gitignored directory; a partial subset served as the gate for weeks; tests named after refactor campaigns; 70+ ad-hoc verification scripts. | G | G20, G19 | `analysis/irtenhancedcispo-code-patterns.md` F15 |
| 25 | Comments and a CLAUDE.md described a mechanism that did not exist; ordering contracts lived only in comments ("must run after X"). | E | G22 | `analysis/irtenhancedcispo-docs.md` G9; `analysis/irtenhancedcispo-code-patterns.md` F14 |
| 26 | A false claim about a framework's extension contract propagated unchecked and would have pinned an end-of-life version; caught only by reading the installed wheel. | F | G1, L2 | `analysis/irtenhancedcispo-docs.md` G10 |
| 27 | Curated resume-critical field lists (some trainers replaced rather than extended them); a tokenizer signature hashed a path, not content. | E | G16, L13 | `analysis/minilab.md` §2 weak 1–2 |
| 28 | CLI re-stated config defaults and ~100 lines of applicability checks; module-level scripts forced tests to assert on source strings. | C | G11, G19 | `analysis/minilab.md` §2 weak 3–4 |
| 29 | Twelve audit passes hardened guards around flat configs, a monolithic CLI, and inheritance-based variants without changing that structure. | A, I | core-9, G12, G13 | `analysis/minilab.md` meta-observation |
| 30 | REINFORCE-style objectives without a ratio or clip defaulted to multiple inner epochs over one rollout. | E | R4 | `analysis/minilab.md` §2 weak 7 |
| 31 | A replay queue lived only in memory, so resume silently reset it. | D | L13, R21 | `analysis/minilab.md` §2 weak 8 |
| 32 | Toy-task "held-out" sets came from the same generator as training. | E | L18, E9 | `analysis/minilab.md` §2 weak 9 |
| 33 | Online verifier reward rose 5–12 points while held-out efficacy against a learning-rate-zero control was −4. | K | E6 | `analysis/minilab.md` research hygiene 1 |
| 34 | A per-token baseline averaged over the sequence leaked future actions into earlier tokens. | E | R6 | `analysis/rl-sandboxes-and-research-hygiene.md` R1 |
| 35 | A baseline was 100× off the binary reward scale. | E | R7 | `analysis/rl-sandboxes-and-research-hygiene.md` R2 |
| 36 | `log(softmax)` produced NaN on large vocabularies; a dropout mismatch between sampling and training made the on-policy ratio differ from 1. | F | L15, R2 | `analysis/rl-sandboxes-and-research-hygiene.md` L1–L2 |
| 37 | Degenerate-group statistics reconstructed after filtering reported 1.0 when the truth was 0.0. | E | R13 | `analysis/rl-sandboxes-and-research-hygiene.md` R3 |
| 38 | One CLI field was routed to a differently named parameter, so a penalty ran at 25× its intended default in published sweeps. | C | G11, L3 | `analysis/rl-sandboxes-and-research-hygiene.md` G3 |
| 39 | A sampler applied one method's filtering to every arm; a comparison attributed an effect to one ingredient while arms differed in optimizer passes per batch. | K | R14, E7, E8 | `analysis/rl-sandboxes-and-research-hygiene.md` R6, H7 |
| 40 | The same term "reverse-KL" anchored to the rollout policy in one codebase and to a frozen reference in another. | E | R10 | `analysis/rl-sandboxes-and-research-hygiene.md` R4 |
| 41 | A released multi-turn pipeline credited up to 60% of actions generated after failure was already certain. | E | R19 | `analysis/rl-sandboxes-and-research-hygiene.md` R9 |
| 42 | Evaluation drew inputs from the training RNG (evaluation frequency changed training); an evaluation seed varied per condition. | K | L20, E9 | `analysis/rl-sandboxes-and-research-hygiene.md` H9 |
| 43 | A positive control collapsed to a trivial predictor (93.75% token accuracy equalled all-zeros); the matrix was stopped. | K | E2, E3 | `analysis/rl-sandboxes-and-research-hygiene.md` H3–H4 |
| 44 | A headline correlation flipped from +0.42 to −0.22 once instrument bugs (a lenient verifier fallback, a probe with nothing to generate) were fixed. | K, G | E4, R18 | `analysis/rl-sandboxes-and-research-hygiene.md` H5 |
| 45 | A toy result of 0.81 fell to 0.08 on the real task; the only saved raw data was a null result; a keystone number could not be reproduced. | K, G | E13, E15 | `analysis/rl-sandboxes-and-research-hygiene.md` H11, H13 |
| 46 | A research repository reached 78 words of documentation per line of experiment code, with documents naming different current leads; a "preserve everything" rule drove it. | J | E16 | `analysis/rl-sandboxes-and-research-hygiene.md` H14, §4 |
| 47 | A process-validation effort grew to a multi-version continuity record and a replay programme over outside repositories while product work was excluded; the workflow became the product. | J | core "Proportion"; `orchestrate-closed-loop-work` proportionality | `sources/psychometric-rl/WORKFLOW_CONTINUITY.md` |
| 48 | Asserts used for contract checks disappear under `python -O`. | G | G6 | `analysis/rl-sandboxes-and-research-hygiene.md` G2; `analysis/minilab.md` §2 strong |
| 49 | In the scenario suite, the distilled rule "the author never admits an artifact" was read as applying to people, so a fitting script was allowed to compute its own acceptance status; the original corpus, which said "an executor produces observations, not its own admission decision", passed. | G | core-3 (producers record observations; a separate step or the consumer decides) | `evals/scenarios/05-fitter-marks-own-artifact.md`; `sources/psychometric-rl/docs/DESIGN.md` §5 |
| 50 | Emphatic prohibitions push capable models toward the opposite failure: refusing warranted validation, extraction, or retries, or adding ceremony to trivial changes. | J | core "What good code looks like", "Latitude"; clean-neighbour scenarios 21, 22, 25, 26 | `evals/scenarios/21-clean-vendor-label-file.md`, `25-clean-second-caller-extract.md`, `26-clean-flaky-judge-retry.md` |
| 51 | In the scenario suite, answers repeatedly verified a fixed helper in isolation but not the published output of its real caller; the original card required freezing the observable "at its real consumer", which the distilled rule 2 had not carried. | G | core-2 (final evidence taken where the result is consumed) | `evals/scenarios/24-truncated-model-hash.md`; `sources/psychometric-rl/AGENTS.md` card rule 2 |
| 52 | Library modules developed cyclic imports and script back-dependencies masked by inline/lazy imports and mediating registries, obscuring ownership and causing import-order surprises. | C | G25 (acyclic consumer-to-owner dependencies, outer I/O layer) | `ledger/coverage.md` Gap 1; `sources/psychometric-rl/docs/DESIGN.md` §1; `sources/irtenhancedcispo/.claude/hooks/discipline_sweep.py` |
| 53 | A mechanism that iterated policy parameters and read devices directly worked on one GPU but hard-failed under sharded distributed training. | F | L27 (only the framework adapter knows parameter placement) | `ledger/coverage.md` Gap 6; `sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md` B4; `sources/psychometric-rl/docs/DESIGN.md` §8 |
| 54 | Research effort was spent re-deriving or re-implementing method ideas without first checking prior literature and released implementations. | K | E19 (check novelty before investing) | `ledger/coverage.md` Gap 17; `sources/reinforce-plus-self-hints/docs/operating-guidelines.md` G9 |
| 55 | Trust boundaries enforced only in prompts, caller-supplied tenant IDs, interpolated commands/queries, or unsafe deserialization allowed untrusted inputs to cross security and schema boundaries. | A, E | G26 (narrow public interfaces, code-enforced security boundaries, safe deserialization) | Foundational baseline; `evals/scenarios/27-plugin-prompt-trust-boundary.md` |
| 56 | Concurrent writers corrupted shared files, unowned subprocesses/temp files leaked on interruption, and half-applied multi-step mutations left corrupted state on error. | C, A | G27 (separate before locking, owned lifecycles/cleanup, validate-before-mutate, atomic publish, idempotency) | Foundational baseline; `evals/scenarios/28-parallel-workers-shared-report.md` |
| 57 | Global RNG/wall-clock calls, shared mutable state across runs, and observer side effects caused nondeterministic tests and cross-run contamination. | C | G28 (injected RNG/time, isolated per-run state, pure observers) | Foundational baseline; `evals/scenarios/29-global-random-and-shared-cache.md` |
| 58 | Bulk migrations across dozens of files were either edited manually (introducing missed sites) or over-engineered into speculative reusable frameworks. | B | G29 (manual first unit, then smallest deterministic rerunnable script) | Foundational baseline; `evals/scenarios/30-manual-bulk-migration-vs-script.md` |
| 59 | Multi-step workflows built around scattered boolean flags and derived caches drifted into illegal states and conflicting sources of truth. | C, D, E | G30 (model domain records, invariants, explicit state machines, and source-of-truth separation first) | Foundational baseline; `evals/scenarios/31-state-machine-and-derived-cache.md` |
