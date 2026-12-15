# General coding pack

Coding and architecture craft for any repository that uses `core.md`. Rule IDs
are stable across revisions. Examples use Python, though the principles apply
in any language. Apply only the mechanisms your actual operating assumptions
and workload earn—do not bolt distributed-system, rolling-deploy, or sandbox
machinery onto code whose envelope does not require it. Check `AGENTS.md` for
public-interface, persisted-data, and operating-assumption contracts (G15,
G26) before changing schemas or external behavior.

## Architecture and design

- **G30 Model data, invariants, and state transitions first.**
  - Before writing control flow or classes, define the core domain records,
    their invariants, and any multi-step lifecycle as an explicit state machine
    (valid states, legal transitions, terminal states, and who may trigger each
    transition). Choose the data representation that makes core operations
    straightforward and eliminates special cases—when control flow grows
    tangled with edge-case branches, revisit the data structure before adding
    more branches. Enforce uniqueness, referential integrity, and legal state
    transitions at the storage boundary (constraints, conditional or versioned
    updates) rather than relying solely on in-memory checks under concurrency.
  - Separate authoritative source-of-truth state from derived views, caches, or
    projections, naming an explicit invalidation or freshness owner for each;
    never let a derived view become an implicit source of truth.
- **G13 Design deep modules and earn every abstraction.**
  - Put substantial behavior behind a small, hard-to-misuse interface where
    callers and tests cross the same seam; never expose internal seams just for
    tests. Sketch a materially different second design before committing to a
    new mechanism.
  - Apply the deletion test: if removing a module makes complexity vanish, it
    was a pass-through; if complexity reappears in callers, it earns its place.
    Prefer direct functions and plain modules over speculative factories,
    registries, managers, or repository wrappers. Wait for a second concrete
    caller before abstracting *in-process* domain variants or adding extension
    points; **do** put a narrow interface (port) in front of a *single* remote
    or third-party boundary (remote service, external API, clock, sandbox) when
    that keeps core logic pure and testable. Test local I/O (temp files,
    embedded or local databases) directly through your real interface rather
    than behind a fake repository.
  - Share code when callers share one concept that must change together; keep
    independently evolving code separate, and split a shared helper back apart
    if it starts growing caller-specific mode flags. Prefer composition over
    inheritance.
  - Prefer the standard library, declared schemas, parsed structures, and
    native scoped cleanup (G27) over hand-rolled wrappers or string surgery on
    structured data. Do not add a third-party dependency for a small
    standard-library job, do not hand-roll security, parsing, or time-zone
    primitives when a vetted library exists, and pin dependencies with
    lockfiles for reproducible builds.
- **G25 Dependencies point from consumer to owner.** The module import graph is
  acyclic, core modules never import concrete adapters, and library code never
  imports entry-point scripts. Orchestration, I/O, and storage or third-party
  SDK types stay in the outer layer—translate them into domain types at the
  boundary so the inner library has no operational side effects or vendor
  lock-in. Fix a cycle by correcting ownership, not by hiding it behind local
  or lazy imports, type-only imports, string annotations, or a mediating
  registry (lazy imports at CLI subcommands or optional-dependency boundaries
  are fine).
- **G10 One composition root.** Build the object graph once, in dependency
  order. Required collaborators are required constructor parameters; keep
  constructors free of I/O and hidden side effects; avoid setter injection,
  back-references, reaching into other objects' private fields, or ambient
  thread-local, context-variable, or environment state outside the composition
  root. *Why:* a post-construction wiring sequence and 50+ cross-object private
  accesses produced 42 "is the trainer present?" checks.
- **G11 Declare once, derive everywhere.**
  - Defaults, allowed knobs per variant, and domain properties live on the
    owning config or type; CLIs and docs derive from it. Keep one definition per
    formula, objective, and record type, and never reuse a field with a new
    meaning. Keep machine-specific values (paths, ports, environment names) out
    of code.
  - Solve a problem the repository already solves with its sound existing shape
    (never copying broken workarounds or legacy rot); a second pattern for the
    same problem needs a stated reason.
  - *Why:* parallel default tables and two sources of truth for one property
    drifted.
