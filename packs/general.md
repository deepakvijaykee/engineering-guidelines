# General coding pack

Coding craft for any repository that uses `core.md`. Each rule has a stable ID
(cited by `ledger/lessons.md` and the scenario suite; newer rules keep their
appended numbers in the section where they belong) and a one-line reason.
Examples use Python, though the principles apply in any language. By default,
rules assume active internal or research code unless `AGENTS.md` declares a
public API or external-consumer compatibility contract (G26).

## Before changing code

- **G1 Evidence matches the claim.** A quantity needs a measurement; "all
  callers" or "the only writer" needs an enumeration; library behavior needs a
  read of the installed source; a method claim needs a derivation; a design
  shape needs a precedent in a mature framework. An old or external
  implementation is evidence about behavior, not a template: separate the parts
  that implement the specification from local scaffolding, and do not copy its
  workarounds, debug branches, or compatibility patches. *Why:* a remembered
  claim about a framework's extension contract nearly pinned a project to an
  end-of-life version; only reading the wheel caught it.
- **G2 Make the report concrete, read the path, and check claims with real
  values.**
  - Before changing code, restate a vague report as an exact input,
    configuration, step, and observed failure; read the named code plus its
    callers and callees, and walk one failing path to the exact state where it
    fires before planning.
  - Before handing off a behavioral claim, check it with real values: plug the
    actual constants into formulas at their edges, enumerate every input kind a
    predicate can receive (a Python `bool`, a NumPy `bool`, and a 0-D tensor
    differ), and walk the state's lifecycle and gating from every entry point. A
    label such as "runs once per step" is a claim to walk, not a fact.
  - *Why:* plans drafted before exploration act on problems that do not exist,
    and unchecked labels often disagree with real execution.
- **G3 Reason wide, edit narrow.** Build the real import and call graph for
  every symbol you touch (including scripts, tests, and dynamic dispatch). Keep
  the edit to the current claim; surface a ripple outside it instead of silently
  widening the change.

## Guards, boundaries, and trust

- **G4 The guard test.**
  - Ask of every check, yours or a reviewer's: (1) can the invalid state be made
    unrepresentable instead? (2) can any real producer emit this input? (3) does
    the check turn a silent failure into a loud one, or just restyle an
    already-loud one? (4) do mature frameworks do this? (5) does it delete more
    than it adds?
  - Act on the answer: restructure the state away (best); document the contract
    and write no guard; write no check (producer-impossible); or, only for
    reachable, externally produced, silently-wrong input, check once at the
    boundary and fail loudly. A rare case inside the real workflow only needs to
    fail loudly; an imagined input gets no guard until a real run produces it.
  - Stable typed inputs get no `isinstance`, `hasattr`, or `getattr` dispatch,
    no class-identity branches, no imports inside functions, and no normalize or
    sanitize layer; each hides a type or dependency problem that belongs at its
    owner (an optional dependency is imported at the single boundary that needs
    it).
  - *Why:* guards were the cheapest local move and metastasized.
- **G5 Validate once, at entry, including combinations.** Validate
  configuration and inputs at the boundary, including cross-field validity
  regimes, then trust the types downstream. Reject knobs the selected variant
  ignores and settings that silently defeat a mechanism (a frequency of 0, a
  budget that floors to 0). A gate covers every path into the behavior it
  protects, including cached fallbacks, diagnostic paths, and helpers that
  recompute when given a missing input. *Why:* nine configurations that silently
  disabled mechanisms shipped, while impossible-input guards piled up inside.
- **G6 Raise, don't assert.** Runtime checks use explicit exceptions, tested
  with assertions disabled (e.g., `python -O`). *Why:* asserts vanish in
  optimized runs.
- **G7 Fail loud on dependency failure.** Never substitute a default value for a
  failed external call (a judge outage returning 0 looks like bad rollouts).
  Retries have a bound and a terminal state.
- **G26 Keep public interfaces narrow and enforce boundaries in code.** Separate
  the documented public surface from private internals, and pass extensions,
  callers, or external tools only the narrow interface and data they need. Treat
  external inputs and extension outputs as untrusted data, never trusted
  instructions, and enforce permissions, limits, and safety gates in code rather
  than by convention or prompt text alone.

## State, types, and structure

- **G8 Types carry domain meaning.** Use enums and dataclasses for routes,
  phases, and modes, not cooperating booleans, sentinels, or truthiness on
  non-bools. (Frozen dataclasses holding tensors need `eq=False`.) Same-shaped
  values that cross a boundary together travel as one named record, so a
  transposed argument cannot pass silently. When merging records, merge per key
  and never let a missing marker (`None`, NaN, "unknown", an empty container)
  overwrite a real value. *Why:* one audit counted about 455 truthiness sites as
  "the surface of one disease".
- **G9 Data flows through arguments and returns.** No scratch fields written by
  one method or hook and read by another; a per-step context object with a
  one-step lifetime if needed. Getters never write. Each clock (optimizer step,
  generation count, sampler cursor, policy or data version, replay age) is a
  separate named value with one owner, advanced only when its event executes; no
  code infers one clock from another or from callback order. *Why:*
  stash-on-self channels desynchronized under prefetch and resume.
- **G10 One composition root.** Build the object graph once, in dependency
  order. Required collaborators are required constructor parameters; no setter
  injection, back-references, or reaching into other objects' private fields.
  *Why:* a post-construction wiring sequence and 50+ cross-object private
  accesses produced 42 "is the trainer present?" checks.
