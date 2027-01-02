# General coding pack

Concrete coding and architecture practices for repositories using `core.md`.
Rule IDs stay stable (newer rules keep appended numbers in their section).
Examples use Python; the ideas apply in any language. Apply only what your
workload needs—never bolt distributed systems, rolling deploys, or sandboxing
onto code that does not need them. Check `AGENTS.md` for declared contracts
(G14, G15, G26) before changing schemas or external behavior.

## Architecture and design

- **G30 Model data, invariants, and state transitions first.**
  - Define core domain records, invariants, and multi-step lifecycles as
    explicit state machines (valid states, legal transitions, terminal states,
    allowed triggers) before writing control flow. Trace dominant access
    patterns (reads, writes, lookups, iteration, serialization) and pick data
    structures that eliminate special cases—when branches tangle, revisit the
    representation first.
  - Resolve explicit and implied cross-entity facts once at the read boundary
    into one compiled read model and hand explicit state forward; never discard
    known discriminants into `None` or raw strings, and never infer workflow
    progress from side effects (such as file existence or missing-object
    exceptions). Enforce uniqueness, referential integrity, and legal
    transitions at the storage boundary (constraints, conditional or versioned
    updates) rather than only in memory under concurrency. Keep
    source-of-truth state separate from caches or derived views with one owner
    for refreshing and invalidating each; never treat a cache or derived view
    as a source of truth.
- **G13 Design deep modules and earn every abstraction.**
  - Hide real behavior behind a small, hard-to-misuse interface where callers
    and tests share one entry point; never expose internals just for tests.
    Sketch one different competing design before committing to a new mechanism.
  - Apply the deletion test: if removing a module makes complexity vanish, it
    was a pass-through; if complexity reappears in callers, it earns its place.
    Prefer plain functions over speculative factories, registries, managers, or
    repository wrappers. Reject rule-gaming abstractions (single-use argument
    bundles or splitting cohesive single-job modules solely to satisfy length
    or parameter limits) and never "solve it twice" by shipping a fix alongside
    a companion wrapper or prose workaround that the fix already covers. Wait
    for a second real caller before abstracting local variants; **do** wrap a
    *single* remote or third-party boundary (external API, clock, sandbox) to
    keep core logic pure, while testing local files and databases directly.
  - Share code only for one concept that changes together; split helpers that
    grow caller-specific flags. Prefer composition over inheritance, and prefer
    the standard library, declared schemas, and parsed structures over custom
    wrappers or string manipulation. Never add a dependency for a small stdlib
    job, never hand-roll security, parsing, or time-zone code when a trusted
    library exists, and pin dependencies with lockfiles. In AI and agentic
    software, keep deterministic plumbing, state, and hard enforcement in
    boring code, and leave genuine semantic judgment to the model rather than
    faking judgment with brittle heuristics or stuffing deterministic plumbing
    into prompts.
- **G25 Dependencies point from consumer to owner.** Keep module imports
  acyclic; prefer small, focused module entry points over catch-all re-export
  barrels that couple unrelated callers and invite cycles. Core modules never
  import concrete adapters, pure domain types never live inside adapter-wiring
  modules (so core code does not transitively pull in database or SDK drivers),
  and libraries never import entry-point scripts. Keep orchestration, I/O, and
  storage or third-party SDK types in the outer layer, translating them into
  domain types at the boundary. Never piggyback an unrelated job onto an
  existing handle or module just because callers already hold it. Fix import
  cycles by fixing ownership—never by hiding them behind local or lazy imports,
  type-only imports, string annotations, or mediating registries (lazy imports
  at CLI subcommands or optional-dependency boundaries are fine).
- **G10 Wire dependencies in one place.** Build the object graph once, in
  dependency order, at startup. Pass required collaborators as required
  constructor parameters; keep constructors free of I/O and side effects; avoid
  fat context objects that bundle static config with active runtime state
  (forcing read-only paths to construct half-valid objects), setter injection,
  back-references, reaching into private internals, or hidden thread-local,
  context-variable, or environment state outside startup. *Why:*
  post-construction wiring and 50+ private accesses produced 42 "is the trainer
  present?" checks.