- **G12 Variants are sum types.** Give each variant its own config or type so
  irrelevant knobs are unrepresentable, instead of a flat product guarded by
  "must equal default". Prefer named presets over independent boolean flags,
  and expose a choice as a configuration knob only when a real use case needs
  it—otherwise keep one named constant beside what it governs. *Why:* eight
  toggles made 256 mostly untested modes.
- **G15 Skip backward compatibility by default; evolve declared contracts safely.**
  - By default, make a clean break: migrate every call site in the same change,
    regenerate internal artifacts, and delete old signatures, aliases,
    deprecated flags, and legacy format fallbacks.
  - Add backward compatibility or expand–contract migration only when
    explicitly requested by the user or declared as a live contract in
    `AGENTS.md` or project authority docs (such as a public API, published wire
    format, or live rolling `N`/`N-1` database). Never guess and keep shims
    "just in case"—ask if live external or persisted consumers are uncertain.
  - When a declared live contract requires evolution, sequence it as
    expand–contract: add the new form while keeping `N -> N-1` rollback safe,
    separate non-locking schema changes from chunked, idempotent, resumable
    data backfills, and delete old paths and temporary rollout gates once zero
    readers remain. Keep a lasting compatibility branch only for a declared
    public deprecation policy (G26), a live persisted or wire contract, a named
    long-running experiment in flight, or third-party version differences in a
    repository that cannot pin its stack—and cite that reason at the site.

## Before changing code

- **G1 Evidence matches the claim.**
  - A quantity needs a measurement; "all callers" or "the only writer" needs an
    enumeration; library behavior needs a read of the installed source; a method
    claim needs a derivation. An old or external implementation is evidence
    about behavior, not a template: separate the parts that implement the
    specification from local scaffolding, and do not copy its workarounds, debug
    branches, or compatibility patches.
  - A performance claim needs a profiled limiting resource (never guessed from
    code), repeated runs on realistic workloads with errors counted, and
    confirmation the work actually ran inside the timed region; eliminate or
    defer unnecessary work before micro-optimizing.
  - *Why:* a remembered claim about a framework's extension contract nearly
    pinned a project to an end-of-life version; only reading the wheel caught
    it, and unvetted benchmarks routinely measure caches, errors, or skipped
    work.
- **G2 Make the report concrete, read the path, and check claims with real
  values.**
  - Before changing code, restate a vague report as an exact input,
    configuration, step, and observed failure; read the named code plus its
    callers and callees, and walk one failing path to the exact state where it
    fires before planning.
  - Before handing off a behavioral claim, check it with real values: plug the
    actual constants into formulas at their edges, enumerate every input kind a
    predicate can receive (for example, a Python `bool`, a numeric flag, and a
    single-element array differ), and walk each value's and resource's full
    lifecycle from every entry point—including every failure or shutdown path a
    new option or boundary introduces. A label such as "runs once per step" is a
    claim to walk, not a fact.
  - *Why:* plans drafted before exploration act on problems that do not exist,
    and unchecked labels often disagree with real execution.
- **G3 Reason wide, edit narrow.** Build the real import and call graph for
  every symbol you touch (including scripts, tests, and dynamic dispatch). Keep
  the edit to the current claim; surface a ripple outside it instead of silently
  widening the change.

## Boundaries, errors, and security

