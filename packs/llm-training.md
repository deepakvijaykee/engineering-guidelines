# LLM training pack

For repositories that train or fine-tune language models (PyTorch, Hugging Face
transformers/TRL, veRL, OpenRLHF, DeepSpeed/FSDP, vLLM). Use with `core.md` and
`packs/general.md`. Version-specific facts belong in the project's notes; these
rules state the patterns. Rule IDs are stable across revisions (newer rules
keep their appended numbers in the section where they belong).

## Framework ownership

- **L1 The framework owns its training step.** When using a training framework,
  let it own batching, current-policy probabilities, loss aggregation and
  normalization, backward, optimizer and scheduler updates, distributed
  reduction, and framework checkpointing. Supply project values through one
  adapter module with as few private overrides as possible. Never copy
  framework methods or re-derive its loss normalizer; add auxiliary terms
  inside its reduction. If mirroring is unavoidable, guard it with a numerical
  parity test against the framework's own output. *Why:* six private overrides
  (two already drifting), a copied dataloader method, a hand-written normalizer
  mis-scaled under gradient accumulation twice, and a manual logsumexp left in
  bf16 while the framework upcast.
- **L2 Read and pin the installed stack.** Before relying on framework
  behavior, read the installed source and run the unmodified path. Pin the
  whole stack exactly, and keep contract tests for the signatures and behaviors
  you rely on. *Why:* critical behavior lived in downstream libraries
  (checkpoint order, sampler, distributed checkpoint), and a framework utility
  silently dropped tail rows.
- **L3 Set important defaults explicitly and log the final values.** Explicitly
  set every hyperparameter whose framework default changes meaning (reward
  scaling, loss type, clip bounds, KL coefficient, loss-mask options) and log
  the resolved values at startup. Check at startup that your config and the
  framework's settings agree, failing loudly rather than warning (for example:
  metadata columns stripped, accumulation steps vs. generation steps, or
  checkpoint rotation vs. project retention). *Why:* an unset upper clip
  resolved to 0.2 and silently capped every importance weight.
- **L4 Inject the learning signal right before the loss, and probe it.** Keep
  an end-to-end test asserting that the tensor the loss consumes equals your
  intended advantages or weights. *Why:* the framework re-centered rewards and
  silently erased the project's main mechanism for eight weeks.

## Distributed execution

- **L5 Keep all distributed collectives in one small module, at explicit sync
  points.** Gate collectives only on config or already-reduced values—never on
  a rank-local condition. Every rank must issue the same collectives in the
  same order, shape, and dtype, passing zero-count padding when it has no data.
  Save and log hooks must contain no collectives. *Why:* running a model
  forward only on ranks with candidates broke lockstep on sharded all-gather
  and hung one collective later.
- **L6 Fail together.** Run checks that can fail locally, then reduce the
  result so every rank raises together; never let one rank raise while others
  wait on a collective.
- **L7 Reduce sums and counts, never pre-averaged means.** Keep counts exact
  (`int64`, or `fp64` when packed), accumulate reductions in `fp64`, and use a
  global loss normalizer when per-rank row counts differ. *Why:* a
  pre-averaging regression passed every test; per-rank normalization erased
  cross-rank contrast.
- **L8 Declare state as replicated or rank-local.** Compute replicated state
  deterministically from identical gathered inputs in canonical rank order, or
  broadcast it as one `state_dict`—never field by field. Add a debug check that
  hashes replicated state across ranks. A known divergence is never
  "acceptable." *Why:* hand-listed broadcasts dropped new fields, and three
  divergences dismissed as acceptable later needed real fixes.
- **L9 Test with real processes.** Run distributed tests with at least two real
  processes (`gloo` on CPU is enough) on unequal, disjoint data and compare
  global statistics with a single-process run over the union.
- **L10 Fingerprint the run across ranks.** Hash the full resolved config plus
  parallelism and sharding layout (world size, TP/PP/DP, batch geometry) and
  compare across ranks before training, printing a key-level diff on mismatch.
- **L27 Only the framework adapter knows where parameters live.** Other code
  never iterates policy parameters, reads the device from the first parameter,
  calls layers as if unsharded, or gathers a sharded model; it consumes the
  outputs it needs. *Why:* code that worked on one GPU crashed under sharded
  training.

## Checkpoints and resume

These rules apply once resume, publication, or another process loading the
output is a current requirement (`core.md` Rule 7). A run saved only for
evaluation needs only what evaluation loads.

- **L11 One checkpoint writer and registry.** Each component registers its
  `state_dict`, `load_state_dict`, and scope (replicated or per-rank). One
  writer saves everything to a temporary directory, fsyncs, and publishes
  atomically before rotating old checkpoints. Write the completion marker
  inside the temp directory before atomic rename for single-writer POSIX saves,
  or write the marker last after a cross-rank barrier for multi-rank or
  object-store saves; readers and retention always require the marker. *Why:*
  the framework saved and rotated checkpoints before project state finished
  writing, leaving crash directories that silently grafted fresh state onto a
  later policy.
