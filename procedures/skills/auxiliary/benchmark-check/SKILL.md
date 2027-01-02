---
name: benchmark-check
description: "Vet a performance measurement (bottleneck, fair tuning, physical limits, errors, repeatability, end-to-end impact, and proof the work ran) before reporting or acting on a speedup or slowdown."
---

# Benchmark Check

Verify every performance claim with real runs instead of guesses from reading code—whether a PR speedup, a slowdown report, or comparing implementations.

For a quick ballpark number, one run is fine: still verify checks 4 (errors) and 7 (work actually ran), and state clearly that it was a single run. Choosing between libraries, designs, or optimizations is never a ballpark.

## Before running

- Write down the exact claim (metric, workload, environment), the decision it changes, and the noise level you must beat.
- Read the benchmark script end to end: note what sits inside the timer, what it counts, and what it skips.
- Check host load (`uptime`) and CPU cores (`nproc` on Linux, `sysctl -n hw.ncpu` on macOS). If background load cannot be stopped, alternate runs so both sides share the noise and say so in the report.

## Seven checks

1. **Find the bottleneck.** Profile in a separate unmeasured run (profilers skew timing)—checking CPU, memory bandwidth, locks, I/O wait, syscalls, and the load generator itself—and map the hot spot to source. If a change did not move the number, find the bottleneck before calling the change useless.
2. **Tune both sides fairly.** Run each side like production: release builds, production flags, batching, connection pools, realistic caches, and matching versions and data. Never compare a tuned build against slow debug defaults.
3. **Check physical and math limits.** Compare throughput against disk, network, or memory bandwidth, ops/sec against core count, and speedup against Amdahl's law (cutting a 10% stage gives at most ~11% total speedup). Numbers past physical limits mean you measured a cache, a no-op, or a bug.
4. **Count errors and check outputs.** Count failed requests, exceptions, and retries, and verify outputs are right—not just non-empty. Fast errors and slow retries both distort timings.
5. **Check repeatability.** Alternate runs (`A, B, A, B, ...`) so warmup, caches, and drift favor neither side—at least 5 per side for fast benchmarks, fewer only when runs are genuinely expensive (state the count). Report median and spread (range or IQR), plus tail latency (such as p99) for latency-sensitive paths. If the difference sits inside tight noise, report **no measurable difference**; if noise is too wide or runs too few, report **inconclusive**.
6. **Check end-to-end impact.** Pair any microbenchmark with the real end-to-end path under realistic and worst-case inputs and concurrency, and state the micro piece's share of total cost.
7. **Prove the work actually ran.** Confirm requests hit the server, bytes flushed, lazy iterators or futures finished, GPU or async kernels synchronized before stopping the timer, and the compiler did not drop unused results.

## Cheapest speedups first

Once you know the bottleneck, try fixes in order from cheapest to costliest: skip unused work → avoid repeating it → do less → defer it → run asynchronously → run concurrently → optimize the remaining hot loop.

## Report

- Lead with the verdict: **faster**, **slower**, **no measurable difference**, or **inconclusive**.
- Give the number with units, run count, spread, and bottleneck (for example: `p50 41 ms -> 33 ms, median of 7 alternating runs, range 32–35 ms, limited by single-core JSON parsing`).
- Mark the verdict **inconclusive** (and name what is missing) whenever one side was untuned, checks 4 or 7 were skipped, spread/run count cannot resolve the claim, or you claim a speedup or diagnose a no-op without identifying the bottleneck.

*(Inspired by ideas in `cursor/plugins`, MIT.)*