- **G11 Declare once, derive everywhere.** Keep defaults, allowed options per
  variant, and domain properties on the owning config or type, deriving CLIs
  and docs from it. Keep one definition per formula, objective, and record
  type, never reuse a field with a new meaning, and keep machine-specific
  values (paths, ports, environment names) out of code. Reuse the repo's sound
  existing pattern for a solved problem (never legacy rot); a second pattern
  needs a stated reason. *Why:* parallel default tables and dual sources of
  truth drifted.
- **G12 Give each variant its own type.** Model variants with separate types
  (sum types) so irrelevant options cannot even be set, instead of one flat
  config guarded by "must equal default." Enforce exhaustive matching at
  compile or typecheck time wherever the language supports it—never hide a
  newly added variant behind a silent wildcard `else` or `default`. Prefer
  named presets over independent boolean flags; expose a setting only for a
  real use case, otherwise keep a named constant beside what it governs.
  *Why:* eight toggles created 256 mostly untested modes.
- **G15 Skip backward compatibility by default; evolve declared contracts
  safely.**
  - Default to a clean break (`core.md` Rule 7): migrate all call sites,
    regenerate internal artifacts, and delete old signatures, aliases, and
    fallbacks (ask if live external consumers are uncertain). Never expose
    internal code symbol names directly as persisted or external contracts so
    internal refactors stay free, and during module rewrites classify every
    legacy mechanism as *Needed*, *Dropped*, or *Moved* instead of porting dead
    workarounds.
  - Add compatibility only when requested or declared in `AGENTS.md` or project
    specs (public API, wire format, or rolling `N`/`N-1` database). For
    declared live contracts, use expand–contract: add the new form keeping `N`
    to `N-1` rollback safe, separate non-locking schema changes from chunked,
    idempotent, resumable backfills, and remove old paths once zero old readers
    remain. Keep a lasting branch only for a declared deprecation policy, live
    wire or persisted contract, named in-flight experiment, or unpinnable
    third-party version gap—and cite that reason at the site.

## Before changing code

- **G1 Evidence matches the claim.**
  - Quantities need measurements; "all callers" or "only writer" needs
    enumeration; library behavior needs reading installed source; mathematical
    or algorithmic claims need derivation. Treat old or external code as
    behavioral evidence, not a template—never copy its workarounds or patches.
    On fast-moving external models, tools, and APIs, verify current official
    releases and docs rather than trusting months-old summaries or memory;
    never cite an external URL, issue, or documentation reference you have not
    actually opened and verified.
  - Before drawing conclusions from a search of code, logs, data, or the web,
    ask whether the opposite answer could have turned up in that query:
    enumerate the relevant population neutrally before attributing causes
    (keeping unclassified remainders visible), rebuild biased samples rather
    than searching for the opposite guess, and disclose coverage gaps.
  - Performance claims need a profiled bottleneck (never guessed from code),
    repeated runs on realistic workloads with errors counted, and proof the
    work ran inside the timed region; cut unnecessary work before
    micro-optimizing. *Why:* unchecked memory of a framework contract nearly
    pinned an end-of-life release, and unvetted benchmarks routinely measure
    caches or skipped work.
- **G2 Make reports concrete and check claims with real values.** Restate vague
  reports as exact inputs, config, trigger or step, and failure; read the code,
  callers, and callees, and walk one failing path before planning. Before
  handing off behavioral claims, plug edge constants into formulas, check every
  input kind a predicate can receive (`bool`, numeric flag, single-element
  array), and trace full value and resource lifecycles across entry, failure,
  and shutdown paths. A label like "runs once per step" is a claim to verify,
  not a fact. *Why:* pre-exploration plans target non-existent bugs, and
  unchecked labels disagree with execution.