- **L12 Decode everything, then mutate.** Validate schema version, shapes,
  world size, and every required field before touching live state (using a safe
  deserializer per G26). Write every field explicitly (including nulls); never
  infer meaning from whether a key is present. Unknown keys are errors.
- **L13 A checkpoint carries its identity.** Save weights plus model family,
  full resolved config, content fingerprints (tokenizer files, chat template,
  data, verifier version), world size, all RNG states, loader and sampler
  state, every clock affecting continuation, and every stateful buffer (replay
  queues, EMAs, curricula). On resume, reject any config difference by default
  unless that field is explicitly marked resume-compatible. Refuse to extend a
  decaying schedule on exact resume (changing total steps alters the decay
  curve). *Why:* only 1 of 99 fields affecting training state was checked on
  resume, and a replay queue lived only in memory.
- **L14 Resume is correct only if the next batch matches.** The first batch
  after resume must match an uninterrupted run; stateful samplers restore saved
  state rather than replaying draws. If exact resume holds only at certain
  boundaries, save only there.

## Numerics

- **L15 Compute log-probabilities with `log_softmax` on `fp32` logits.** Never
  use `log(softmax)`. Keep precision boundaries explicit: cast from the `bf16`
  policy at the boundary, compute small-denominator statistics in `fp64`, and
  store log-probs in `fp32`. *Why:* `log(softmax)` produced `NaN` from
  `0 · (−∞)` on large vocabularies.
- **L16 Non-finite values are fatal.** Non-finite loss, gradients, or
  parameters raise with step, rank, operation, and shape. Optimizer-skipped
  (AMP) steps raise or are counted, and step and scheduler clocks advance only
  on executed updates. If an inner optimization or helper update modifies state
  and fails (including `NaN` or `Inf`), restore every variable it changed
  before broadcasting or saving.

## Data and evaluation

- **L17 Join by stable identity.** Never join by row position or a sort order
  that happens to match. Trust an ID only to mean what its creator actually
  guarantees—a content hash is not a full item identity because duplicate text
  shares a hash. Union sharded result files rather than picking one.
- **L18 Keep held-out data disjoint by construction, and check it.** Use a
  separate seed or offset and verify zero overlap. Curricula and samplers must
  exclude held-out items from training, not just from evaluation.
- **L19 The tokenizer owns chat serialization.** Use one encoder across
  generation, supervised targets, and multi-turn continuation. Build supervised
  targets as the suffix of the full templated conversation and verify the
  tokenized prompt prefix matches exactly. Raise on truncation unless
  explicitly enabled; verify the count of unmasked label tokens matches the
  expected response length; ensure `pad_token_id != eos_token_id` (or mask
  padding via the attention mask rather than token ID) so real EOS tokens stay
  in the loss; and isolate attention masks and position IDs across packed
  sequences.
- **L20 Evaluation only reads; it never changes training state.** Load a
  complete published checkpoint, use evaluation's own seeded RNG and a fixed
  eval set shared across runs, write a machine-readable record, and never
  mutate training state, buffers, clocks, or estimators. Evaluate the final
  checkpoint explicitly. *Why:* a framework's eval path routed through the
  training generate-and-score step and drew from the training RNG, so eval
  cadence changed training.

## Metrics, logging, and operations

- **L21 Metrics observe; they never steer.** Keep producers separate from
  sinks; callbacks and loggers only observe and never mutate training state or
  issue collectives. Define what each metric averages over, its units, how it
  reduces across ranks and windows, and what it reports on zero samples; log
  only globally reduced values or suffix `/rank0`.
- **L22 Count every training fallback and clear stale diagnostics.** Fallbacks
  should be rare (`core.md` Rule 10); every declared fallback, rollback,
  skipped update, or resample increments a counter logged on every step and
  saved in checkpoints. Emit a failure flag and clear stale diagnostic values
  on failure (G31). *Why:* a failing diagnostic kept re-publishing its last
  good value and looked healthy.
- **L23 Keep the hot path clean.** Avoid per-step `.item()`, `.tolist()`, host
  syncs, diagnostic collectives, or full recomputes; accumulate on device and
  reduce once per log interval. Measure before optimizing.
- **L24 Record each run's cost and status.** Save peak memory, duration, and
  final status (including failure) next to every checkpoint.
- **L25 Keep a one-step smoke test.** Run a tiny model through the full loop
  for one step on CPU in CI to verify plumbing (not learning).
- **L26 Operations and failure recovery.**
  - Ensure remote jobs always stop cleanly (hard runtime limit, cleanup in
    `finally`).
  - Use determinism to debug: replay a loss spike from the last checkpoint—an
    identical replay points to code or data, a divergent one to hardware,
    unrecorded state, or nondeterministic execution.
  - After a distributed failure, keep every rank's logs and the last complete
    checkpoint ID intact before changing anything; find the first failing rank
    and the divergent decision rather than the collective that timed out;
    restart only after every process and writer from the failed run has
    stopped.