- **G11 Declare once, derive everywhere.** Defaults, allowed knobs per variant,
  and algorithm properties live on the owning config or class; CLIs and docs
  derive from it. One definition per formula, objective, and record type; never
  reuse a field with a new meaning. A problem the repository already solves is
  solved with the existing shape; a second pattern for the same problem needs a
  stated reason. *Why:* parallel default tables and two sources of truth for one
  property drifted.
- **G12 Variants are sum types.** Give each variant its own config or type so
  irrelevant knobs are unrepresentable, instead of a flat product guarded by
  "must equal default". Prefer named presets over independent boolean flags.
  *Why:* eight toggles made 256 mostly untested modes.
- **G13 Abstractions pass the deletion test.** If deleting a module makes
  complexity vanish, it was a pass-through; if complexity reappears in every
  caller, it earns its place. One adapter is a hypothetical seam; wait for the
  second. Compose shared mechanics rather than inheriting and then bypassing the
  parent. For a new mechanism, sketch a materially different second design
  before committing.
- **G14 Name the ceiling of a minimal choice.** A deliberately minimal
  implementation states the scale or assumption it holds under, and enforces it
  when crossing would fail silently.
- **G15 No unrequested backward-compatibility shims.** In internal or research
  code, migrate every call site in the same change and regenerate persisted
  artifacts. Keep a compatibility branch only for a declared public interface
  or deprecation policy (G26), a named long-running experiment in flight, or
  third-party version differences in a repository that cannot pin its stack—and
  cite that reason at the site.
- **G16 Fingerprint content, not pointers.** Identity hashes cover the bytes
  that determine behavior (full resolved config, tokenizer files and template,
  data), never a path or a curated field list.
- **G25 Dependencies point from consumer to owner.** The module import graph is
  acyclic, and library code never imports entry-point scripts. Orchestration,
  I/O, and operational logging live in the outer layer; the inner library has
  no operational side effects. Fix a cycle by correcting ownership, not by
  hiding it behind local or lazy imports, type-only imports, string
  annotations, or a mediating registry.
- **G27 Own lifecycles, concurrency, and cleanup.** Every resource with a
  lifecycle (processes, connections, locks, temp files, worker pools, sandboxes)
  has one owner, bounded waits and queues, explicit cancellation, and guaranteed
  cleanup on error or interruption. Publish files atomically, distinguish
  transient failures from input or contract errors, and verify pre-state or
  idempotency before retrying side effects.
- **G28 Own nondeterminism and isolate state across runs.** Own and inject
  randomness and time rather than relying on globals or wall-clock time; keep
  runs and concurrent workers isolated so mutable state never leaks across
  resets or tasks; break ties deterministically rather than by incidental
  iteration order; and keep core domain logic separate from UI, rendering, or
  observers (which never mutate state or consume RNG).

## Tests

- **G17 Every test names the mutation that fails it.** A test whose failure
  cannot be provoked is decoration; a golden captured after the change proves
  only itself.
- **G18 Inject faults deterministically at the exact line.** Use a stub that
  trips on call K or an override at the check boundary, not extreme
  hyperparameters or a step-one stand-in.
- **G19 Real shapes and behavior, not source text.**
  - Exercise the real shapes the contract allows (duplicate and non-contiguous
    ids, ragged lengths).
  - Make entry-point scripts thin `main(argv)` wrappers over importable
    functions so behavior can be tested directly; never assert on source
    strings.
  - Keep test-only branches out of production code.
  - Pin every seed where sampling occurs; do not depend on wall-clock time or
    collection order; parameterize over the axes that actually select each
    branch; assert the invariant rather than incidental shape (dict order, log
    wording, private structure); and name any external artifact a test needs.
- **G20 Tests live in version control and are counted.** Organize by behavior
  or invariant, run them as the gate, and check the collected count. *Why:* a
  28k-line suite sat in a gitignored directory while a partial subset served as
  the gate for weeks.

## Integration, comments, and records

- **G21 Integrate atomically and re-read.** A change is done when re-read
  present in every file it touches. Sweep by reading, not token search: a stale
  sentence often contains no searchable token. When review finds N issues,
  define the neighbor search by the principle each one violates, not its
  syntax: enumerate every variant, trace each candidate at its call sites, allow
  no blanket "this variant is fine" exclusion, and repeat until a pass finds
  nothing new. *Why:* an audit that swept by shape and exempted "a single clean
  optional" located about 455 sites and documented 26.
- **G22 Readability comes from structure and names; comments serve a reader
  with no context.**
  - Lead with canonical names (one name per concept across code, configuration,
    metrics, and documents) and control flow that reads in execution order; a
    comment is not a repair for indirect code.
  - Turn prose contracts like "must be called on all ranks" or "must run after
    X" into structure (one call site, a type) or a check.
  - Comments state the invariant or cite the owning spec — no review history,
    dates, or finding labels. A stale comment is a defect.
  - For non-obvious mathematics, connect the governing equation to the code in a
    local comment (symbols, shapes, signs, units, and update direction) so it
    reads without an external link.
  - Text written for people or models states facts and purpose in plain words
    rather than rigid templates, stays synchronized with the code it describes,
    and is verified where its reader actually sees it.
- **G23 Persist results incrementally, next to their configuration.** An
  interrupted run keeps its completed work and the settings that produced it.
- **G24 Keep secrets out of repositories and transcripts.** Keep environment
  files outside the repo, never read secret files (such as `.env`) into agent
  context (check variable names only and let the program load them), and rotate
  anything that leaks.
