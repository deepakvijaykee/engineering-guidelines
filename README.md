# Engineering guidelines

Reusable engineering rules, domain packs, review briefs, and workflows
for writing correct, clean, simple, and maintainable code with AI coding agents
across harnesses (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, Cursor,
and fresh CLI sessions) and model families.

Built to work across training code, agent systems, complex software frameworks
and harnesses, and environment or world-simulation engines without splitting
universal engineering craft into fragmented rulebooks.

They exist to stop a specific failure: a codebase that decays through decisions
that are each locally reasonable and each pass review. A predecessor project
with good guidance still ended with a `None`-check every ~25 lines, a core
mechanism silently disabled by its framework for eight weeks, and an issue log
closed by relabeling. Better wording would not have prevented it, so these
guidelines rely on structural controls:

- the target is fixed outside the implementation;
- evidence must be able to fail;
- nobody certifies their own work;
- new code must survive an attempt to delete it;
- nothing is built for a future caller;
- review and static checks cover the whole, not just the diff.

They work as a **three-layer stack**:
1. **Static checks (repository-owned):** linters, typecheckers, tests, and CI declared in `AGENTS.md` (with a `Rule -> Enforced by` table) hold every mechanical rule regardless of who ran the agent or which skill fired.
2. **Standing invariants (`AGENTS.md` → `core.md` + `packs/`):** `AGENTS.md` is loaded automatically by coding harnesses and directs every session and subagent to read `core.md` and the chosen `packs/`, holding judgment and domain rules that cannot be linted.
3. **Active workflow (`swengstack` → focused skills):** one entry skill routes non-trivial tasks by risk to the right workflow and enforces four gates (fit and shape before code, post-green deletion/branch audit, fresh verification evidence, and independent review/rigorous feedback reception).

## Layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | The ten core engineering rules, code quality bar, latitude, and proportionality (~2–3 pages) | Loaded in every adopting repository |
| `packs/general.md` | Unified architecture and coding standard for any codebase (libraries, frameworks, harnesses, agents, simulations, training): domain modeling, deep modules, boundaries, errors, security, types, state, scale, lifecycles, concurrency, determinism, tests, readability, observability | Loaded in every code repository |
| `packs/llm-training.md` | Framework ownership, distributed, checkpoints, numerics, data, evaluation, metrics | Loaded where models are trained |
| `packs/rl-training.md` | Behavior vs. scored policy, advantages and baselines, aggregation, KL, verifiers, replay | Loaded for RL on language models (with `general` and `llm-training`) |
| `packs/research-evidence.md` | Preregistration, controls, comparisons, honest reporting | Loaded where experiments produce claims |
| `procedures/skills/` | 12 opt-in cross-harness skills routed through the `swengstack` entry skill (design, closed-loop building, debugging, verification, review, benchmarking, and repo hardening; see below) | Installed via `install.sh user` |
| `procedures/agents/independent-reviewer.md` | Portable read-only non-author review brief (blind reconstruction, evidence, whole-system review, `ADMIT`/`HOLD`) | Used as a brief in any harness, or installed as a Claude Code subagent |
| `process/` | Optional owner-led multi-role workflow built on `core.md` and `packs/`: `principles.md`, `templates.md`, and specialized reviewer roles (`design`, `code`, `codebase`) | Opt-in via `install.sh project --process` |
| `templates/` | Single-source `AGENTS.md` skeletons (standard and `--process`) plus a thin `CLAUDE.md` pointer | Rendered by `install.sh project` |
| `ledger/lessons.md` | Each observed failure, its root mechanism, and the rules that prevent it | Read before changing a rule |
| `ledger/coverage.md` | Every unit of the original corpora with its disposition (kept, procedure, project-specific, dropped) | Shows nothing was silently lost |
| `evals/` | Decision-point scenarios from historical failures, clean neighbors, and a multi-harness runner | Regression suite for the guidelines themselves |
| `AGENTS.md`, `CLAUDE.md` | Self-wiring instructions for agents editing this repository itself | Loaded automatically by coding harnesses in this repo |
| `tests/test_repo.py` | Consistency, installer, spelling, and eval-runner tests | Self-tests for this repository |
| `analysis/` | Evidence reports behind the ledger | Provenance; not normative |
| `sources/` | Frozen copies of the original guideline corpora, with a hash manifest | Provenance; never edited |