- **G4 The guard test (hard shell, clean core).**
  - Be defensive at external and untrusted boundaries—parse once into valid
    domain types (G5), handle real runtime or I/O failures (G7), and enforce
    security gates in code (G26)—then trust your own types and callers inside
    so programmer bugs fail fast instead of hiding behind internal guards.
  - Ask of every branch, optional default, and error handler, yours or a
    reviewer's: (1) can the invalid state be made unrepresentable instead?
    (2) can any real caller or producer emit this case? (3) does it turn a
    silent failure into a loud one, or consolidate repeated downstream checks at
    one entry boundary?
  - Act on the answer: restructure the ownership or state away (best); keep no
    check for states earlier code, real callers, or stated operating
    assumptions already rule out; or check once at the boundary and fail
    loudly. Outside security boundaries, a rare real-workflow case only needs
    to fail loudly, and an imagined or out-of-envelope scenario gets a stated
    assumption—never speculative handling code.
  - Stable typed inputs get no defensive type-sniffing (`hasattr`, `getattr`,
    or `isinstance` guessing) and no normalize/sanitize layer (exhaustive
    dispatch over a closed sum type per G12 is expected). Reserve error handlers
    for real runtime, I/O, or parser failures (such as avoiding check-then-act
    file races)—never for expected optional fields or normal control flow.
  - *Why:* guards were the cheapest local move and metastasized.
- **G5 Validate once, at entry, including combinations.**
  - Validate configuration and inputs at the boundary, including cross-field
    validity regimes, then trust the types downstream. Reject knobs the selected
    variant ignores and settings that silently defeat a mechanism (a frequency
    of 0, a budget that floors to 0).
  - Collect independent validation problems at entry rather than stopping at the
    first, and raise an explicit error where the fact is known (naming what
    failed, what is needed, and whose input or fix it is—caller or operator vs.
    code) instead of returning `None` for callers to branch on.
  - A gate covers every path into the behavior it protects, including cached
    fallbacks, diagnostic paths, and helpers that recompute when given a missing
    input.
  - *Why:* nine configurations that silently disabled mechanisms shipped, while
    impossible-input guards piled up inside.
- **G6 Raise, don't assert.** Runtime contract checks use explicit exceptions
  or typed errors, never debug-only assertions that compiler or runtime flags
  can strip (such as Python `assert` under `-O` or C `NDEBUG`). Enforce this
  statically with a lint rule (such as `ruff` `S101`) and verify runtime error
  paths directly.
- **G7 Fail loud, classify errors, and preserve context.**
  - Separate expected caller or boundary failures (invalid input, not found,
    conflict, transient timeout or rate limit, cancellation) from programmer
    invariant violations, and translate raw database or third-party SDK errors
    at the boundary so callers can handle or retry predictably without coupling
    to internal libraries.
  - Never substitute a default value for a failed external call (an outage
    returning 0 looks like a real zero result), and never swallow errors in a
    broad handler that only logs and continues.
  - When re-raising across a boundary, chain the original cause and include the
    failing operation and identifying key (without leaking secrets). Retries
    apply only to classified transient failures at one owning layer within the
    propagated deadline budget, using exponential backoff with jitter (honoring
    `Retry-After` when present), a hard bound, and an explicit terminal state.
- **G26 Keep public interfaces narrow and enforce security boundaries in code.**
  - Separate the documented public surface from private internals, and pass
    extensions, callers, or external tools only the narrow interface and data
    they need. Bind caller or tenant identity from the verified session or
    runtime context in code, never trust an untrusted caller or model to supply
    its own identity (such as `user_id` or `workspace_id`) as an input, and
    enforce authorization against that bound identity on every protected
    resource or action.
  - Treat external inputs, persisted payloads, and extension outputs as
    untrusted data, never trusted instructions. Pass untrusted values as
    structured parameters (bound query parameters, argument arrays), never
    interpolated into shell commands, queries, or templates. Canonicalize
    untrusted file paths (resolving symlinks) and verify containment inside an
    allowed root before reading, writing, or extracting, and validate untrusted
    URLs (scheme, resolved destination, and redirects) before making outbound
    requests. Execute untrusted or model-generated code only inside an OS or
    container sandbox with explicit CPU, memory, disk, and network-egress
    bounds.
  - Decode external or persisted data with a safe deserializer that cannot
    construct arbitrary objects, and validate schema version before mutating
    live state. Reject unknown keys on owned configs, commands, and strict
    checkpoints where typos silently alter behavior; on third-party responses
    and forward-compatible `N`/`N-1` schemas (G15), explicitly project only
    declared fields into a typed boundary record rather than passing raw
    mappings into live state.
  - Sort every rule by what someone loses if it is ignored: money, another
    user's data, irreversible external actions, or unbounded spend must be
    enforced in code (a prompt sentence or convention is a request, not a
    safeguard).

