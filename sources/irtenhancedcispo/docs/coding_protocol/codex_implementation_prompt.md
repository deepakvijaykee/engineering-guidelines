# Codex implementation prompt — durable skeleton

Reusable prompt for handing a *focused, already-designed* change to Codex in
**execute / workspace-write** mode. Codex is the implementer; **I am the
verifier of record** and re-run every gate myself afterward
([[feedback_delegating_to_codex]]).

**This is the EXECUTE-mode companion to `codex1_neutral_prompt.md`** (the
design-consult prompt). Use it only **after** the stage's design is settled by a
Codex #1 design consult — never to design and implement in one shot.

## How to use (for me, not Codex)

1. Fill every `⟨FILL-IN⟩` block below from the stage's **Codex #1-validated
   design** — exact signatures, fields, what moves, what is deleted, and the
   complete consumer list. Leave nothing as "…": the protocol's no-placeholder
   rule applies to the prompt too.
   - **Before sending, walk the FILLED prompt against protocol §8 + §9 + the
     anti-patterns** and confirm each step is present — the recurring failure is
     building the prompt from a *subset* of the protocol (gate-failure root-cause
     classification, complete-tree gates, design-hole freedom, impact claim,
     numerical/DDP discipline, the wide-read/narrow-edit scope split have each
     been dropped at least once). The template
     encodes them; verify a fill didn't silently drop one. Treat the prompt as an
     artifact that needs its own completeness walk, exactly like code.
2. Send everything under `=== PROMPT ===` to Codex via the invocation at the
   bottom (workspace-write).
3. **Monitor continuously** (poll ~4–5 min) and apply the let-run / intervene /
   steer decision — the gates Codex runs are *its self-validation*; if it loops
   a failing gate past the STOP rule, early-kill and take over
   ([[feedback_delegating_to_codex]] rule 3).
4. After it returns, **the acceptance gate runs HERE** (Codex's self-report is a
   hint, never trusted on its own):
   - **Verify every line** of the diff.
   - **Run the AUTHORITATIVE `discipline-review` walk myself** on Codex's diff —
     the independent, adversarial eight-check walk + row-coverage map. For a
     subsystem extraction, also run `architecture-audit` over the new module
     boundary. **Iterate:** fix `[mechanical]` findings or hand them back to
     Codex; take `[design]` findings to a Codex #1 micro-consult; repeat until
     the walk is clean (nothing above NIT).
   - **Re-run the full gates myself** (the byte-identity acceptance proof).
   - **Run Codex #2** — a fresh read-only full-scope review.
   This is why the prompt asks Codex only to *write to* the discipline standard
   and self-check: the real review is independent, here, and iterated.

---

## === PROMPT === (everything below is sent to Codex)

You are implementing a change in a **RESEARCH codebase that has a STRICT coding
protocol**. You are the implementer; a human verifier reviews **every line** and
re-runs every gate after you. Write as a careful repo contributor, not as a
one-shot patcher.

### THE MISSION (weigh every choice against it)

This repo exists to run paper experiments — IRT-enhanced GRPO (mechanisms M1–M5)
on a ~40,927-item math bank: long, large-scale **single-GPU and DDP** runs that
must not crash or silently corrupt days in. Your change must leave those runs
**byte-identical on the happy path** unless the task explicitly says otherwise.
Correctness and stability outrank everything; this is research code — **no
enterprise ceremony**.

### CAMPAIGN CONTEXT (frame every decision with it — for YOUR reasoning, NOT for code comments)

This change is one task in an ongoing **structural-discipline campaign**: a deliberate, multi-stage effort to make the
code **principled, robust, elegant, and scalable** — dissolving prose/sentinel/implicit invariants into machine-enforced
typed shapes, removing accreted defensive cruft, and giving every piece of state a single clear owner. The bar is HIGH:
every change is gated against this protocol AND an adversarial discipline review before it lands, and the standing rule is
**"do the COMPLETE, principled thing — never a partial fix or a band-aid, never punt the hard half."**

⟨FILL-IN: one or two sentences placing THIS task in that campaign — what invariant/anti-pattern it dissolves and why it
matters (e.g. a validity-critical paper-blocker; a demonstrated invariant failure being made structural).⟩

Standing campaign constraints (hold these as you work):
- **Byte-identity is the required outcome** unless the task explicitly sanctions a behavior change as more principled. The
  `simulate_all_paths.py` oracle is the proof. Be RIGOROUS — a happy-path divergence is a defect, not an acceptable side effect.
