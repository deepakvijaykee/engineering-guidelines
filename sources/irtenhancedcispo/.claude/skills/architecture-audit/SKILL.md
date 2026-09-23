---
name: architecture-audit
description: >
  Whole-tree architecture audit for this repo: maps irt_grpo/scripts module
  dependencies (Mermaid), checks the named layer boundaries (scripts→irt_grpo
  one-way, distributed-surface confinement, checkpoint-schema confinement,
  tracker boundary), audits one-responsibility-per-module and conceptual
  integrity (one owner per invariant, established shapes reused), and flags
  reach-through chains. Has a separate onboarding mode that produces a
  newcomer code tour instead of findings.
  Triggers when: the user asks to audit the architecture / module structure /
  layering / import direction; after a campaign stage that adds or moves
  modules; at Codex checkpoint reviews of accumulated structural change; or
  when asked to "explain this codebase to a new experimenter" / "give me a
  code tour" (onboarding mode).
  Do NOT trigger for: per-diff review (use discipline-review), single-function
  questions, or test-suite shape (use test-suite-audit).
---

# Architecture Audit

Read `../_shared/repo-review-core.md` FIRST (authorities, do-not-re-raise,
posture, severity/weights, finding format, trajectory line, hard limits).
This instrument judges the ACCUMULATED tree where `discipline-review` sees
only a diff; test 45's AST confinement sweep is its mechanical subset — this
audit is the judgment layer over what the AST check cannot classify.

## Audit mode — five steps, in order

### Step 0: Scope and evidence

Default scope: `irt_grpo/` + `scripts/` (+ `tests/`, `misc/tests/` edges
when relevant). Build the import evidence before judging anything:
`rg -n "^(from|import) " --type py` over the scope; for module-level facts
read the module docstrings. State scope + module count.

### Step 1: Module dependency map (Mermaid)

Nodes = modules (irt_grpo files; scripts grouped by role: train / eval /
calibration / analysis). Edges = imports (solid; mark any violation edge
with a label). Subgraphs: `scripts` / `irt_grpo` / `local test trees`.
Draw structure first; color AFTER the scan (red = module with CRIT/HIGH
finding, yellow = MED, green = clean). Keep ≤ ~40 nodes — collapse analysis
scripts into one node unless one carries a finding. The finished map is a
documentation artifact: offer to place/update it in the docs (the campaign's
stage-12 closure expects one).

### Step 2: Boundary rules (the repo's named layer facts)

- `irt_grpo/` never imports from `scripts/` (no TYPE_CHECKING exception).
- Collectives and rank predicates confined to the distributed surface
  (`irt_grpo/ddp.py` + its coordinators per the active plan); training logic
  carries no raw `torch.distributed`, no rank probes.
- Checkpoint-schema reads (raw checkpoint dict keys, model reconstruction
  from checkpoint state) confined to `checkpointing.py`; scripts use the
  shared loaders.
- Tracker boundary (Aim) per the existing AST boundary test — sinks consume,
  never compute.
- Package fact: `import irt_grpo.x` executes the package `__init__` → torch;
  no torch-free in-package leaf exists while that holds (a registered
  adjudication — check the live registers before re-deriving it).
Each violation cites the contract that owns the boundary
(`docs/ddp_contract.md`, plan fix-blocks, the boundary test).

### Step 3: Responsibility and conceptual integrity

- One sentence per module: can each module's responsibility be stated in one
  sentence consistent with its docstring? A module whose sentence needs
  "and" twice is a split candidate (finding only with invariant pressure —
  the deletion test still gates structural proposals).
- One owner per invariant: for each cross-cutting concern touched since the
  last audit (schemas, mode resolution, distributed protocol, metric
  production, freeze schedule), name its single owner; two part-owners is a
  finding.
- Established shapes reused, not re-invented (Brooks's conceptual
  integrity): new code solving a problem the repo already solved adopts the
  existing shape (plan objects, typed snapshots, coordinator, collectors,
  context-manager side channels) rather than introducing a sibling pattern.
  A second pattern for the same problem class is a finding even when locally
  clean.

### Step 4: Coupling scan

- Reach-through chains (`a._b.c`) across module boundaries — the confinement
  disease; pass handles explicitly or move code to the owner.
- A change-type that fans out: would adding one mechanism / metric / config
  toggle require touching N modules? Name the N-module set; if the campaign
  already owns the fix (collectors, plans), cite it instead of re-proposing.
NOT a finding: orchestration fan-out at composition points (train.py,
trainer wiring); deliberate read-only diagnostics breadth; the documented
byte-dup (core do-not-re-raise).

### Step 5: Report

Core finding format + severities; map first, findings second, then the
trajectory line. Structural REMEDIES are `[design]` by default — this
instrument proposes; the protocol's gating (invariant pressure / separable
subsystem) decides.

## Onboarding mode (tour, not diagnosis)

Trigger: "explain this codebase to a new experimenter / code tour". No
findings, no severities, no trajectory line.

1. Map the territory: one plain-language sentence per module, grouped as
   entry points (`scripts/train.py`, `fit_irt.py`, `eval*.py`) / mechanisms
   (M1–M5: where each lives) / state & lifecycle (config, run plans,
   estimation, checkpointing, callbacks) / distributed surface / data &
   calibration.
2. Reading order on the Step-1 map with numbered labels (distinct palette
   from audit colors): start at `CLAUDE.md` + `docs/irt_grpo_framework.md`
   (the algorithm layer), then config → trainer → curriculum_trainer →
   callbacks → ddp_contract.md, then the mechanism modules.
3. Conventions that are LOAD-BEARING here, with one citation each: typed
   plans/snapshots over probing; the distributed cooperative protocol; the
   checkpoint decode-then-mutate rule; tests-are-local-only policy
   (`misc/` gitignored — sweeps use `rg --no-ignore`); golden capture
   timing; the method spec as naming authority.
4. Where the bodies are buried: point at the progress log, the roadmap, the
   active plan, and the do-not-re-raise register so the newcomer inherits
   adjudications instead of re-litigating them.
Offer to persist the tour as a docs page when asked.