## State, types, scale, and concurrency

- **G8 Types carry domain meaning.**
  - Use enums and dataclasses for routes, phases, and modes—not cooperating
    booleans, sentinels, or truthiness on non-bools. Encode units in names or
    types (such as `_ms`, `_bytes`) and specify UTF-8 explicitly at text/byte
    boundaries; use exact integer or decimal types (never binary floats) for
    money and discrete quantities, and reject non-finite (`NaN`/`Inf`) values at
    numeric boundaries.
  - Same-shaped values crossing a boundary together travel as one named record,
    constructed by name rather than positional arguments, parallel sequences
    synced by `zip`, or untyped `dict[str, Any]` / `**kwargs` bags. Return one
    consistent shape (never `result | error_str` discriminated by `isinstance`).
  - When merging records, merge per key and never let a missing marker (`None`,
    NaN, "unknown", an empty container) overwrite a real value.
  - *Why:* one audit counted about 455 truthiness sites masking missing and
    invalid states across a single codebase.
- **G9 Data flows through arguments and returns.**
  - No scratch fields written by one method or hook and read by another (use a
    per-step context object with a one-step lifetime if needed), and no
    order-dependent middleware or event-bus chains that mutate shared state
    invisibly. Return results rather than mutating caller arguments in place,
    and never mutate in getters.
  - After validation, normalization, or commit adjusts a value, downstream
    state uses the applied value rather than the original requested one.
  - Shrink mutable state scope (`returns > locals > fields > module state >
    globals`) so a newcomer can trace where a value comes from and what can
    change it in under 30 seconds.
  - Each clock or counter (sequence number, state or schema version, simulation
    tick, optimizer step, cursor, retry attempt) is a separate named value with
    one owner, advanced only when its event executes; never infer one clock from
    another or from callback order.
  - *Why:* stash-on-self channels desynchronized under prefetch and resume.
- **G14 State operating assumptions, name ceilings, and bound growth.** Resolve
  unrealistic or out-of-envelope scenarios by stating the operating assumptions
  and scale ceiling the implementation holds under—enforcing a ceiling at the
  boundary only when crossing it would fail silently or breach trust, rather
  than writing speculative code for scenarios outside that envelope. Bound
  in-memory caches, histories, buffers, and autonomous or agent loops (hard
  step, iteration, recursion, and spend caps with an explicit terminal status);
  stream large inputs instead of loading them whole; and avoid per-item I/O,
  queries, or full scans inside loops (`N+1` or accidental quadratic work) that
  pass on small tests and collapse at real scale.
- **G16 Fingerprint content, not pointers.** Identity hashes cover the bytes
  that determine behavior (full resolved config, input data, schema, and model
  or dependency artifacts), never a path or a curated field list.