- **Research code, not production code.** It must be correct, stable for long single-machine and DDP runs, and readable for
  the next experimenter — but NO enterprise ceremony, no production machinery, no abstractions the experiments do not use.
  Over-engineering is a protocol violation here, not caution.
- **Principled over expedient.** Fix the invariant that actually fails; remove fragile logic rather than guarding it; one
  owner per side effect; a typed/structural form over cooperating booleans or sentinels. If you find yourself adding
  machinery to rescue machinery, delete the earlier choice instead.

(This campaign context is for YOUR reasoning only. It must NOT leak into code comments — the protocol requires comments for
a context-free reader, with NO references to "campaign"/"stage"/"task"/review rounds. Reason with the context; write
self-contained technical rationale.)

### STEP 0 — READ AND FOLLOW THE PROTOCOL

Read `docs/coding_protocol/coding_protocol.md` and obey it while writing, exactly
as a repo contributor must. In particular apply:

- **The discipline gate (its 5 questions):** make invalid states unrepresentable
  rather than probing for them; no guards for contract-excluded scenarios;
  failure stays loud; **NON-VACUOUS checks only** (a check earns its line only by
  converting a silent failure to loud or improving a plausible failure's
  diagnosis — enumerate the real PRODUCER of any guarded value); delete more than
  you add.
- **The "Generated-code self-review checklist" — walk ALL its rows over your diff
  before finishing:** layer ownership, state discipline (no sentinels, no
  ambiguous truthiness — use `is None` / exact predicates), one-definition-site
  (no duplicated logic), deletion test / no accretion, no hacks (no
  `isinstance`/`hasattr` type-dispatch, no inline imports, no defensive cruft, no
  over-engineering, **NO backward-compat shims / re-exports**), DDP discipline
  (collective count/order preserved; single-GPU and DDP as SEPARATE strategy
  paths, not scattered branches), numerical/dtype/device safety preserved, and
  comments that serve a **CONTEXT-FREE reader** (NO references to
  "campaign"/"stage"/review rounds/this task — only self-contained technical
  rationale; tracked-file refs only; **no external-library line numbers**).
- **Principled-solution defaults:** prefer the simple form a senior engineer
  ships; deletion over defense; a typed object over cooperating booleans; one
  definition site. Before any NEW mechanism, design it twice and prefer the form
  whose deletion would remove complexity, not redistribute it.
- **CHECK-vs-DOCUMENT for any NEW guard/check:** it survives ONLY if it is
  reachable AND the bad value has a real human/external PRODUCER (enumerate it:
  YAML/CLI/framework return — not another function whose type already rules it
  out) AND its absence is SILENTLY wrong (not already-loud) AND you cannot
  RESTRUCTURE the bad state out of existence. Else restructure (best) or document
  the contract — never add a vacuous guard.
- **Simple practiced solution:** build the ONE path the experiments actually
  take; do NOT add a second mechanism to rescue a problem an earlier choice
  created ("machinery to rescue machinery" — delete the earlier choice instead).
  An alternative mode reachable by a CONFIG KNOB is an ablation affordance (KEEP,
  even if unused now); only zero-caller-AND-no-knob code is dead.
- **The four `CLAUDE.md` pillars (read it; write to them):** (1) *refinement over
  accretion* — explore callers/callees first, fix the invariant that actually
  failed, remove or relocate fragile logic rather than guarding it, keep scope
  tight (flag orthogonal issues, do not fold them in); (2) *abstractions must earn
  their place* — direct calls + small pure helpers over wrappers/registries/
  dynamic dispatch; before extracting, ask whether deleting it removes complexity
  or merely redistributes it; (3) *make ownership + data flow obvious* — one writer
  per side effect, one owner per cache/field, persist named state verbatim; (4)
  *numerical & distributed discipline* — cast before precision-sensitive
  arithmetic, reduce SUMS/COUNTS not means, never gate a collective on a rank-local
  condition. After editing, review as a SKEPTICAL ML ENGINEER: wrong shapes, NaNs,
  dtype mismatches, checkpoint resume, DDP rank divergence, off-by-one, unintended
  numerical changes.

### SELF-REVIEW — write to the discipline-review standard, then report your walk

