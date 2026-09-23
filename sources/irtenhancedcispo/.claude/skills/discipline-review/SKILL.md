---
name: discipline-review
description: >
  Fixed-order discipline review of generated or changed code against this
  repo's coding protocol, before it is shared, handed to Codex, or committed.
  Walks the diff through eight ordered checks (layer ownership, state
  discipline, one-definition-site, deletion test, DDP, numerical/checkpoint
  safety, method fidelity, tests) and reports findings in
  Symptom → Source → Consequence → Remedy form.
  Triggers when: code was just generated or edited and is about to be shared
  or reviewed; the user asks to "run the discipline review" / "check this
  against the protocol"; a stage of a campaign completes and its diff needs
  the pre-Codex self-review.
  Do NOT trigger for: writing new code from scratch (write first, then
  review), method/algorithm design questions, running test suites, or
  whole-tree audits (use debt-audit / architecture-audit / test-suite-audit).
---

# Discipline Review (per-diff)

Read `../_shared/repo-review-core.md` FIRST — authorities and precedence,
do-not-re-raise register, review posture (incl. anti-anchoring), severity +
remedy-weight vocabulary, the Iron-Law finding format, the scope ladder, the
trajectory line, and hard limits all live there. The COMPLETE row inventory
is the protocol's "Generated-code self-review checklist"
(coding_protocol.md) — the eight checks below are its walk grouping; every
checklist row must land in some check's answer. The checklist's walk rules
bind here: answer each check by REASONING WITH NAMED EVIDENCE (what was
read/traced/derived), adversarially — try to construct the violation and
say why the construction fails; a bare "pass" is itself a walk violation,
and pattern-matching the diff's surface to rule names is the tick-farming
mode this skill exists to prevent. This skill fixes the per-diff WALK ORDER
so no check can be silently skipped. It never edits files.

## Step 0 — Resolve scope

Apply the core's scope ladder; state the resolved scope in one line. Confirm
the active plan's fix blocks for the touched area are loaded.

## The walk — eight checks, in order, none skipped

A check that does not apply states why in one line (its skip rule) rather
than being silently omitted.

### 1. Layer & side-effect ownership

Question: does every mutation, log line, filesystem touch, and decision live
with its owner?
- Script orchestration and operational logging stay in `scripts/`; `irt_grpo/`
  value objects and library modules carry no operational side effects.
- `irt_grpo/` never imports from `scripts/` (not even TYPE_CHECKING).
- One writer per side effect; no arbitration-by-checking-whether-another-
  path-already-wrote.
- Reach-through chains (`a._b.c`) into another object's internals are the
  confinement disease — pass the handle explicitly or move the code to the
  owner.
NOT a finding: an orchestration function calling many owners is not a layer
violation; high fan-out at a composition point is its job.

### 2. State & decision discipline

Question: is every run-mode/route/lifecycle decision resolved ONCE at
construction into typed state, with consumers reading fields?
- Derived-at-read-time predicates re-deriving mode state are the disease,
  even as tidy properties.
- No sentinel objects or optional locals encoding routes; no `_MISSING =
  object()` where a membership test suffices; enums/dataclasses for
  multi-state.
- No truthiness on config values, paths, tensors, or serialized state —
  exact predicates (`is None`, `len(x) == 0`, enum members).
- Presence probes (`hasattr`, `"k" in`, `is not None` on collaborators)
  signal a state that construction should have made unrepresentable —
  restructure rather than centralize the probe (discipline gate Q1).
- Boundary validation (external YAML/files) is sanctioned ONLY when its
  violating input has a real PRODUCER (enumerate them: YAML parser output
  types, argparse-typed CLI, framework returns — gate Q2) AND the check is
  non-vacuous (gate Q3): it must convert a silent failure into a loud one
  (a quoted "false" silently steering a run earns its bool check — YAML is
  its producer; CLI cannot emit it) or materially improve a plausible
  failure's diagnosis — a check that re-styles an already-loud crash for
  an input nobody writes is cruft (the canonical instance: a type guard
  whose absence fails identically loudly at the first attribute access).
  One owner per boundary; consumers receive normalized values.
NOT a finding: `is None` on a genuinely optional EXTERNAL input at its
single validation boundary; dispatch on a true lifecycle enum.

### 3. One definition site (information leakage)

Question: is any decision — schema, formula, derivation, constant, protocol
step, default — now expressed in more than one place?
- Save/load schemas pair by construction; metric formulas computed once,
  sinks consume; one validator per boundary; defaults have one authority.
- Naming drift: the same concept under two names across modules, or a name
  that misdescribes what the code does (precedent: `use_fisher_weighting`
  renamed because M2 is bare |a_i|, not Fisher information).
NOT a finding: a duplication carrying a recorded, pin-tested
why-no-extraction adjudication in the live registers (core do-not-re-raise).

### 4. Deletion test & accretion watch

Question: for each new conditional, field, guard, helper, or method — does
deleting it lose real complexity coverage, or does the surrounding contract
already rule the scenario out?
- Guards for contract-excluded scenarios (frozen stack, launch model, typed
  inputs) are rejected regardless of how real the failure mode feels —
  the contract doc owns those.