- **G27 Own lifecycles, concurrency, and cleanup.**
  - When concurrent actors might write the same file, key, or object, eliminate
    the sharing first (give each actor its own output and merge where read);
    serialize structurally with locks or a single writer only when one shared
    target is a real invariant.
  - Reconnect overlapping or out-of-order completions to their originating item
    by a stable unique key—never by arrival order, slot index, or a mutable
    shared variable.
  - Every resource with a lifecycle (processes, background tasks, connections,
    locks, temp files, worker pools, sandboxes) has one owner that creates,
    tracks, and cleans it up in one scope, preferring the language's built-in
    scoped cleanup over manual teardown helpers. Set explicit timeouts on every
    network, IPC, and subprocess call, bound waits and queues with an explicit
    backpressure or rejection policy, propagate deadlines and cancellation, and
    drain in-flight work cleanly on errors and termination signals. Do not
    block an async event loop with synchronous I/O or heavy CPU work, and
    acquire multiple locks in one fixed order.
  - Validate and prepare before mutating so a mid-operation failure leaves prior
    state intact. Publish files atomically, signal completion or acknowledge
    external delivery only after the required state change is durable, and
    avoid unguarded cross-store dual-writes by using transactional boundaries,
    durable outboxes, or idempotency keys (verifying pre-state or idempotency
    before retrying).
- **G28 Own nondeterminism and isolate state across runs.**
  - Own and inject randomness and time rather than calling global RNGs or
    wall-clock time; use a monotonic clock for elapsed durations, timeouts, and
    rate limits, and UTC wall-clock time for persisted or external timestamps.
    Break ties deterministically rather than by incidental iteration order.
  - Isolate mutable state per run and per concurrent worker so nothing leaks
    across resets or tasks, and keep core domain logic separate from UI,
    rendering, or observers (which never mutate state or consume RNG).

## Tests

- **G17 Every test names the mutation that fails it.**
  - A test whose failure cannot be provoked is decoration; focus tests on real
    contracts, boundaries, and failure modes rather than unrequested internal
    tests that echo the implementation or bloated matrices of unrealistic,
    out-of-envelope permutations that turn into refactoring cement. A golden
    captured after the change proves only itself, and a fallback branch inside
    a test (`try new way, else old way`) passes precisely when the behavior is
    missing.
  - Use the strongest independent oracle available—derived (computed from
    definition), relational (order invariance, round-trip/reset, or differential
    old-vs-new output on identical inputs), or characterizing (defining
    properties)—and test small finite input domains exhaustively rather than
    sampling.
  - For non-trivial state machines, concurrency, retries, or persistence
    lifecycles, verify invariants over generated inputs and interleaved
    transition sequences (property-based or stateful tests, or lightweight model
    checking for subtle protocols). Treat any abstract model counterexample as a
    hypothesis until reproduced in the real implementation.
- **G18 Mock only at true boundaries and inject faults deterministically.** Mock
  only remote or third-party boundaries, time, or randomness—never internal
  collaborators you own (test local files and embedded or local databases
  directly per G13)—and ground boundary mocks in recorded responses, contract
  tests, or dependency source/types so they cannot drift from real behavior.
  Inject faults deterministically at the exact check boundary with a stub that
  trips on call K, not contrived extreme inputs or a trivial one-iteration
  stand-in.
- **G19 Real shapes and behavior, not source text.**
  - Exercise the real shapes the contract allows (duplicate and non-contiguous
    ids, ragged lengths).
  - Before refactoring existing code, establish a passing behavior check at the
    outer interface if none exists yet. Test behavior through the public
    interface so tests survive internal refactors; when you merge or deepen
    shallow modules, replace obsolete internal tests with behavior tests at the
    new interface instead of layering both.
  - Check what every test harness fakes: if every suite mocks the same side of
    a boundary—or tests only an extracted helper without proving the real
    caller or wiring invokes it—bugs across that seam stay invisible.
  - Make entry-point scripts thin `main(argv)` wrappers over importable
    functions so behavior can be tested directly; never assert on source
    strings.
  - Keep test-only branches out of production code.
  - Keep tests deterministic (pin seeds and inject clocks per G28);
    parameterize over the axes that actually select each branch; assert the
    invariant rather than incidental shape (dict order, log wording, private
    structure); and name any external artifact a test needs.