- **G3 Reason wide, edit narrow.** Before editing (`core.md` Rule 8), check the
  ownership map and the real import and call graph (including scripts, tests,
  and dynamic dispatch) alongside design docs and covering invariant notes.
  Keep edits scoped to the current task, surface downstream ripples rather than
  silently widening scope, and update `docs/design.md`, the ownership map, or
  folder-local invariant notes (with owner sign-off when stated intent changes)
  whenever boundaries, stage interactions, or deliberate rules change.

## Boundaries, errors, and security

- **G4 The guard test.**
  - Following `core.md` Rule 4, ask of every branch, default, and error
    handler: (1) can the invalid state be made impossible? (2) can a real
    caller or producer emit it? (3) does omitting it cause silent harm or
    misattribute blame (such as reporting a user-fixable problem as a system
    bug), or combine repeated checks at one boundary? A synthetic probe proves
    only how code reacts—never that the real workflow produces that input.
  - Fix ownership first; drop checks for states earlier code, real callers, or
    stated assumptions (`core.md` Rule 7) rule out; otherwise check once at the
    boundary and fail loud (naming the assumption when a real input crosses
    one). Skip defensive type-sniffing (`hasattr`, `getattr`, `isinstance`
    guessing) and normalization layers on typed inputs (handling every variant
    of a known union or enum per G12 is expected). Reserve error handlers for
    real runtime, I/O, or parser failures (like file races)—never optional
    fields, expected workflow states, or normal control flow. *Why:* guards
    were the cheapest local move and spread everywhere.
- **G5 Validate once at entry, including combinations.** Do not let loose
  config or file parsers guess domain types—parse strictly and coerce from one
  canonical table. Validate inputs, coupled fields, and setting combinations
  together at entry, rejecting ignored options and settings that silently
  disable a feature (zero frequency, or a budget rounding down to zero).
  Collect independent errors together rather than stopping at the first,
  raising an explicit error naming what failed, what is needed, and who must
  fix it (caller, operator, or code) instead of returning `None`. Cover every
  path into a gated feature, including cached, diagnostic, and recompute paths.
  *Why:* nine silently-disabling configs shipped while impossible-input guards
  piled up inside.
- **G6 Raise, don't assert.** Use explicit exceptions or typed errors for
  runtime contracts—never debug-only assertions stripped by flags (Python
  `assert` under `-O`, C `NDEBUG`). Enforce statically (`ruff` `S101`) and test
  error paths directly.
- **G7 Fail loud, classify errors, and preserve context.**
  - Separate expected boundary failures (invalid input, not found, conflict,
    transient timeout or rate limit, cancellation) from programmer bugs,
    translating raw database or SDK errors at the boundary when callers act on
    them or raw errors would hide the cause (do not re-wrap errors that already
    fail loudly with path and cause). Never substitute a default for a failed
    external call (returning 0 on an outage looks like a real zero) or swallow
    errors by logging and continuing.
  - Never treat a permission, access, or transient probe error (`EPERM`,
    `EACCES`, `EBUSY`, timeouts, `5xx`) as proof that a process, file, or lock
    is absent or safe to reclaim—only an explicit negative confirmation
    (`ENOENT`, `ESRCH`, `404`) proves absence, and ambiguous probes must fail
    closed.
  - Describe the observed failure state (such as `"session 'abc' not found"`
    rather than only `"session must exist"`), chain the original cause with the
    failing operation, key, and captured subprocess `stderr` rather than only
    an exit code (redacting secrets), and suggest a fix only when the error
    uniquely settles the cause and the fix sits within the reader's authority.
    Retry only classified transient failures at one owning layer within the
    propagated deadline, using bounded exponential backoff with jitter
    (honoring `Retry-After`) and a clear terminal failure.