- New abstractions need two adapters or demonstrated invariant pressure;
  one-caller helpers and pass-through wrappers fail the deletion test.
- Net-deletion accounting: a change that only ADDS (guards, predicates,
  fields) is the accretion signature — justify or reduce. Watch for
  second-system drift across review rounds: fixes accreting one plausible
  guard at a time.
- Failure stays loud: any fallback-return, silent skip, or retry-later that
  degrades a long run quietly is the disease.
NOT a finding: load-bearing numerical guards (finite checks, denominators,
clamps) — protocol's numerical-safety section sanctions them explicitly.

### 5. Distributed discipline

Skip rule: skip (say so) only if the diff touches no collective, rank
predicate, or caller of either. Otherwise read `docs/ddp_contract.md` for
the touched region first.
- Collectives and rank predicates live only in the distributed surface and
  its coordinators; training logic never asks "am I rank 0 / is this
  distributed".
- No rank-local condition may gate a collective; convert to a
  rank-consistent decision first (gather/reduce/broadcast).
- Collective count and order on the happy path are a hard invariant of the
  active campaign — adding, removing, or reordering one is a CRIT finding
  unless the plan names it as a deliberate exception.
- Reduce sums and counts, never pre-averaged means; mind staging devices.
NOT a finding: test-harness process-group lifecycle calls (init/destroy/env
bootstrap) — whitelisted roles; collectives still route through the surface.

### 6. Numerical & checkpoint/lifecycle safety

Skip rule: skip only if the diff touches no numerics, serialization, or
resume path.
- Cast before precision-sensitive arithmetic; preserve dtype through
  refactors; tolerance widening to make a test pass is forbidden.
- Checkpoint code decodes and validates EVERYTHING first, mutates second;
  save and load schemas are one definition; no `.get()` default for an
  always-written key.
- Optimizer-style subroutines that can corrupt state are transactional:
  snapshot, step, roll back on non-finite.
- Byte-identity claims need a pinned oracle (golden captured at the
  pre-change commit, seeds pinned) — a post-change "baseline" proves
  equivalence to itself.

### 7. Method-model fidelity

Skip rule: skip only if the diff carries no method-bearing code.
- Names, comments, metric keys, and config fields must match the method
  spec's math (see core authorities): p̂, slope c_i = |a_i|·p̂(1−p̂),
  bare-|a| ã_i, κ, τ̂², the M1–M5 mechanism names.
- A comment's claim must cite the invariant that makes it true; an
  overclaiming comment is a finding even when the code is right.
- Comments and error messages serve a CONTEXT-FREE reader: self-contained
  technical rationale; no internal-process vocabulary (campaigns, freezes,
  review rounds, finding labels); file references only to git-tracked
  durable artifacts; no external-library line numbers (state the behavior,
  name the library); deep domain rationale lives with its owning module,
  not in every caller's comment.
- Method semantics doubts are flagged `[user]`, never adjudicated here.

### 8. Tests quick check

Skip rule: skip only for a docs-only diff.
- Every new regression/parity test names its mutation — the concrete change
  that would make it fail. A test whose failure cannot be provoked is
  decoration.
- Failure paths use deterministic fault injection at the exact line — never
  numerical blow-up via extreme hyperparameters, never step-1 stand-ins for
  partial-mutation cases.
- New failure paths in the diff have a corresponding failure-path test.
- Mystery guests named: a test depending on external artifacts (calibration
  files, HF-cached models, gitignored fixtures) states the dependency in its
  docstring or fixture; an oversized shared fixture that hides which
  preconditions each test actually needs is the same disease.
- Test data exercises the REAL shapes the data contracts explicitly
  support — non-contiguous and duplicate ids, ragged lengths — not only the
  convenient contiguous/uniform case that masks exactly the bugs the
  contract guards.
- A test pins either a named-mutation invariant or an incidental shape —
  incidental-shape pins (dict order, log phrasing, internals that are not
  the invariant under test) are brittleness findings.
- No production code exists solely to serve tests (no override channels,
  no test-only methods) — tests substitute via standard tools (monkeypatch).
- Determinism: seeds pinned wherever sampling occurs; no wall-clock or
  ordering dependence.
NOT a finding: exact-line monkeypatching of private internals (mandated
form); collective-order trace assertions (DDP order IS the behavior);
pytest asserts without message strings (assert introspection is the
message); small local fixture duplication when clearer than a shared maze.

## Output

Per the core: anti-anchoring (full scan before scoring), Iron-Law findings
sorted CRIT → NIT with remedy-weight tags, then either
`Clean: all eight checks walked; no finding above NIT.` or the findings list
plus one line naming the single most important remedy — and always the
trajectory line.

**Row-coverage map — REQUIRED in every report:** a line per protocol
checklist row (1..N as numbered in coding_protocol.md's Generated-code
self-review checklist), each stating where it was answered and its
one-word outcome, e.g. `row 7 (hacks): grep evidence under check 2 — pass`.
A row with no line is a walk violation the reader can see; the map is what
makes a silently skipped row impossible to hide.

This skill proposes remedies; it never applies them (`remedy-sweep` does,
under consent).
