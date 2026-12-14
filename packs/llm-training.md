# LLM training pack

For repositories that train or fine-tune language models (PyTorch, Hugging
Face transformers/TRL, veRL, OpenRLHF, DeepSpeed/FSDP, vLLM). Use with
`core.md` and `packs/general.md`. Version-specific facts belong in the
project's notes; these rules state the patterns. Rule IDs are stable across
revisions (newer rules keep their appended numbers in the section where they
belong).

## Framework ownership

- **L1 The framework owns its training step.** When using a training framework,
  batching, current-policy probabilities, loss aggregation and normalization,
  backward, optimizer and scheduler mutation, distributed reduction, and
  framework checkpointing stay with the framework. Project code supplies values
  at one adapter module with as few private overrides as possible. Never copy
  framework methods or re-derive its loss normalizer; add auxiliary terms inside
  its reduction. If mirroring is unavoidable, guard it with a numerical parity
  test against the framework's own output. *Why:* six private overrides (two
  already drifting), a verbatim copy of a dataloader method, a
  hand-re-implemented normalizer mis-scaled under gradient accumulation twice,
  and a manual logsumexp stayed in bf16 while the framework upcast.
- **L2 Read and pin the installed stack.** Before relying on framework
  behavior, read the installed source and run the unmodified path; record
  `file:line` in project or review notes. Pin the whole stack exactly, and keep
  contract tests for the signatures and behaviors you rely on. *Why:*
  load-bearing behavior lived in downstream libraries (checkpoint order,
  sampler, distributed checkpoint), and a framework utility silently dropped
  tail rows.
- **L3 Set semantic defaults explicitly and log what resolved.** Every
  hyperparameter whose framework default changes meaning (reward scaling, loss
  type, clip bounds, KL coefficient, loss-mask knobs) is set explicitly; log the
  resolved values at startup. Validate the framework-configuration join at
  startup and fail rather than warn (e.g. metadata columns stripped, accumulation
  steps vs generation steps, checkpoint rotation vs project retention). *Why:* an
  unset upper clip resolved to 0.2 and silently capped every importance weight.
- **L4 Inject the learning signal at the last seam before the loss, and probe
  it.** Keep an end-to-end test asserting the tensor the loss consumes equals the
  intended advantages or weights. *Why:* the framework re-centered rewards and
  silently erased the project's main mechanism for eight weeks.

## Distributed execution

- **L5 Collectives live in one small runtime surface, at named sync phases.**
  Their branch conditions come only from configuration or already-reduced
  values; no rank-local condition gates a collective. Every rank issues the same
  collectives in the same order, shape, and dtype, contributing zero-count
  padding when it has no data. Save and log hooks contain no collectives. *Why:*
  a model forward run only on ranks with candidates diverged the sharded
  all-gather and hung; a lockstep breach surfaces as a hang one collective later.
- **L6 Fail together.** Validation that can fail runs locally, then its result is
  reduced so every rank raises together; never let one rank raise while others
  wait.
- **L7 Reduce sums and counts, never pre-averaged means.** Keep counts exact
  (int64, or fp64 when packed), accumulate reductions in fp64, and use a global
  loss normalizer when per-rank row counts differ. *Why:* a pre-averaging
  regression passed every test; per-rank normalization erased cross-rank
  contrast.
- **L8 Declare state as replicated or rank-local.** Replicated state is computed
  deterministically from identical gathered inputs in canonical rank order, or
  broadcast as one `state_dict`, never field by field. Add a debug check that
  hashes replicated state across ranks. A known divergence is never
  "acceptable". *Why:* each new field needed a new hand-listed broadcast and
  missing ones became bugs; three divergences were triaged as acceptable and
  later fixed.
- **L9 Test with real processes.** Distributed tests run at least two real
  processes (gloo on CPU is enough) on unequal, disjoint data and compare global
  statistics with a single-process computation over the union.
- **L10 Fingerprint the run across ranks.** Hash the full resolved config plus
  framework geometry and compare across ranks before training; show a key-level
  diff on mismatch.
- **L27 Only the framework adapter knows where parameters live.** Other code
  never iterates policy parameters, reads the device from the first parameter,
  calls layers as if unsharded, or gathers a sharded model; it consumes the
  outputs it needs. *Why:* a mechanism that worked on one GPU hard-failed under
  sharded training.

## Checkpoints and resume

These rules apply once resume, publication, or a new-process consumer is a
current requirement; persist only what a named consumer needs (`core.md` Rule
7). A run whose checkpoints serve only evaluation needs what evaluation loads.

- **L11 One checkpoint writer and registry.** Each component registers its
  `state_dict`/`load_state_dict` and scope (replicated or per-rank); one writer
  saves everything to a temporary directory, fsyncs, and publishes atomically—
  for single-writer POSIX checkpoints, write the completion marker inside the
  temp directory before atomic rename; for multi-rank or object-store
  checkpoints, write the completion marker last after a cross-rank barrier—
  before any rotation of old checkpoints, with readers and retention requiring
  the marker. *Why:* the framework wrote its state and rotated old checkpoints
  before the project's extra state; a crash in between leaves a directory that
  looks resumable and silently grafts fresh state onto a later policy.
