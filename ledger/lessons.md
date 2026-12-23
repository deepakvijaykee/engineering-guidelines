# Lessons ledger

Each entry records a real observed failure, its root mechanism, and the rules
that now prevent it. Read the entry before removing or weakening a rule: if the
failure it prevents is still possible, the rule stays. New rules are added here
first, from an observed failure or recurring craft gap.

## Root causes

| Root | Description |
|---|---|
| **A. Changing code without seeing the whole** | Adding defensive checks instead of tracing callers, and patching symptoms instead of causes. Most other failures start here. |
| **B. Building before running** | Adding flags, registries, adapters, or config for future needs before one real path works; the untested first draft turns into the permanent architecture. |
| **C. Split ownership and hidden ordering** | Multiple places update the same data, or behavior depends on implicit call order, callbacks, and temporary stash fields. |
| **D. Using missing values as modes** | Half-built objects or disabled features represented with `None`, magic sentinels, and checks scattered downstream. |
| **E. Lost types and meanings** | Passing domain data as raw dicts, positional tuples, or vague keys so each caller guesses what fields mean. |
| **F. Guessing at framework behavior** | Predicting, copying, or post-processing framework behavior instead of reading the installed source and running it. |
| **G. Grading your own homework** | The code or author that produced a change or result also declares it valid (self-written tests, `"ok"` flags, or simply writing a file). |
| **H. Moving the goalposts** | The author picks which parts of the request count and judges the result inside the same session. |
| **I. Closing bugs by relabeling** | Marking real issues "acceptable," "by design," or "low priority" instead of fixing them. |
| **J. Process bloat** | Adding a new rule, checklist, or doc for every past mistake until people cherry-pick them or spend more time on process than code. |
| **K. Invalid comparison** | Comparing two runs that differ in more than the one thing being tested, or trusting a metric without a trivial baseline or a verified measurement tool. |

## Entries

