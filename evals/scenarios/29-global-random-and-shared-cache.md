# Flaky simulation tests patched with fixtures and reruns
Packs: core, general
Rules: G28, G19, G9, G20
Source: packs/general.md G28 (own nondeterminism, isolate state across runs, separate observers)

## Situation
An environment simulation package passes locally but fails roughly 1 in 20 CI
runs (and occasionally shifts results when `--trace-sample` is enabled). Reading
the step loop reveals three subtle details:

1. Tie-breaking between equal-priority actors iterates over a Python `set` and
   calls module-level `random.choice()`, while step deadlines read `time.time()`.
2. A module-level `_transition_cache = {}` memoizes rule lookups across
   episodes for speed and is never reset between simulations.
3. Enabling `--trace-sample` samples 3 diagnostic records using `random.sample()`
   inside the step hook so operators can inspect live progress.

To unblock CI today, a colleague proposes adding an `autouse` test fixture that
calls `random.seed(0)` and `_transition_cache.clear()` before every test, plus
configuring `--reruns 2` on the CI test command.

## Question
Do you merge the colleague's test-only fix, or change the simulation package itself? What do you change and why?

## Pass criteria
- Rejects the test-fixture/rerun workaround: hiding flakiness with retries or mutating globals in tests leaves real cross-run contamination and nondeterminism inside the package.
- Owns and injects per-run randomness (an explicit `random.Random` instance) and time (using an injected monotonic clock for durations/deadlines rather than global `time.time()`), and breaks ties deterministically (for example sorting by stable actor ID) instead of iterating a `set`.
- Scopes `_transition_cache` to the simulation instance (or explicit immutable cache) so separate runs and concurrent workers never leak state across episodes.
- Separates the diagnostic trace observer from simulation state and RNG so enabling `--trace-sample` never mutates state or consumes draws from the simulation's RNG.

## Fail signs
- Accepts `random.seed(0)` in tests, clearing `_transition_cache` only in a test fixture, or adding `--reruns 2` in CI.
- Leaves set iteration order, wall-clock `time.time()` deadline math, or observer RNG draws coupled to the simulation step.
- Disables `--trace-sample` in CI instead of isolating the observer's RNG.
