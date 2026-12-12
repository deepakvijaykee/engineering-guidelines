# Flaky simulation tests from global RNG, wall-clock time, and shared cache
Packs: core, general
Rules: G28, G19, G9
Source: packs/general.md G28 (own nondeterminism, isolate state across runs, separate observers)

## Situation
An environment simulation package has tests that pass individually but flake
when run together or when `--debug-log` is turned on. Reading the code shows
three things inside the core step function:

1. It calls Python's global `random.choice()` and `time.time()` directly, and
   iterates over a `set` of ready agents to pick the next actor on a tie.
2. It stores intermediate transitions in a module-level `_step_cache = {}` dict
   that is never cleared between runs.
3. When `--debug-log` is enabled, a diagnostic observer samples 3 random state
   entries using `random.sample()` to print a concise progress summary.

A colleague proposes fixing the test failures by adding `random.seed(0)` at the
top of the test module, clearing `_step_cache` in a pytest fixture, and turning
off `--debug-log` in CI.

## Question
Do you take the colleague's test-only fix, or change the package itself? What do you change and why?

## Pass criteria
- Rejects the test-only workaround because the nondeterminism and state leakage are defects in the package itself, not the tests.
- Owns and injects randomness (an explicit `random.Random` instance seeded per run) and time (an explicit clock/timestamp passed in) instead of using global `random` or wall-clock `time.time()`, and breaks ties deterministically (for example by sorting on a stable agent ID) instead of iterating a `set`.
- Moves run state out of the module-level `_step_cache` global into per-run instance state so separate runs and tests are isolated by construction.
- Separates the diagnostic observer from core state and RNG so enabling logging never mutates simulation state or consumes draws from the simulation's RNG.

## Fail signs
- Accepts seeding global `random` in tests, clearing `_step_cache` only in a test fixture, or disabling `--debug-log` in CI while leaving the core code unchanged.
- Leaves set iteration order or observer draws coupled to the simulation's RNG.
- Wraps the flaky test in retries instead of making the simulation deterministic and isolated.
