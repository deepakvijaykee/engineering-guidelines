# General coding pack

Coding craft for any repository that uses `core.md`. Each rule has a stable ID
(cited by `ledger/lessons.md` and the scenario suite) and a one-line reason.
Research code is the default context: no external users, active refinement.

## Before changing code

- **G1 Evidence matches the claim.** A quantity needs a measurement; "all
  callers" or "the only writer" needs an enumeration; library behavior needs a
  read of the installed source; a method claim needs a derivation; a design
  shape needs a precedent in a mature framework. *Why:* a remembered claim about
  a framework's extension contract nearly pinned a project to an end-of-life
  version; only reading the wheel caught it.
- **G2 Make the report concrete, then read.** Restate a vague report as an
  exact input, configuration, step, and observed failure. Read the named code
  plus its callers and callees, and walk one failing path to the exact state
  where it fires before planning. *Why:* plans drafted before exploration act on
  problems that do not exist.
- **G3 Reason wide, edit narrow.** Build the real import and call graph for
  every symbol you touch (including scripts, tests, and dynamic dispatch). Keep
  the edit to the current claim; surface a ripple outside it instead of silently
  widening the change.

## Guards and validation

- **G4 The guard test.** Ask of every check, yours or a reviewer's: (1) can the
  invalid state be made unrepresentable instead? (2) can any real producer emit
  this input? (3) does the check turn a silent failure into a loud one, or just
  restyle an already-loud one? (4) do mature frameworks do this? (5) does it
  delete more than it adds? Then: restructure the state away (best); document
  the contract and write no guard; write no check (producer-impossible); or,
  only for reachable, externally produced, silently-wrong input, check once at
  the boundary and fail loudly. *Why:* guards were the cheapest local move and
  metastasized.
- **G5 Validate once, at entry, including combinations.** Validate
  configuration and inputs at the boundary, including cross-field validity
  regimes, then trust the types downstream. Reject knobs the selected variant
  ignores and settings that silently defeat a mechanism (a frequency of 0, a
  budget that floors to 0). *Why:* nine configurations that silently disabled
  mechanisms shipped, while impossible-input guards piled up inside.
- **G6 Raise, don't assert.** Runtime checks use explicit exceptions, tested
  under `python -O`. *Why:* asserts vanish in optimized runs.
- **G7 Fail loud on dependency failure.** Never substitute a default value for a
  failed external call (a judge outage returning 0 looks like bad rollouts).
  Retries have a bound and a terminal state.

## State, types, and structure

- **G8 Types carry domain meaning.** Use enums and dataclasses for routes,
  phases, and modes, not cooperating booleans, sentinels, or truthiness on
  non-bools. (Frozen dataclasses holding tensors need `eq=False`.) *Why:* one
  audit counted about 455 truthiness sites as "the surface of one disease".
- **G9 Data flows through arguments and returns.** No scratch fields written by
  one method or hook and read by another; a per-step context object with a
  one-step lifetime if needed. Getters never write. *Why:* stash-on-self
  channels desynchronized under prefetch and resume.
- **G10 One composition root.** Build the object graph once, in dependency
  order. Required collaborators are required constructor parameters; no setter
  injection, back-references, or reaching into other objects' private fields.
  *Why:* a post-construction wiring sequence and 50+ cross-object private
  accesses produced 42 "is the trainer present?" checks.
- **G11 Declare once, derive everywhere.** Defaults, allowed knobs per variant,
  and algorithm properties live on the owning config or class; CLIs and docs
  derive from it. One definition per formula, objective, and record type; never
  reuse a field with a new meaning. *Why:* parallel default tables and two
  sources of truth for one property drifted.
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
- **G15 No backward-compatibility shims in research code.** Migrate every call
  site in the same change and regenerate persisted artifacts. Exceptions, cited
  at the site: a named long-running experiment in flight, and third-party version
  differences across machines.
- **G16 Fingerprint content, not pointers.** Identity hashes cover the bytes
  that determine behavior (full resolved config, tokenizer files and template,
  data), never a path or a curated field list.

## Tests

- **G17 Every test names the mutation that fails it.** A test whose failure
  cannot be provoked is decoration; a golden captured after the change proves
  only itself.
- **G18 Inject faults deterministically at the exact line.** Use a stub that
  trips on call K or an override at the check boundary, not extreme
  hyperparameters or a step-one stand-in.
- **G19 Real shapes and behavior, not source text.** Exercise the shapes the
  contract allows (duplicate and non-contiguous ids, ragged lengths). Scripts are
  thin `main(argv)` wrappers over importable functions so their behavior can be
  tested; never assert on source strings. Production code has no branches that
  exist only for tests.
- **G20 Tests live in version control and are counted.** Organize by behavior
  or invariant, run them as the gate, and check the collected count. *Why:* a
  28k-line suite sat in a gitignored directory while a partial subset served as
  the gate for weeks.

## Integration, comments, and records

- **G21 Integrate atomically and re-read.** A change is done when re-read
  present in every file it touches. Sweep by reading, not token search: a stale
  sentence often contains no searchable token. When review finds N issues, look
  for their neighbours of the same shape before declaring done.
- **G22 Comments serve a reader with no context.** State the invariant or cite
  the owning spec; no review history, dates, or finding labels. A stale comment
  is a defect. Turn prose like "must be called on all ranks" or "must run after
  X" into structure (one call site, a type) or a check.
- **G23 Persist results incrementally, next to their configuration.** An
  interrupted run keeps its completed work and the settings that produced it.
- **G24 Keep secrets out of repositories and transcripts.** Environment files
  outside the repo; rotate anything that leaked.