- **G26 Keep public interfaces narrow and enforce security in code.**
  - Separate public surfaces from internals; pass extensions, callers, or tools
    only the data and capabilities they need. Bind caller or tenant identity
    from verified session or runtime context—never trust a caller or model to
    supply `user_id` or `workspace_id`—and check authorization on every
    protected action.
  - Treat external inputs, persisted payloads, extension or model outputs, and
    untrusted repository content (pull-request code, comments, docs, and branch
    names) as untrusted data, never trusted instructions. Pass them as
    structured parameters (bound SQL queries, argument arrays with `--` before
    untrusted or arbitrary positional arguments, or named environment variables
    quoted in shells), never interpolated into shells, queries, or templates.
    Resolve symlinks to confirm untrusted paths stay inside the allowed root.
    Validate outbound URLs (scheme, resolved destination, redirects), and run
    untrusted or model-generated code inside an OS or container sandbox with
    CPU, memory, disk, and egress limits.
  - Decode external or persisted data with a safe deserializer that cannot
    build arbitrary objects, checking schema version before mutating state.
    Reject unknown keys on owned configs, commands, and strict checkpoints; on
    third-party responses and rolling `N`/`N-1` schemas (G15), copy only
    declared fields into a typed record.
  - Enforce in code any rule whose breach risks money, another user's data,
    irreversible actions, or unbounded spend—prompts are requests, not
    safeguards. Never let an agent-writable note, plan, or memory file override
    constraints or grant execution permissions to the agent it governs.
  - In CI, never execute untrusted code (or load its hooks, plugins, or tool
    configs) in secret-bearing jobs or privileged triggers: run tests without
    secrets and run checkers from the trusted base commit. Isolate AI checkers
    on untrusted code by removing write, shell, and unneeded network tools plus
    OS sandboxing (never relying on shell allow-lists), keeping credentials out
    of agent env/files, and treating checker output as untrusted data; because
    prompt injection can still skew verdicts, AI checks supplement human review.

## State, types, scale, and concurrency

- **G8 Types carry domain meaning.**
  - Use enums and dataclasses for routes, phases, and modes—not multiple
    booleans kept in sync, sentinels, or truthiness on non-booleans. Put units
    in names or types (`_ms`, `_bytes`), specify UTF-8 at text/byte boundaries,
    use exact integer or decimal types for money and discrete counts, and
    reject non-finite (`NaN`/`Inf`) or silently coerced/rounded out-of-set
    values at boundaries (checking parity across target engines).
  - Never bring external data in as `Any`/`any` or silence type errors with
    unchecked casts, inline type-ignore suppressions, or unverified type
    guards—narrow through real parsing or fix the underlying type. Pass related
    values across a boundary as one named record using keyword arguments (not
    positional args, parallel `zip` lists, or untyped dicts/`**kwargs`), return
    one consistent shape (never `result | error_str`), and merge records per
    key without letting missing markers (`None`, `NaN`, `"unknown"`, empty
    containers) overwrite real values. *Why:* one audit counted ~455 truthiness
    sites masking missing and invalid states.
- **G9 Data flows through arguments and returns.** Avoid temporary fields
  stashed on `self` across methods or hooks (use a one-step context object if
  needed) and avoid order-dependent middleware or event chains mutating shared
  state invisibly. Fix implicit call-order dependencies by returning the value
  or proof that the earlier step established rather than relying on a hidden
  prior call. Return results instead of mutating caller arguments, and never
  mutate inside getters. Pass cleaned post-validation values downstream instead
  of raw requested ones. Keep mutable state local—prefer return values, then
  locals, instance fields, module state, and globals last—so any value traces
  in under 30 seconds. Keep each clock or counter (sequence, schema version,
  tick, optimizer step, cursor, retry attempt) as a named value with one owner,
  advanced only when its event runs—never infer one from another or from
  callback order. *Why:* stashing temporary state on `self` desynchronized
  under prefetch and resume.
- **G14 Name scale ceilings and bound growth.** State your operating
  assumptions, scale ceilings, and the concrete evidence or trigger that would
  relax each assumption (`core.md` Rule 7). Put hard limits on in-memory
  caches, histories, buffers, and autonomous or agent loops (step, iteration,
  recursion, and spend caps with an explicit terminal status). Stream large
  inputs instead of loading them whole—explicitly sizing line or frame parser
  buffers for realistic maximum records rather than trusting tiny library
  defaults (such as 64 KB)—and avoid per-item I/O, queries, or full scans
  inside loops (`N+1` or quadratic work) that pass small tests and collapse at
  scale.