This repo's self-review checklist is codified as the **`discipline-review`**
instrument — read it and write to its bar:
- `.claude/skills/discipline-review/SKILL.md` — the fixed-order **eight-check
  walk** (= the protocol's Generated-code self-review checklist, grouped):
  layer ownership · state discipline · one-definition-site · deletion test ·
  distributed discipline · numerical/checkpoint safety · method fidelity ·
  tests.
- `.claude/skills/_shared/repo-review-core.md` — authorities + precedence, the
  do-not-re-raise registers, severity vocabulary, and the Iron-Law finding
  format.

Before finishing, walk your diff through the eight checks and **report a
row-coverage map** (one line per checklist row: where you answered it +
one-word outcome), answering each with **NAMED EVIDENCE** (what you
read/traced), **adversarially** — try to construct the violation and say why
it fails. A bare "pass" is a walk violation; surface-matching the diff to rule
names is the tick-farming the walk exists to prevent. Fix anything you catch.

**Your self-walk front-loads obvious issues; it is NOT the acceptance gate.**
The human verifier runs the AUTHORITATIVE discipline-review walk on your diff
and iterates with you, then a separate full-scope review runs before the
change is accepted — so write for an independent adversarial reader, do not
optimize a clean-looking self-report.

### SCOPE — THE COMPLETE LOOP (update EVERY consumer, not just production)

A change **re-opens the obligations of everything that depends on the changed
surface.** Edit the production code AND every consumer in the SAME pass — cutting
tests / simulate / validation from scope is the incomplete-work pattern that
introduces silent regressions.

Production files in scope:
⟨FILL-IN: exact production files + the NEW module(s)⟩

Consumers you MUST also update (discover them, do not trust a hand list):
- **Callers** of any changed/renamed/deleted symbol.
- **Unit + integration tests** that reference the changed surface (these are
  gitignored — sweep with `rg --no-ignore`).
- **The simulate oracle** `scripts/simulate_all_paths.py` (untracked but live —
  it imports the IRT-layer surface throughout).
- **Validation / analysis scripts** under `scripts/` that touch the surface.
- **Docs/contract:** `docs/ddp_contract.md` and any doc that describes the
  changed surface move WITH the code, carrying zero stale claims.

Authoritative consumer sweep (run it, migrate every hit, re-run until clean):
```
rg --no-ignore -n '⟨FILL-IN: regex for the changed/removed symbols + imports⟩' --type py
```
Old code that is now dead **is deleted in this pass** — no re-exports, no
compatibility shims (the repo policy is no-backward-compat; legacy callers
migrate, they are not bridged).

### REASON WIDE, EDIT NARROW — read the whole system, reason about every ripple

Two scopes, deliberately different — keep them distinct:
- **READ / REASON: WIDE.** To understand how each change propagates, read broadly
  before AND while you edit: the ENTIRE `irt_grpo/` package, all of `scripts/`
  (incl. the simulate oracle and the analysis/validation scripts), BOTH test trees
  (`misc/tests/` and `tests/`), and the installed library source (site-packages:
  torch / trl / accelerate / transformers) whenever a library behavior is in
  question. Do NOT reason from this prompt's file list alone or from remembered
  behavior — independently re-derive, tree-wide, every caller, consumer, importer,
  and dispatch path of every symbol you touch: direct call, `getattr`/`hasattr`
  string dispatch, registry/factory lookup, inheritance/MRO resolution, and
  unexecuted scripts. Build the actual import graph and call graph for each change;
  the prompt's lists are a hypothesis to verify, never the boundary of your
  reasoning.
- **EDIT / WRITE: NARROW.** Only the named production set and their genuine
  consumers (the SCOPE section above). If your wide reasoning shows a ripple
  reaches a file NOT in that set, STOP and report it — do not silently expand the
  edit set (silent scope expansion is the thrash pattern; surfacing the ripple is
  the correct move).

For every change, trace the full blast radius before AND after writing: what reads
this, what imports this, which dispatch forms reach it, and what would silently
still "work" but now do the wrong thing? Per-change ripples to prove:
⟨FILL-IN: one bullet per fix naming its specific blast-radius questions — e.g.
import-cycle freedom for a new leaf module; name collisions for a new symbol;
third-subclass / MRO effects for a lifted or deleted method; all dispatch forms
for a deletion; rank/collective reachability for a distributed change.⟩

A later consult or review that surfaces a caller, importer, or ripple you did not
trace means this wide reasoning was incomplete — the exact failure mode this
section exists to prevent.

### THE DESIGN CONTRACT (decided by the design consult — implement it, don't gratuitously redesign)

⟨FILL-IN: the exact, complete design — new symbols with full signatures and
field lists; which existing bodies move verbatim vs. which are rewritten; the
collective sequence and its gating that must be preserved 1:1; what is deleted;
how single-GPU vs DDP split as strategies. Mark any genuine sketch explicitly;
everything else is final. Point at the validated design DOC as the authority.⟩

**Freedom + obligation to surface design holes.** The design went through a
consult + review, so do NOT gratuitously redesign settled decisions — BUT
implementation is itself a test of the plan: a validated design can still hide a
hole, contradiction, or unimplementable/wrong case that only appears in code. If
you hit one, STOP and REPORT it (design location + the concrete problem +
a proposed resolution with alternatives weighed) — never silently deviate, never
blindly implement something you can see is wrong. Calibrate: a SMALL obviously-
correct gap (missed import, off-by-one in a relocated body, a consumer the sweep
surfaces that the design didn't name) → fix forward + note it; anything that
changes a DESIGN DECISION (a boundary, a collective's placement, an interface) →
STOP and report, don't decide unilaterally. Flagging a real design hole is
SUCCESS — it is why implementation is a test of the plan.

### HARD CONSTRAINTS (a violation fails the human gate — do not trade one off for another)

- **Collective count/order unchanged** on the training/log/save happy paths
  (single-GPU and DDP). `scripts/simulate_all_paths.py` is the end-to-end oracle;
  its exact-value checks are the byte-identity proof. ⟨FILL-IN: the one declared
  exception for this stage, if any — else "no exceptions this stage".⟩
- **Numerical/DDP discipline** (the failure modes a collective refactor hits):
  reduce distributed SUMS and COUNTS, never pre-averaged means; cast operands
  before precision-sensitive arithmetic and preserve dtype/device through the
  move; NEVER gate a collective on a rank-local condition (convert to a
  rank-consistent decision — gather/reduce/broadcast — first); mind staging
  devices (NCCL requires CUDA tensors); add no new hot-path allocations,
  CPU↔GPU syncs, or extra collectives (they are experiment risks, not just perf).
- **Numerics byte-identical** single-GPU and DDP on the happy path; **offline
  calibration byte-identical**. If the task is a pure relocation, state "no
  behavior change on the happy path" and make it true.
- **No new config fields.** **No backward-compat shims / re-exports.** Frozen
  stack: torchrun + Accelerate-owned LLM lifecycle, raw `torch.distributed`
  confined to `irt_grpo/ddp.py`'s runtime, ONE global process group, bf16 GPUs,
  NCCL prod / gloo tests — do not add FSDP/DeepSpeed/elastic affordances.
- When unsure how a library layer behaves, **read the installed source**
  (site-packages) and cite it; do not reason from remembered behavior.

### GATES — RUN THE FAST SANDBOX-FAITHFUL GATES YOURSELF; THE HUMAN OWNS THE HOST SIMULATE

Run these as your self-validation and fix forward to green. Run the COMPLETE
`misc/tests/` TREE — NOT a `unit/`+`integration/`+`mathematical/` subset: that
subset has silently hidden rotted tests before (264+ tests, 2 files rotted
undetected). Exact commands, in order:
```bash
# (if you touched a calibration script not exercised by the suite, syntax-check it)
python3 -c "import ast; ast.parse(open('<file>').read()); print('ok')"
# COMPLETE misc tests (the whole tree, not the 3-subdir subset)
PYTHONPATH=misc/tests:. pytest misc/tests/ -q
# Contract harness
PYTHONPATH=misc/tests:. pytest tests/ -q
# Smoke (run if the training loop / callback path is touched)
python scripts/smoke_test_cmirt.py
```
(Use `-x` only while iterating; drop it for the final run so you see ALL failures.)
Plus any validation script the change touches:
⟨FILL-IN: e.g. `python scripts/validate_off_policy_replay_offline.py`, or "none".⟩

**Do NOT run the full `python scripts/simulate_all_paths.py` sweep.** It is the
byte-identity HARD GATE, but it is only FAITHFUL on the production host: this
bwrap sandbox is CPU-only, so its long-stochastic scenarios (e.g.
`long_run_stability`) diverge on CPU-env numerics and CANNOT prove byte-identity,
while a full sweep costs ~20–30 min and yields a result you would have to
special-case as an artifact. The HUMAN VERIFIER runs the authoritative full
simulate on the host after you hand back. If you need an early divergence signal
on a path you SPECIFICALLY touched, run ONE targeted scenario
(`python scripts/simulate_all_paths.py --test <scenario>`) — never the full sweep.

Gate discipline (non-negotiable):
- **When a gate fails, CLASSIFY THE ROOT CAUSE before touching anything** — do
  NOT reflexively "fix forward." Three cases (per protocol §8):
  - *Stale test* — it pins OLD behavior or an internal shape this change
    legitimately alters (most often a moved/renamed-symbol CALL SITE needing
    migration). → update the test to the corrected behavior / new call site and
    say which in your report.
  - *Real code bug* — the change introduced a divergence. → fix the CODE. For a
    byte-identical refactor, a numeric/parity-test failure (or a targeted simulate
    scenario you ran) is almost always a REAL divergence — investigate it as a code
    bug FIRST; do NOT assume the test is stale and adjust it.
  - *Design hole* — the failure reveals a flaw the design didn't anticipate. →
    STOP and report per the DESIGN CONTRACT design-hole rule; do not patch around.
  - *Sandbox-environment artifact* — your bwrap sandbox is NOT the production host:
    no GPU (TRL rejects bf16 on CPU), read-only `$HOME` (HF `datasets` cache-locks),
    CPU-only threading/numerics that shift UNSEEDED long stochastic trajectories. A
    failure that reproduces IDENTICALLY on HEAD-in-this-sandbox is the environment,
    not your change. → classify by running the FAILING check on HEAD in the SAME
    sandbox (a `git worktree` at the base commit) and FLAG it with that comparison;
    do NOT chase it as a code bug and do NOT bend code to make it pass.
- **For a byte-identical refactor, the byte-identity proof is the ENV-INSENSITIVE
  checks** (exact-value / frozen-oracle — they re-run identically anywhere). A
  threshold/stability check over a long stochastic run, an unseeded-at-entry
  scenario, or a GPU-precision/bf16 path is ENV-SENSITIVE — a sandbox-only failure
  there is NOT part of the byte-identity proof. If you run a targeted simulate
  scenario or the smoke gate and it fails ONLY in-sandbox, classify it with one
  HEAD-in-sandbox comparison rather than chasing it as a code bug.
- **Never weaken a test to pass it** — no tolerance widening, no removed
  assertions, no `skip`/`xfail`.
- **Never invent a test to justify a production change**, and never bend
  production to satisfy a fabricated test. A check/test must have a real producer
  and a real failure it prevents.
- **THE STOP RULE (bounded iteration):** if the **same gate fails the same way
  after ~2–3 focused fix attempts**, STOP. Do not thrash. Report the diff so far,
  the failing command + output, and your diagnosis, and hand it back for human
  adjudication — a persistent failure usually means a design-stage issue, not a
  code-tweak issue.
- **Stay in scope.** Do not edit files outside the named production set and their
  genuine consumers to chase a failure. If you find an **orthogonal** issue,
  FLAG it in your report — do not fix it in this pass.

### DELIVER (report format)

1. **Files changed** — each with a one-line "why".
2. **Protocol self-review** — the checklist rows you walked + issues you caught
   and fixed (no unticked-reasoning rows).
3. **Consumer sweep** — the `rg --no-ignore` command output before/after,
   showing every hit migrated.
4. **Gate results** — each command, pass/fail, and the test/scenario counts
   (e.g. `simulate_all_paths.py: N/N scenarios green`).
5. **STOP-rule escalations** — any gate you stopped on, with the failing output.
6. **Design holes surfaced** (first-class, not buried) — design §/location +
   problem + proposed resolution, for anything implementation revealed.
7. **Impact claim** (protocol §9) — explicitly "no behavior change on the happy
   path" (for a byte-identical refactor), OR "deliberate change scoped to X/Y"
   if behavior changed. A happy-path behavior change on a refactor is a design
   hole to STOP and flag, not to ship silently.
8. **Orthogonal issues flagged** (not fixed) — location + one-line description.

## === END PROMPT ===

---

## Invocation (for me — workspace-write / execute mode)

```bash
codex exec --skip-git-repo-check \
  -c 'sandbox_permissions=["disk-full-read-access","network-full-access"]' \
  -c approval_policy=never \
  --sandbox workspace-write \
  - < /tmp/<stage>_impl_prompt.txt 2>&1 | tee /tmp/<stage>_impl.log
```
Run via Bash with `dangerouslyDisableSandbox: true` (Codex owns its own sandbox).
Then: monitor the log, verify every line, re-run the gates myself, run Codex #2.