- **L12 Decode everything, then mutate.** Validate schema version, shapes,
  world size, and every required field before touching live state (using a safe
  deserializer that cannot construct arbitrary objects, per G26). Write every
  field explicitly (nulls included); never infer meaning from a key's presence.
  Unknown keys are errors.
- **L13 A checkpoint carries its identity.** Weights plus model family, full
  resolved config, content fingerprints (tokenizer files and chat template,
  data, verifier version), world size, all RNG states, loader and sampler state,
  every clock that affects continuation, and every stateful buffer (replay
  queues, EMAs, curricula). Resume compares the config with default-deny: a
  field is resume-compatible only if listed as such. Refuse to extend a decaying
  schedule (changing total steps alters the decay curve compared to an
  uninterrupted run). *Why:* 1 of 99 state-shaping fields was diffed on resume;
  a replay queue lived only in memory.
- **L14 Resume is correct only if the next batch matches.** The first batch after
  resume equals the uninterrupted run's; stateful samplers restore state rather
  than replaying draws. If exact resume only holds at some boundaries, save only
  there.

## Numerics

- **L15 Log-probabilities from `log_softmax` on fp32 logits.** Never
  `log(softmax)`. Declare dtype islands: cast from the bf16 policy at the
  boundary, compute small-denominator statistics in fp64, store log-probs in
  fp32. *Why:* `log(softmax)` produced NaN from 0·(−∞) on large vocabularies.
- **L16 Non-finite is fatal.** Non-finite loss, gradients, or parameters raise
  with step, rank, operation, and shape; optimizer-skipped (AMP) steps raise or
  are counted, and step and scheduler accounting advances only on executed
  updates. Any stateful inner fit or auxiliary update snapshots its exact
  mutation surface and rolls back before any broadcast or save.

## Data and evaluation

- **L17 Join by stable identity.** Never by row position or a sort order that
  happens to coincide. An identifier claims only what its producer established;
  a content hash is not a full item identity (duplicate text across rows or
  runs shares a hash). Union sharded result files rather than picking one.
- **L18 Held-out data is disjoint by construction, and checked.** Different seed
  or offset, verified overlap of zero. Curricula and samplers exclude held-out
  items from training, not just from evaluation.
- **L19 The tokenizer owns chat serialization.** One encoder serves generation,
  supervised targets, and multi-turn continuation; supervised targets are the
  suffix of the full templated conversation with the prompt-prefix identity
  checked. Truncation fails closed unless explicitly enabled; label shift is
  checked by count; verify `pad_token_id != eos_token_id` (or mask padding by
  attention mask rather than token ID) so real EOS tokens are never masked out;
  and isolate attention masks and position IDs across packed sequences.
- **L20 Evaluation is an idempotent consumer.** It loads a complete published
  checkpoint, uses its own seeded RNG and a fixed cohort shared across arms,
  writes a machine-readable record, and never mutates training state, clocks,
  or estimators. Evaluate the final state explicitly. *Why:* a framework's eval
  path routed through the training generate-and-score step; evaluation drew
  from the training RNG, so evaluation frequency changed training.

## Metrics, logging, and operations

- **L21 Metrics observe; they never steer.** Producers are separate from sinks;
  callbacks and loggers observe and never mutate training state or issue
  collectives. Each metric states its population, unit, reduction, window, and
  empty-evidence behavior; log only globally reduced values or suffix `/rank0`.
- **L22 Nothing fails quietly.** Fallbacks should be rare (stop at collisions
  rather than hiding them, per `core.md` Rule 10); every declared fallback,
  rollback, skipped update, or resample increments an always-emitted counter, checkpointed
  when runs resume. A failed diagnostic emits a failure flag and clears its
  value rather than re-publishing a stale one. *Why:* a failing diagnostic kept
  publishing its last good value and looked healthy.
- **L23 Keep the hot path clean.** No per-step `.item()`, `.tolist()`, or host
  syncs, no diagnostic collectives or full recomputes; accumulate on device and
  reduce once per log interval. Measure before optimizing.
- **L24 Record the run's cost and status.** Peak memory, duration, and status
  (including failure) are written next to every checkpoint.
- **L25 One-step smoke test.** A tiny model runs the full loop for one step on
  CPU in CI, asserting plumbing rather than learning.
- **L26 Operations and failure recovery.**
  - Make remote jobs stop-safe by construction (hard runtime limit, stop in
    `finally`).
  - Use determinism as a debugging tool: replay a loss spike from the last
    checkpoint; an identical replay points to code or data, a divergent one to
    hardware.
  - After a distributed failure, preserve every rank's logs and the last
    complete checkpoint identity before changing anything; find the first
    failing rank and the rank-divergent decision rather than the collective that
    timed out; recover only after every process and writer of the failed attempt
    is confirmed stopped.