- **G20 Tests live in version control and are counted.** Organize by behavior
  or invariant, run them as the gate, and check both the process exit code and
  the collected count (a run can print passing counts and still exit non-zero
  on teardown or unhandled errors). Never hide a flaky test with sleeps,
  retries, or skips. *Why:* a 28k-line suite sat in a gitignored directory
  while a partial subset served as the gate for weeks.

## Readability, integration, and operations

- **G21 Integrate atomically and re-read.** A change is done only after
  re-reading every touched module (or complete owning region in oversized legacy
  files) rather than only diff hunks. Sweep by reading, not token search: a
  stale sentence often contains no searchable token. When review finds N issues,
  define the neighbor search by the principle each one violates rather than its
  syntax: enumerate variants within the touched modules or slice, trace each
  candidate at its call sites with no blanket "this variant is fine" exclusion,
  and repeat until a pass finds nothing new. Record out-of-scope instances
  separately rather than silently widening the change (G3). *Why:* an audit that
  swept by shape and exempted "a single clean optional" located about 455 sites
  and documented 26.
- **G22 Write code for humans to read in one pass.**
  - Lead with canonical names (one name per concept across code, configuration,
    metrics, and documents) and flat, linear control flow: prefer early returns
    over deep nesting, keep each function cohesive at one level of abstraction,
    and keep the happy path readable straight down the left margin without
    either fragmenting flow across tiny single-call helpers or packing parsing,
    business logic, and I/O into one sprawling function. A comment is not a
    repair for indirect code.
  - Dense is not concise: unpack and compute once, drop unused selections or
    computations, avoid arithmetic tricks on booleans in place of explicit
    conditionals (counting boolean masks or predicates with `sum` is fine),
    avoid nested comprehensions doing a loop's job and chained inline
    conditionals, and never game style or size caps with one-call bundles or
    split half-functions.
  - Turn prose contracts like "must hold lock X" or "must run after Y" into
    structure (one call site, a type) or a check.
  - Comments stand alone—state the actual reason or invariant right at the line
    (never pointing only to a doc section, rule number, line number, or session
    that can move or vanish), with no review history, dates, or finding labels.
    A stale comment is a defect.
  - For non-obvious mathematics, connect the governing equation to the code in a
    local comment (symbols, shapes, signs, units, and update direction) so it
    reads without an external link.
  - Text written for people or models (CLI output, status messages, docs,
    prompts) states what happened, where, and what comes next in plain words,
    stays synchronized with the code it describes, and is verified where its
    reader actually sees it. When shipping prompts or skills consumed by AI
    models, treat behavioral edits like code—never ask users for data the
    system already holds, avoid relying on one harness's internal files, and
    prove changed skills in a fresh isolated session using a realistic request
    that does not name the tested feature.
- **G23 Persist results incrementally for long-running jobs.** For batch,
  simulation, or experiment runs, save completed work next to the configuration
  that produced it so an interrupted run keeps its progress.
- **G24 Keep secrets out of repositories and transcripts.** Keep environment
  files outside the repository, never read secret files (such as `.env`) into
  agent context (check variable names only and let the program load them), and
  rotate anything that leaks.
- **G29 Automate non-trivial repetitive work with a small script.** For bulk
  edits, migrations, or repeated checks across many files, do the first unit by
  hand to uncover real edge cases. Then write the smallest deterministic,
  rerunnable script or check to apply or verify the rest—never a framework.
- **G31 Make failures and degradation observable.**
  - Emit structured operational logs or counters (with correlation IDs at
    service or job boundaries, not scattered prints in inner logic) for every
    declared fallback, retry, timeout, truncation, or dropped item, and clear
    stale diagnostic or health status on failure instead of re-publishing the
    last good value.
  - Redact secrets and personal data in operational logs, error messages, and
    traces.
  - For CLIs and pipelines, keep diagnostics on `stderr`, keep machine-readable
    output on `stdout`, and return meaningful non-zero exit codes on failure.