- **G16 Fingerprint content, not pointers.** Identity hashes must cover the
  bytes determining behavior—full resolved config, input data, schema, output
  format, and runtime dependency versions (keeping dev tools outside
  fingerprinted code)—using unambiguous length-prefixed framing rather than
  delimiter concatenation, never a path or curated field list. For resumable
  user plans, validate staleness against what the user authored rather than
  expanded live catalogs so adding an unused option does not break in-flight
  work.
- **G27 Own lifecycles, concurrency, and cleanup.**
  - Eliminate shared writers first by giving each worker its own output and
    merging on read; serialize with locks or a single writer only when one
    shared target is required. Match out-of-order completions by unique key—
    never arrival order, slot index, or a shared variable. Treat an async
    command-accepted ack as distinct from settled state; when push and pull
    update the same state, cancel superseded in-flight reads and enforce
    monotonic version or freshness arbitration so stale responses never
    overwrite newer state.
  - Set timeouts on network, IPC, and subprocess calls (plus progress or
    inactivity stall timeouts on long streams), bound waits and queues with
    backpressure or rejection, and isolate slow subscribers on multi-consumer
    fan-out or observer streams with an explicit overflow policy so one slow
    reader never stalls the publisher or healthy readers. Never block an async
    event loop with blocking I/O or heavy CPU, and acquire multiple locks in
    one fixed order.
  - Prefer the language's built-in scoped cleanup over manual teardown for
    every resource (`core.md` Rule 5). Propagate deadlines and cancellation,
    and drain and tear down cleanly on errors, cancellation, and signals in
    reverse dependency order (dependents before shared dependencies) under a
    bounded shutdown deadline. Drain subprocess output or event streams and
    finish post-run artifact flush or sync *before* classifying terminal exit
    outcome, never letting queue overflow or backpressure drop terminal status
    events or dropped-event counts.
  - Validate and prepare before mutating so failures leave prior state intact.
    Validate staged state under the exact schema readers enforce before
    publishing; in continuous queues, watchers, or multi-item workers handling
    independent external or agent items, quarantine malformed poison payloads
    (preserving raw evidence and surfacing the failure per G31) instead of
    crash-looping or silently discarding them, while keeping fail-loud
    rejection for direct requests, startup configs, and canonical state
    stores. Publish durable shared files atomically (for disposable or
    rebuildable outputs, simple delete-on-failure cleanup suffices),
    acknowledge delivery only after durability, and avoid unguarded writes
    across two stores (use transactions, outboxes, or idempotency keys
    verifying pre-state before retrying).
  - Design stateful lifecycle operations to converge cleanly when run twice or
    after crashing between any two steps: on startup or retry, reconcile
    persisted in-flight records, recover orphaned locks safely (verifying
    liveness and ownership per G7), route recovery through the same canonical
    records and completion transitions as normal execution, and terminate or
    converge live workers whose canonical state changed or terminated.
  - Guard event-driven and automated loops against runaway feedback: suppress
    no-op writes to watched state so loops cannot hot-loop, deduplicate
    concurrent event-triggered runs and recurring alerts by work or problem
    key, isolate control, health, and recovery paths from worker backpressure
    or circuit breakers so worker failures cannot lock out recovery, and ensure
    automated failure-recovery handlers escalate to a human rather than
    re-triggering themselves or modifying pipeline rules unreviewed.
- **G28 Own randomness and time, and isolate runs.** Inject RNGs and clocks
  rather than reading global randomness or wall-clock time; use a monotonic
  clock for in-process durations, timeouts, and rate limits, and UTC wall time
  for saved timestamps, external timestamps, and persisted cross-process
  deadlines. Break ties deterministically rather than by incidental iteration
  order. Isolate mutable state per run and worker, and keep core logic separate
  from UI, rendering, or observers (which never mutate state or draw
  randomness).

## Tests

