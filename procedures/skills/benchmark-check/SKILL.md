---
name: benchmark-check
description: Vet a performance measurement (limiter, tuning, arithmetic limits, errors, repeatability, end-to-end relevance, and proof the work ran) before reporting or acting on a speedup or regression. Use whenever running a benchmark, claiming a performance change, or comparing implementations.
---

# Benchmark Check

Inspired by ideas in `cursor/plugins` (MIT).

Vet every performance number with evidence from runs rather than guesses from source code—whether a before/after PR timing, a regression claim, or a choice between implementations.

For a quick user-requested ballpark, one run is enough: still verify checks 4 (errors) and 7 (work actually ran), and state explicitly that it is a single run. Choosing between libraries, designs, or optimizations is never a ballpark.

## Before running

- Write down the exact claim you intend to ship (metric, statistic, workload, environment), the decision it changes, and the noise floor you need to beat.
- Read the benchmark script end to end: note what sits inside the timer, what it counts, and what it ignores.
- Check host load (`uptime`) and core count (`nproc` on Linux, `sysctl -n hw.ncpu` on macOS). If background load cannot be stopped, interleave runs so both sides share the noise and state that in the report.

## Seven vetting checks

1. **Why not double? (Name the limiter.)** Profile in a separate unmeasured run—profilers skew timings—checking CPU, memory bandwidth, locks, I/O wait, syscalls, and the load generator itself, then map the hot spot to source. If a change did not move the number, find the limiter before calling the change useless.
2. **Was every side tuned fairly?** Run each side like production: release builds, production flags, batching, connection pools, realistic cache warmth, and identical versions and data. If one side runs on slow defaults (debug build, per-row commits, missing index), tune it before picking a winner.
3. **Did it break physical or arithmetic limits?** Check throughput against disk/network/memory bandwidth, ops/sec against core count, and speedup against Amdahl's law (removing a 10% stage yields at most ~11% total speedup). Numbers past limits mean you measured a cache, a no-op, or a bug.
4. **Did it error?** Count non-success responses, exceptions, and retries, and check that outputs are valid—not merely present. Fast rejections and slow retries both distort numbers.
5. **Does it reproduce?** Run alternating trials per side (`A, B, A, B, ...`) so warmup, lazy initialization, caches, and drift favor neither—at least 5 per side for fast benchmarks, fewer only when each run is genuinely expensive (state the run count). Report median and spread (range or interquartile range); if spread is tight and the gap falls within it, report **no measurable difference**; if noise is too wide (or runs too few) to resolve the target claim, report **inconclusive**.
6. **Does it matter end to end?** Pair any microbenchmark with the real end-to-end path under realistic data sizes and concurrency, and state the micro component's share of total latency or cost.
7. **Did the work actually happen?** Confirm the timed region really ran the work: requests reached the server, bytes flushed, lazy generators or futures completed, asynchronous GPU or accelerator kernels synchronized before stopping the timer, and the compiler or runtime did not discard unused results.

## Cheapest-first levers

Once the limiter is known, try fixes in order from cheapest to costliest: skip unused work → avoid repeating it → do less → defer it → run asynchronously → run concurrently → optimize the remaining hot path.

## Report

- Lead with the verdict: **faster**, **slower**, **no measurable difference**, or **inconclusive**.
- State the number with unit, run count, spread, and the named limiter (for example, `p50 41 ms -> 33 ms, median of 7 alternating runs, range 32–35 ms, limited by single-core JSON parsing`).
- Call the verdict **inconclusive** and name the gap whenever one side was left untuned, checks 4 or 7 were skipped, noise is too wide or runs too few to resolve the target claim, or you claim an optimization or diagnose a no-op without naming the limiter.