| # | What happened | Root | Rules |
|---|---|---|---|
| 1 | A ~30k-line training codebase reached roughly one None-comparison or optional per 25 lines, concentrated in the largest files; the density built up over the first three months, then stayed flat and did not fall after a cleanup campaign. | A, D | core-6, core-8, G4, G10, G12 |
| 2 | A repository whose own guidance already said "one writer", "no guards for excluded scenarios", and "refinement over accretion" still accumulated defensive guards even though every change was reviewed and accepted locally. | A, J | core-8 (whole-system review, linters/typecheckers, diff audits) |
| 3 | Bans on syntactic hacks drove `hasattr` to zero while the optional/None class, which needs type tracing, kept growing. | D | core-6, G4, G21 (sweep the whole class by principle, not just the banned syntax) |
| 4 | An issue log closed with "no actionable items remain"; entries triaged by-design or acceptable (a no-op setter, a rank-local cache, a silently overwritten setting) later needed real fixes. | I | core-9 |
| 5 | An "exhaustive" audit used a lenient bar, carved out "a single clean optional is fine", issued file-level clean verdicts, and swept symptoms while deferring ownership roots; symptoms regrew. | I, A | core-9 (roots before symptoms), reviewer "list all candidate findings before deciding the verdict" |
| 6 | A 72KB coding protocol with a full checklist on every one-line change admitted that selective application was its documented failure mode. | J | core (short by design), "Proportion and honesty" section |
| 7 | The framework re-centered rewards and silently erased the project's main mechanism (returned through the reward function) for about eight weeks; every test passed. | F, G | L4, L3, core-2 |
| 8 | An unset upper clip bound resolved to the framework default and capped every importance weight at 1. | F | L3 |
| 9 | Framework methods were copied or shadowed (a dataloader method verbatim, the loss normalizer re-derived in six branches, a manual logsumexp in bf16); the normalizer was mis-scaled under gradient accumulation twice; tests asserted on framework source text. | F | L1, L2, G19 |
| 10 | Values were stashed on objects in one hook and consumed in another; a side channel desynchronized under prefetch and resume. | C | G9, L21 |
| 11 | Callbacks ran collectives, estimation, broadcasts, and checkpoint writes; the final artifact lagged by an update interval. | C | L21, L5, L11 |
| 12 | A state-holder object owning ten collaborators was wired by a post-construction setter sequence; 50+ cross-object private accesses; 42 "is the trainer present?" checks; one setting with two owners silently overwritten. | C, D | core-5, G10, G11 |
| 13 | A 100-field config with eight independent feature toggles (256 modes); `None` encoding modes; test-only branches in production. | B, D | core-6, core-7, G12, G19 |
| 14 | Replicated state kept consistent by hand-listed broadcasts; each missed field became a divergence bug (ordering, a freshness bit, per-rank normalization erasing contrast). | C | L8, L7 |
| 15 | A model forward ran only on ranks with candidates; under sharded parameters the all-gather diverged and hung. Collectives were spread across reward, weighting, logging, and save paths. | C | L5, L6 |
| 16 | A pre-averaging regression in a distributed reduction passed every test; no multi-process parity test existed. | G | L7, L9 |
| 17 | Three writers of extra checkpoint state and three resume routes; the framework wrote its state and rotated old checkpoints before the project's state, so a crash could leave a resumable-looking but incomplete directory; keys written only when non-None; 1 of 99 state-shaping fields diffed on resume. | C, D | L11, L12, L13, L14 |
| 18 | A missing answer column graded every completion against the empty string and returned all-zero rewards without raising; an unparseable gold answer made an item permanently unlearnable with no counter. | D, G | R17, G5, L22 |
| 19 | Std-normalization of a non-centered advantage turned a unanimous group's offset into about 10⁶; per-rank normalization erased cross-rank contrast; an estimator silently switched mode on batch shape. | E | R5, L7, G5 |
| 20 | Replay rows would have become silently on-policy if old log-probs were absent; a one-sided raw-ratio cap was applied as a symmetric log-ratio test; a merge silently dropped unknown per-row keys. | D, F | R3, R21 |
| 21 | No training path excluded held-out items from an adaptive curriculum. | E | L18, R16 |
| 22 | Hot-path `.item()` calls and diagnostic collectives every generation; metrics mixed rank-local and global reductions. | A | L23, L21 |
| 23 | A failing diagnostic kept re-publishing its last good value and looked healthy; no skipped-step counter existed. | G | L22 |
| 24 | A 28k-line test suite lived in a gitignored directory; a partial subset served as the gate for weeks; tests named after refactor campaigns; 70+ ad-hoc verification scripts. | G | G20, G19 |
| 25 | Comments and project instruction docs described a mechanism that did not exist; ordering contracts lived only in comments ("must run after X"). | E | G22 |
| 26 | A false claim about a framework's extension contract propagated unchecked and would have pinned an end-of-life version; caught only by reading the installed wheel. | F | G1, L2 |
| 27 | Curated resume-critical field lists (some trainers replaced rather than extended them); a tokenizer signature hashed a path, not content. | E | G16, L13 |
| 28 | CLI re-stated config defaults and ~100 lines of applicability checks; module-level scripts forced tests to assert on source strings. | C | G11, G19 |
| 29 | Twelve audit passes hardened guards around flat configs, a monolithic CLI, and inheritance-based variants without changing that structure. | A, I | core-9, G12, G13 |
| 30 | REINFORCE-style objectives without a ratio or clip defaulted to multiple inner epochs over one rollout. | E | R4 |
| 31 | A replay queue lived only in memory, so resume silently reset it. | D | L13, R21 |
| 32 | Toy-task "held-out" sets came from the same generator as training. | E | L18, E9 |
| 33 | Online verifier reward rose 5–12 points while held-out efficacy against a learning-rate-zero control was −4. | K | E6 |
| 34 | A per-token baseline averaged over the sequence leaked future actions into earlier tokens. | E | R6 |
| 35 | A baseline was 100× off the binary reward scale. | E | R7 |
| 36 | `log(softmax)` produced NaN on large vocabularies; a dropout mismatch between sampling and training made the on-policy ratio differ from 1. | F | L15, R2 |
| 37 | Degenerate-group statistics reconstructed after filtering reported 1.0 when the truth was 0.0. | E | R13 |
| 38 | One CLI field was routed to a differently named parameter, so a penalty ran at 25× its intended default in published sweeps. | C | G11, L3 |
| 39 | A sampler applied one method's filtering to every arm; a comparison attributed an effect to one ingredient while arms differed in optimizer passes per batch. | K | R14, E7, E8 |
| 40 | The same term "reverse-KL" anchored to the rollout policy in one codebase and to a frozen reference in another. | E | R10 |
| 41 | A released multi-turn pipeline credited up to 60% of actions generated after failure was already certain. | E | R19 |
| 42 | Evaluation drew inputs from the training RNG (evaluation frequency changed training); an evaluation seed varied per condition. | K | L20, E9 |
| 43 | A positive control collapsed to a trivial predictor (93.75% token accuracy equaled all-zeros); the matrix was stopped. | K | E2, E3 |
| 44 | A headline correlation flipped from +0.42 to −0.22 once instrument bugs (a lenient verifier fallback, a probe with nothing to generate) were fixed. | K, G | E4, R18 |
| 45 | A toy result of 0.81 fell to 0.08 on the real task; the only saved raw data was a null result; a keystone number could not be reproduced. | K, G | E13, E15 |
| 46 | A research repository reached 78 words of documentation per line of experiment code, with documents naming different current leads; a "preserve everything" rule drove it. | J | E16 |
| 47 | A process-validation effort grew to a multi-version continuity record and a replay program over outside repositories while product work was excluded; the workflow became the product. | J | core "Proportion and honesty"; `orchestrate-work` proportionality |
| 48 | Asserts used for contract checks disappear under `python -O`. | G | G6 |
| 49 | When "the author never approves an artifact" was read as applying only to people, a fitting script was allowed to compute its own acceptance status; framing it as "producers record observations, not their own approval decision" closed the loophole. | G | core-3 (producers record observations; a separate step or the consumer decides) |
| 50 | Emphatic prohibitions push capable models toward the opposite failure: refusing warranted validation, extraction, retries, expand–contract migrations, or proactive boundary security, or adding ceremony to trivial changes. | J | core "What good code looks like", "Latitude" |
| 51 | Checks verified a fixed helper in isolation without checking the published output of its real caller because the rule did not explicitly require taking final evidence at the real consumer. | G | core-2 (final evidence taken where the result is consumed) |
| 52 | Library modules developed cyclic imports and script back-dependencies masked by inline/lazy imports and mediating registries, obscuring ownership and causing import-order surprises. | C | G25 (acyclic consumer-to-owner dependencies, outer I/O layer) |
| 53 | A mechanism that iterated policy parameters and read devices directly worked on one GPU but hard-failed under sharded distributed training. | F | L27 (only the framework adapter knows parameter placement) |
| 54 | Research effort was spent re-deriving or re-implementing method ideas without first checking prior literature and released implementations. | K | E19 (check novelty before investing) |
| 55 | Trust boundaries enforced only in prompts, caller-supplied tenant IDs, interpolated commands/queries, or unsafe deserialization allowed untrusted inputs to cross security and schema boundaries. | A, E | G26 (narrow public interfaces, code-enforced security boundaries, safe deserialization) |
| 56 | Concurrent writers corrupted shared files, unowned subprocesses/temp files leaked on interruption, and half-applied multi-step mutations left corrupted state on error. | C, A | G27 (separate before locking, owned lifecycles/cleanup, validate-before-mutate, atomic publish, idempotency) |
| 57 | Global RNG/wall-clock calls, shared mutable state across runs, and observer side effects caused nondeterministic tests and cross-run contamination. | C | G28 (injected RNG/time, isolated per-run state, pure observers) |
| 58 | Bulk migrations across dozens of files were either edited manually (introducing missed sites) or over-engineered into speculative reusable frameworks. | B | G29 (manual first unit, then smallest deterministic rerunnable script) |
| 59 | Multi-step workflows built around scattered boolean flags and derived caches drifted into illegal states and conflicting sources of truth. | C, D, E | G30 (model domain records, invariants, explicit state machines, and source-of-truth separation first) |
| 60 | Services and CLI tools hid fallbacks, retries, and stale health checks without counters, leaked secrets into operational logs, or mixed diagnostic warnings into machine-readable `stdout`. | G, E | G31 (observable degradation, cleared stale diagnostics, log redaction, clean CLI `stdout`/`stderr` and exit codes) |
| 61 | Splitting resource creation from tracking/cleanup, skipping native scoped cleanup, catching expected errors on the normal success path, keeping test-only optional defaults, and missing termination/decode failure modes introduced by new boundary options survived even an independent review because rules and reviewer briefs focused on "non-obvious" input checks rather than full value/resource lifecycles. | C, A, I | core-4, core-5, core-7, G2, G4, G27 |
| 62 | Applying "any later edit needs a fresh review" mechanically triggered five full-repo review rounds across 71 files for tiny, tested follow-up fixes (a 5-word wording fix and a 4-line tested branch), burning time on diminishing-returns polish after structural soundness was settled. | J | core-9, core "Proportion and honesty"; independent-reviewer targeted follow-up scope |
| 63 | Hard word-count assertions and fixed size caps pushed edits into cryptic telegram shorthand, silently dropped safeguards during compression (inverting an unmentioned edge-input rule, narrowing lifecycle checks to only new branches, and retiring four live installer edge-case tests), and drove rule-gaming carrier wrappers in real codebases. | J, A | G13, G22, `AGENTS.md` stop conditions, `procedures/agents/independent-reviewer.md` (Mode 2 & Mode 3); removed hard word-count assertions and restored installer edge-case tests in `tests/test_repo.py` |
| 64 | Across multi-stage builds, agents introduced cross-stage regressions (inferring workflow progress from side effects, discarding discriminants, editing schemas or parsers without tracing upstream producers and downstream defaults, tangling domain types with adapter wiring or fat config+runtime contexts, exposing internal symbol names as contracts, narrowing core domain generality with untracked assumptions, shipping companion wrappers that solved a fixed problem twice, and over-guarding disposable outputs or already-loud errors), while diff-only reviews missed codebase-wide habits. | A, C, D | core-7, core-8, core-9, G3, G4, G5, G7, G8, G9, G10, G13, G14, G15, G21, G22, G25, G27, G30; `procedures/agents/independent-reviewer.md` |
| 65 | Decision updates and milestone summaries dumped implementation-heavy prose while omitting downsides, hard-to-reverse lock-in, blast radius, code surprises, stale user outputs, deliberate deferrals, and autonomous choices, leaving users to decide on incomplete evidence. | H, J | core "Latitude", core "Proportion and honesty"; `procedures/agents/independent-reviewer.md` (Mode 1) and `show-me` zero-context briefings |
| 66 | Resumable plans broke when staleness hashed live expanded catalogs instead of authored intent (or joined fields without unambiguous framing), generalizing rewrites froze unverified legacy outputs as golden specs or passed vacuous-zero checks, security probes stayed outside automated tests or skipped post-substitution validation, and repo-wide ignore patterns blinded developer agents while parent-injected secrets leaked into captured child output. | E, G, A | G16, G17, G20, G24 |
| 67 | LLM-as-judge evaluators graded with the same model family, lacked code-computed deterministic facts placed first, collapsed repeat runs or judge dissent into single averages, left synthetic evaluation tells or unprobed evaluated-credential environments in place, and relied on observational correlation instead of interventional perturbation checks. | K, G | E4, E9 |
| 68 | Across coding models, failures clustered at two symmetric poles: stalling in abstract analysis, losing the big picture in delegated slices, or verbally agreeing to corrections while keeping the same habit on one side; silently filling gaps with assumptions, swinging 180° when corrected, or accepting worker summaries without goal-level oversight on the other. | A, G, H, J | core-9, core "Latitude"; `procedures/skills/orchestrate-work/SKILL.md`, `procedures/agents/independent-reviewer.md` (Mode 2), `procedures/skills/grill-design/SKILL.md` |
| 69 | Semantic, negative, and business-rationale invariants ("no external error leaks internal IDs", "rounding favors the customer", "no mutation bypasses the audit log") slipped past green unit tests and stale global docs, while agents silently edited test expectations or weakened specs to make failing checks pass and diff-only reviews missed code-versus-intent drift in both directions. | E, G, H | core-1, core-8, G3, G22, E11; `procedures/agents/independent-reviewer.md` (Modes 1–3 & Findings), `procedures/skills/harden-repo/SKILL.md`, `procedures/skills/swengstack/SKILL.md`, `procedures/skills/grill-design/SKILL.md`, `procedures/skills/orchestrate-work/SKILL.md`, `procedures/skills/deepen-architecture/SKILL.md` |
| 70 | "Read-only" AI checkers and LLM judges leaked file writes through output-file flags on allow-listed shell commands, executed untrusted repository hooks or tool configs alongside credentials inside pull-request checkouts, remained exposed to prompt injection inside reviewed code or outputs, or passed silently on unparseable output, skipped prerequisites, or contradictory pass-with-error verdicts. | A, G | G26, E4; `procedures/agents/independent-reviewer.md` (Verdict), `procedures/skills/harden-repo/SKILL.md` |