- **G17 Every test should know what bug would make it fail.**
  - Test real contracts, boundaries, and failure modes—pairing happy-path tests
    with invalid-input refusal checks rather than tests echoing code, huge
    tables of unrealistic edge cases that block refactors, post-change
    snapshots proving only themselves, or test fallbacks (`try new else old`)
    that pass when a feature is missing. During generalizing rewrites, verify
    against pre-written functional expectations and check determinism across
    two runs instead of freezing unverified legacy outputs verbatim. Fail loud
    on vacuous-zero checks (zero rows checked or zero traces collected).
  - Use the strongest independent check—a formula or spec, a property (order
    invariance, round-trip, differential comparison), or defining invariants—
    and test small finite domains exhaustively. For complex state machines,
    concurrency, retries, or persistence, verify invariants over generated
    inputs and interleaved transitions (property or stateful tests, or model
    checking), reproducing any abstract counterexample in real code. On
    concurrent code, run the language's race detector or sanitizer, assert zero
    leaked tasks, threads, or handles after teardown, and write bounded-timeout
    deadlock and cancellation regression tests using deterministic
    synchronization rather than sleeps.
- **G18 Mock only at true boundaries and inject faults deterministically.**
  Mock only remote or third-party boundaries, time, or randomness—never owned
  internal collaborators (test local files and databases directly per G13).
  Ground boundary mocks in recorded responses, contract tests, or dependency
  source and types so they cannot drift. Inject faults deterministically at the
  exact boundary with a stub tripping on call `K`, not contrived inputs or toy
  one-step fakes.
- **G19 Test real shapes and behavior, not source text.** Exercise real allowed
  shapes (duplicate or non-contiguous IDs, ragged lengths). Before refactoring,
  put a passing behavior test on the public interface; test through public
  interfaces so tests survive refactors, replacing obsolete internal tests when
  simplifying modules. Audit what test harnesses fake so no real integration
  boundary is mocked everywhere or only tested through an extracted helper.
  Keep entry scripts as thin `main(argv)` wrappers over importable functions;
  never assert on source strings or add test-only branches to production code.
  Pin seeds and clocks (G28), parameterize across branch-selecting inputs,
  assert invariants rather than incidental details (dict order, log wording,
  private fields), and name required external artifacts.
- **G20 Tests live in version control and are counted.** Organize by behavior
  or invariant, run as the gate, and check both exit code and test count (a run
  can print passes yet exit non-zero on teardown). Promote every security or
  isolation attack probe straight into the automated test suite, and validate
  rendered queries or statements after placeholder substitution. Never hide
  flaky tests with sleeps, retries, or skips. *Why:* a 28k-line suite sat
  gitignored while a partial subset served as the gate for weeks.

## Readability, integration, and operations

- **G21 Re-read whole modules and sweep by principle.** Re-read every touched
  module (or the owning section in oversized legacy files), not just diff
  hunks—stale sentences rarely show up in a text search. Treat moved or renamed
  code as new code (checking the destination module for name shadowing), and
  sweep affected docs and contracts by *changed behavior* rather than only
  renamed symbols. When review finds `N` issues, scan the touched area for
  other violations of the same *principle*, not just the same text pattern,
  tracing each candidate at its call sites with no blanket exemptions until a
  pass finds nothing new; note out-of-scope instances separately (G3). *Why:* a
  pattern-matching audit exempting "just one clean optional" missed most of
  ~455 sites.
