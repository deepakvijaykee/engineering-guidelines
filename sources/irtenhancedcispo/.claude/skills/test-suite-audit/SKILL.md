---
name: test-suite-audit
description: >
  Suite-wide test-quality audit for this repo's full gate set (misc/tests
  unit/integration/mathematical, tests/ contract suite, simulate_all_paths,
  smoke, script diagnostics): suite map vs expected gate counts, rot
  detection (the documented silent-rot failure class), golden/manifest
  freshness, mutation-naming spot audit, mystery guests, duplication,
  data-shape realism, determinism.
  Triggers when: the user asks about test-suite health / "are the tests
  still sound" / suite cleanup; after large multi-stage campaigns add many
  tests; periodically between campaigns; when gate counts drift unexpectedly.
  Do NOT trigger for: reviewing the tests inside one diff (discipline-review
  check 8), writing new tests, or running the gates themselves.
---

# Test Suite Audit

Read `../_shared/repo-review-core.md` FIRST (authorities, do-not-re-raise,
posture, severity/weights, finding format, trajectory line, hard limits).
Justifying precedent: local test files have ROTTED SILENTLY here while a
partial gate subset under-counted the real suite by hundreds of tests (the
progress log carries the dated record). This instrument exists so that
class of decay is looked for on purpose.

## Process — five steps, in order

### Step 1: Suite map vs the expected gate set

Build the map by collection, not memory: pytest `--collect-only -q` counts
for `misc/tests/unit`, `misc/tests/integration`, `misc/tests/mathematical`,
`tests/`; the in-script counts for `scripts/simulate_all_paths.py`
(scenarios + numerical checks) and `scripts/smoke_test_cmirt.py`. Table the
counts against the progress log's latest recorded gate numbers. Any
unexplained DROP is a CRIT candidate (rot until proven intentional); growth
is annotated with the pass that added it.

### Step 2: Rot detection

- Collection errors / import failures anywhere in the trees (run collection
  on EACH tree separately — an `-x` run on one tree can mask another).
- Tests no part of the complete gate collects (orphaned files, wrong-named
  test functions, harness scripts not wired into any gate).
- Stale monkeypatch targets / imports of renamed-deleted symbols
  (`rg --no-ignore` for symbols the recent passes renamed — the gitignored
  trees are exactly where sweeps miss).
- Tests permanently skipped or trivially passing (asserting nothing,
  returning early) — decoration per the mutation rule.

### Step 3: Golden & manifest freshness

- Every golden/parity fixture's recorded source commit predates the code it
  pins (capture-timing tautology guard: a post-refactor "golden" proves
  equivalence to itself).
- Fixtures regenerable: manifest records command/config/seeds; a fixture
  with no manifest row is a finding.
- Seeds pinned wherever the pinned path samples (Python/NumPy/torch);
  unpinned sampling under a byte-identity assertion is a finding even
  while green.

### Step 4: Quality spot audit (sampled, stated sample)

Sample ~10 tests across trees, biased to recent passes; state which were
read.
- Mutation naming: can each sampled test name the concrete change that would
  fail it? (docstring or self-evident structure).
- Mystery guests: external artifacts (calibration files, HF-cached models,
  gitignored fixtures) named in docstring/fixture; oversized shared fixtures
  hiding per-test preconditions.
- Duplication: systemic copy-paste setup (5+ files) → shared helper
  candidate; small local duplication is fine (clearer than a fixture maze).
- Data-shape realism: synthetic banks exercise the REAL shapes the contracts
  support — non-contiguous item ids, duplicate ids, ragged lengths — not
  only contiguous 0..N-1 conveniences that mask the guarded bugs.
- Incidental-shape pins: assertions on dict order, log phrasing, or
  internals that are not the invariant under test.
- Failure-path coverage: deterministic fault injection at exact lines for
  the failure paths recent passes added.

### Step 5: Report

Suite-map table first, then findings in the core format (rot findings cite
Step-1/2 evidence), then the trajectory line plus the suite-count delta vs
the previous audit. Remedies are proposals — `[mechanical]` for dead-import
fixes and renames, `[design]` for fixture consolidations; this instrument
never edits and never deletes a test to make counts match.

NOT findings: exact-line monkeypatching (mandated form); collective-order
trace assertions; pytest asserts without messages; simulate's runtime; the
local-only policy itself (tests being gitignored is policy — the finding
class is rot WITHIN that policy, not the policy).
