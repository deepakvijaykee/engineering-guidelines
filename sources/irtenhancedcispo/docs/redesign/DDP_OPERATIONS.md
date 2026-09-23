# DDP operations — the long-run reliability runbook

Companion to `DESIGN.md`. **This document carries no contract.** The distributed
contract lives in DESIGN §14 (sole collective surface, dense integer-stat
reduce, identical per-rank fits, no fitted-parameter broadcast), the §6 update
protocol, the §8 deterministic-fit contract, and `distributed.py`'s surface —
one definition site each; nothing here restates them. What lives here is the
operational knowledge for launching and debugging multi-day DDP runs: how the
design's determinism guarantees become recovery tools, and what each failure
shape means at 2 a.m. It generalises the operational lessons of the
predecessor repo's DDP contract; that document's runtime-coordinator timeline
and INV-1..9 governed the old broadcast-based implementation and do not apply
to this no-broadcast design.

## Determinism is the recovery oracle, not just correctness

The design buys three determinism properties (integer sufficient-stat reduces —
bit-exact and order-independent; CPU-fp64 fixed-iteration single-thread fits —
bit-identical across homogeneous ranks, DESIGN §8; seed-synced curriculum draws
and bit-identical resume on the transformers generation path, DESIGN §10/§16).
Operationally these mean a training segment can be **replayed byte-for-byte
from the last complete checkpoint pair** — which turns "unexplained anomaly"
from a dead end into a binary diagnostic (see the SDC playbook below). Protect
them: they are load-bearing for operations, not polish.

## Failure phenomenology — what each shape means

- **Symmetric all-rank raise** = a caught failure. `cooperative_raise_on_error`
  and the cross-rank hash abort every rank together with the reason; read the
  named op/quantity and rank.
- **Asymmetric hang** = a protocol violation. A lockstep breach does not fail
  as a wrong number: a rank-divergent decision (gate, cadence, count) leaves
  ranks entering different collectives, and the *next* collective deadlocks —
  a full step after the cause. Triage the diverging **decision**, not the
  hanging collective. The design's tripwire for the silent variant is
  `cross_rank_identical` on the fitted set at every refit: if fit determinism
  breaks (multi-thread BLAS, heterogeneous hardware), ranks diverge with no
  crash and each contributes a different gradient to the DDP average — the
  hash converts that into an immediate all-rank abort (DESIGN §8/§14).
- **NCCL timeout** names the op and rank. Check the *victim* rank's log tail
  for the true fault (OOM, a raise) that stopped it entering the collective
  before blaming the timeout itself; the run fails fast and the launcher
  restarts from the last atomic checkpoint pair (DESIGN §14).
- **Communicator abort** = a peer died. Find the first-failing rank; its log
  has the cause.
- Triage envs: `NCCL_DEBUG=INFO`; `TORCH_NCCL_BLOCKING_WAIT=1` (debug only —
  it serializes); `TORCH_DISTRIBUTED_DEBUG=DETAIL` when a payload shape/order
  mismatch is suspected (the D2 identical-shapes rule makes one a bug, not a
  tolerance).

## Silent data corruption (SDC) playbook

Long runs on real fleets hit hardware bit-flips that bypass detection (SDC
literature: arXiv:2604.00726, arXiv:2502.12340 — Meta reported 6 SDC
interruptions in a 54-day run; Google, biweekly incidents during Gemini
training). The byte-determinism above is the diagnostic:

1. On an unexplained loss spike, NaN, or divergence, first **replay the
   segment** from the last complete pair on the **transformers generation
   path** (the bit-identical-resume gate's path — the vLLM path guarantees a
   boundary-clean resume, not completion-level bitwise identity, DESIGN §16,
   so the byte-replay oracle runs on the transformers path).
2. **Identical replay** ⇒ the anomaly is code or data — debug deterministically.
3. **Diverging replay** ⇒ SDC — re-run the segment; if it recurs on the same
   node, cordon the node.

The nonfinite-fatal guards (DESIGN §15/§24) are the in-run tripwires;
checkpoint cadence is the recovery granularity.

## Data-order determinism is a named invariant

The curriculum sampler's draws come from a seeded generator producing the same
global sequence on every rank, sharded downstream by Accelerate, with
`dataloader_num_workers == 0` under curriculum (DESIGN §10). Any sampler change
must preserve rank-identical draw streams and resume-stable ordering — silent
data-order divergence corrupts convergence and GRPO's group baselines without
crashing, which is why the q hash and the bit-identical-resume gate exist.
Held-out exclusion is a static mask inside `build_q`'s distributions; it must
stay rank-identical and must never add or gate a collective.

## Launcher and environment

`torchrun` exports `WORLD_SIZE`/`RANK` before Python starts (plain `python`
for single-process entry points); the runtime predicate resolves from the live
process group (`distributed.is_distributed`). Production is NCCL with one GPU
per rank; gloo serves the multi-rank-on-one-GPU test gates (TEST_PLAN Gates
2/8). A world-size change is never an in-place resume: run the offline
`rebalance`, then resume at the new world size (DESIGN §16).