## Opt-in skills (`procedures/skills/`)

| Group | Skills | When to reach for them |
|---|---|---|
| **Entry router** | `swengstack` | Single entry point for non-trivial work: classifies by risk, routes to the right workflow (including a behavior-preserving refactor loop), and enforces core gates |
| **Design & explain** | `grill-design`, `deepen-architecture`, `show-me` | Resolve open design decisions before coding, deepen shallow module boundaries, or explain code visually |
| **Build & coordinate** | `engineer-closed-loop-changes`, `orchestrate-closed-loop-work` | Load-bearing or recurring changes needing full causal tracing, or multi-session / multi-agent continuity |
| **Debug & optimize** | `diagnose-bug`, `benchmark-check` | Hard or flaky bugs needing a tight red-capable repro loop, or vetting performance measurements |
| **Verify, review & harden** | `verify-app`, `blast-radius`, `interrogate`, `harden-repo` | Script end-to-end app verification, prove blast-radius safety by running code, run adversarial review, or replace recurring mistakes and dead prose with structural checks |

*(In `--process` repositories, `process/` replaces the standalone `swengstack`, `engineer-closed-loop-changes`, `orchestrate-closed-loop-work`, and `independent-reviewer` loop with its strict multi-role split; the remaining specialized design, debugging, verification, impact/adversarial, performance, and hardening skills complement both workflows.)*

## Adopting it

```bash
# Install skills into ~/.agents/skills (default; add --claude, --codex, or --all)
./install.sh user --all

# Wire a software framework, harness, agent, or simulation repository
./install.sh project ~/git/myrepo general

# Wire an LLM/RL training and research repository (adds specialized ML/science packs)
./install.sh project ~/git/myrepo general llm-training rl-training research-evidence

# Opt into the structured owner-led multi-role workflow (adds process/ + general)
./install.sh project --process ~/git/myrepo general
```

`install.sh project` copies selected guidelines into `.guidelines/` by default
so sandboxed agents, remote servers, and CI can always read them, and stamps
`.guidelines/VERSION` with source revision, mode, and packs (pass `--link` to
reference this checkout by absolute path on a local workstation instead). It
writes **`AGENTS.md`** as the single canonical project instructions file (read
directly by Codex, Pi, OpenCode, Antigravity CLI, Cursor, and other harnesses)
and a thin **`CLAUDE.md`** that imports `@AGENTS.md` plus the chosen guideline
files. It never overwrites existing `AGENTS.md` or `CLAUDE.md` files; it writes
`*.guidelines-template` next to them for merging. Fill in the project's mission,
architecture map, authority documents, compatibility contracts, environment,
and stop conditions in `AGENTS.md`: these guidelines never own domain meaning.

Pick packs by what the repository does:
- any software repository (libraries, frameworks, complex harnesses, agent
  systems, environments/world simulations, tooling): `general`
- model training: add `llm-training`
- RL on language models: add `rl-training` (with `general` and `llm-training`)
- experimental claims: add `research-evidence`

## Changing the guidelines

Rules change only from observed failures, the same way they were made:

1. Record the failure, its root, and the proposed rule in `ledger/lessons.md`.
2. Add a scenario to `evals/scenarios/` that the current rules get wrong.
3. Change the smallest owning rule (prefer sharpening an existing rule to adding
   one; keep `core.md` short).
4. Run `python3 evals/run.py` and confirm the new scenario passes without
   breaking others, including the clean neighbors that punish over-application.

Removing or weakening a rule needs the same evidence in reverse: its ledger
entry shows why it exists.

## Checking the guidelines themselves

```bash
bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
python3 evals/run.py                          # distilled guidelines vs none
python3 evals/run.py -c distilled original    # distilled vs the original corpus
python3 evals/run.py --runner-cmd "codex exec --skip-git-repo-check -"
```