- **G22 Write code for humans to read in one pass.**
  - Use one clear, specific, grep-searchable domain name per concept across
    code, config, metrics, and docs—avoid vague short names that pollute search
    or need comments, and whenever prose needs an *"also called ..."* bridge
    sentence, retire the synonym everywhere. Keep control flow flat (early
    returns over nesting, one abstraction level per function, happy path on the
    left) without tiny single-call helpers or sprawling functions mixing
    parsing, logic, and I/O. Comments never fix indirect code.
  - Dense is not concise: unpack once, drop unused work, prefer clear
    conditionals over boolean arithmetic (`sum` on boolean masks is fine),
    avoid nested comprehensions or chained inline conditionals, and never split
    a function or cohesive module just to beat a line limit.
  - Turn comment-only rules ("must hold lock X," "must run after Y") into
    types, structure, or checks. Comments stand alone—state the invariant at
    the line without pointing to movable rule numbers, doc sections, or review
    history; stale comments are defects. State non-obvious math locally
    (equation, symbols, shapes, signs, units, update direction).
  - Keep one owning durable doc per topic, citing module or function names
    rather than `file:line` numbers that rot. Keep live docs (`README`,
    architecture overviews, invariant notes) present-tense and synced with
    code, while dating point-in-time historical records (decision records,
    postmortems, research notes), anchoring their code or external claims to
    commits or versions instead of bare `"currently"`, and marking superseded
    entries rather than silently rewriting history.
  - For high-stakes areas with semantic, negative, or business-rationale
    invariants that types, linters, and tests cannot express cleanly ("no
    external error leaks internal IDs", "rounding always favors the customer
    because finance requires it"), keep a short, folder-local invariant note
    beside the code it governs—strictly scoped to that folder, stating only
    falsifiable claims checkable by reading code plus a one-line *why*, and
    never duplicating what deterministic checks already enforce. Treat code as
    truth for behavior and the invariant note as truth for stated intent: never
    silently weaken or rewrite an invariant note to pass a check.
  - User- and model-facing text (CLI output, docs, READMEs, UI copy, prompts)
    explains what happened, where, and what comes next in plain words, uses
    concrete actors as subjects and real actions as verbs without filler
    written for effect (no puffery, hollow padding, `"not X, but Y"` slogans,
    or decorative formatting—and prefer plain prose over bullet walls in
    narrative writing), stays synced with code (checking public examples and
    API coverage in CI rather than by memory where stakes warrant), stands
    alone without chat or draft history, and is verified on the real rendered
    surface where readers actually see it (not only headless logs).
  - Treat AI prompts and skills like behavioral code: lead with the goal,
    missing domain context, and checkable completion criteria rather than
    cached live environment lookups or rigid step recipes. Keep trigger
    conditions in metadata, keep mandatory behavior self-contained (explicitly
    distinguishing skill-folder paths from workspace paths when a skill reads
    both), pair hard prohibitions with positive targets and one decider per
    behavior, and never rely on one tool's private memory or ask for data the
    system already holds. Test changed reusable skills in a fresh session
    outside the authoring repo with a prompt that does not name them (and
    project-local skills in a fresh session inside their target repo).
- **G23 Persist results incrementally for long-running jobs.** Save completed
  work beside its config so interrupted batch, simulation, or experiment runs
  keep their progress.
- **G24 Keep secrets out of repositories and transcripts.** Keep environment
  files outside the repository and never read secret files (such as `.env`)
  into agent context—check variable names only and let the program load them.
  Collect human-only credentials out of band (via native login flows, secret
  managers, or—for multi-step or repeatable setup—a small resumable local
  script with hidden input and confirmation gates before irreversible actions),
  never through chat transcripts. Back secret-file denies in your coding tool's
  permission or sandbox settings (avoid repo-wide ignore patterns that also
  blind developer agents to real source files), isolate child environments with
  explicit allow-lists, scrub parent-injected secrets from captured child
  output (`stderr`, logs, reports), and rotate anything that leaks.
- **G29 Automate non-trivial repetitive work with a small script.** For bulk
  edits, migrations, or multi-file checks, do the first unit by hand to surface
  real edge cases, then write the smallest deterministic, rerunnable script for
  the rest—never a framework.
- **G31 Make failures and degradation observable.** Emit structured logs or
  counters (with correlation IDs at service or job boundaries, not scattered
  prints in inner logic) for every declared fallback, retry, timeout,
  truncation, or dropped item, and clear stale diagnostic, health, or
  active-phase status on failure, normal completion, or interruption instead of
  re-publishing the last value. Redact secrets and personal data in logs,
  errors, and traces. Keep CLI diagnostics on `stderr`, machine-readable output
  on `stdout`, and return meaningful non-zero exit codes on failure.
