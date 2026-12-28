# Engineering guidelines

One holistic, end-to-end engineering system that guides AI coding agents—across
tools (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, Cursor, and fresh CLI
sessions), model families, and fresh sessions—to design software systems and
write code at the standard of a strong principal engineer: correct, principled,
simple, scalable, robust, and easy for humans to read and maintain.

It applies timeless general principles across everyday apps, libraries, complex
frameworks and harnesses, AI agents, and environment or world simulations—with
opt-in packs for ML/RL training and empirical research—so teams use one unified
system instead of competing rulebooks or a loose pile of skills.

## Why it exists

Codebases decay through small changes that each look reasonable in review—until
a project ends up with defensive `None` checks every 25 lines, bolted-on
workarounds, compounding architectural debt, and real bugs closed as
"acceptable." AI agents also fail at two opposing poles: either over-engineering
and spinning in analysis, or overclaiming, guessing past gaps, and swinging 180°
when corrected.

This system counters both poles with structure instead of ceremony—keeping the
whole end-to-end system in view while staying grounded in reality, raw inputs,
and human-owned decisions—across three clearly separated layers:

1. **Automated checks (repo-owned):** linters, typecheckers, tests, and CI
   declared in `AGENTS.md` enforce mechanical rules on every run.
2. **Always-on principles (`AGENTS.md` → `core.md` + `packs/`):** loaded in
   every session to hold the system-design, coding, and domain judgment linters
   cannot check.
3. **One risk-scaled operating loop (`swengstack` core spine +
   `independent-reviewer.md`, plus auxiliary specialists when needed):** runs
   four plain-English checks—define the goal, system fit, and failing check
   before coding; trim unearned code after tests pass; run full checks fresh;
   and get an independent read-only review on high-risk work—while keeping human
   oversight calm, visual, and decision-complete.

## Getting started

**1. Install the operating loop once on your machine** (6 core skills + 5
auxiliary specialists, plus `independent-reviewer` for Claude Code, OpenCode,
and Pi; add `--core` to install only the core spine):

```bash
./install.sh user --all
```

Re-running `./install.sh user` safely backs up replaced entries and retires
superseded skills from earlier versions without touching unrelated user skills.

**2. Wire each project repository** with `AGENTS.md`, a small `CLAUDE.md`
adapter that imports it, and the packs the project needs:

```bash
# Standard app or library
./install.sh project ~/git/myrepo general

# LLM/RL training and research repository
./install.sh project ~/git/myrepo general llm-training rl-training research-evidence
```

By default, `./install.sh project` copies selected files into `.guidelines/`
(with a `.guidelines/VERSION` stamp) so sandboxed agents, remote machines, and
CI can always read them. Pass `--link` on a local workstation to point directly
at this checkout instead. Existing `AGENTS.md` or `CLAUDE.md` files are never
overwritten—the installer writes `*.guidelines-template` beside them to merge.

**3. Fill in `AGENTS.md`.** Replace the `TODO` sections with your repo's real
mission, architecture and ownership map, source-of-truth specs, compatibility
contracts, single verification command, and safety stop conditions. Keeping
that file short and concrete is what grounds every future session.

## End-to-end workflow

Match depth to risk—keep small local edits fast (check callers, the ownership
map, `docs/design.md`, and any covering folder-local invariant notes if
present, edit cleanly, trim unneeded code, run checks fresh), and pull in
heavier stages only when the task calls for them:

| Stage | What handles it | What it enforces |
|---|---|---|
| **0. Repo setup & standing guardrails** | `install.sh` → `AGENTS.md` + `core.md` + `packs/` | Repo-owned linters, typecheckers, and tests hold mechanical rules; `core.md` and chosen packs hold engineering judgment across every session and subagent. |
| **1. Clarify & design** | `grill-design` + `research-swarm` + `independent-reviewer.md` (Mode 1) + `show-me` | Starts from live code and raw inputs before asking, fans out read-only parallel research swarms when broad discovery could reshape the approach, settles open choices and operating assumptions, builds interactive architecture/dependency maps and zero-context plain-language HTML briefings with proactive caveats for major decisions, writes a 1-page `docs/design.md` (plus `docs/decisions/` for one-way doors and optional folder-local invariant notes for high-stakes modules), and runs blind design and frame review on big bets. |
| **2. Build & refactor** | `swengstack` + `deepen-architecture` + `orchestrate-work` + `research-swarm` | Scales depth by risk: direct path for small fixes, vertical slice + four checks for features, read-only swarms or isolated prototype bake-offs for hard seams, contract-locked disjoint parallel slices (never large write-swarms over coupled code), pinned behavior-preserving refactor loop for cleanups, and clean handoffs and pauses for long runs. |
| **3. Debug & measure** | `diagnose-bug` + `benchmark-check` | Fast failing repro first (keeping failing state intact) and bottleneck, tail-latency, and repeatability checks before claiming speedups. |
| **4. Verify & stress-test** | `independent-reviewer.md` (Mode 2) + `stress-test` + `verify-app` | Read-only non-author code review (checking code and specs or invariant notes against each other, deleted or weakened safeguards, whole-loop fit, and full lifecycles), runnable downstream blast-radius proofs and isolated adversarial breaking, plus scripted end-to-end app proof. |
| **5. Prevent rot & tighten** | `independent-reviewer.md` (Mode 3) + `harden-repo` | Whole-repo and milestone audits (weighing what to change, remove, preserve, or defer) plus turning recurring bugs into types, lints, or tests, keeping unavoidable semantic invariants in short folder-local notes beside code, and deleting bloated or replaced prose. |

When steering an agent, three habits pay off most: keep `AGENTS.md` current,
ask for literal command output (and honest `NOT RUN` notes) instead of prose
summaries, and stop once the solution is correct, simple, and verified.

## Operating loop skills (`procedures/skills/`)

### Core spine (`procedures/skills/core/`)

Everyday workflows that form the end-to-end design, build, refactor, debug,
continuity, and oversight loop (paired with
`procedures/agents/independent-reviewer.md`):

| Skill | Role in the loop |
|---|---|
| `swengstack` | Start here for non-trivial work: scales depth by risk, runs the build and behavior-preserving refactor loops and four core checks, and routes to core stages or auxiliary specialists |
| `grill-design` | Clarify and design new work from live code and raw inputs, settle open choices and simplifying assumptions, and capture 1-page `docs/design.md`, ADRs, or folder-local invariant notes |
| `deepen-architecture` | Survey high-churn areas of existing code for thin pass-throughs and leaked internals, match tests to dependency types, and compare 2–3 cleaner interfaces before refactoring |
| `diagnose-bug` | Six-step repro-first debugging for elusive, recurring, or flaky bugs |
| `orchestrate-work` | Keep user intent intact across long, interrupted, multi-session, or multi-agent work with continuity notes, compaction distrust, verbatim handoffs, honored pauses, and skimmable updates |
| `show-me` | Explain code and changes with the smallest fitting visual, build interactive offline HTML architecture/dependency maps, and produce zero-context plain-language decision briefings |

### Auxiliary specialists (`procedures/skills/auxiliary/`)

Situational deep-dive tools pulled in only when a specific need arises:

| Skill | When to pull it in |
|---|---|
| `research-swarm` | Fan out read-only parallel researchers across practice, literature, adjacent fields, or disjoint repo areas, and settle competing approaches with small isolated prototypes |
| `stress-test` | Prove a risky diff won't break real behavior before shipping—via downstream blast-radius proof up a five-rung ladder, fresh adversaries in isolated copies, or both |
| `verify-app` | One-time creation and end-to-end proof of a project-local `verify-<app>` runner when a repo lacks scripted e2e checks |
| `benchmark-check` | Vet performance or speedup claims across bottlenecks, fair tuning, physical limits, errors, repeatability, tail latency, and proof work ran |
| `harden-repo` | Turn recurring bugs, escaped defects, and bloated docs into architecture, types, lints, CI checks, or tests, and delete replaced prose |

## Repository layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | Overarching aim, ten universal engineering rules, systems-and-code quality bar, autonomy, and honesty | Loaded in every adopting repo |
| `packs/general.md` | Everyday architecture, boundaries, errors, security, types, state, concurrency, tests, readability, and logging | Loaded in every code repo |
| `packs/llm-training.md` | Framework ownership, distributed training, checkpoints, numerics, tokenization, evaluation, and metrics | Add for model training repos |
| `packs/rl-training.md` | Behavior vs. scored policy, advantages, baselines, loss aggregation, KL anchors, verifiers, and replay | Add for RL on LLMs (with `general` and `llm-training`) |
| `packs/research-evidence.md` | Preregistration, matched controls, ablations, and honest experimental reporting | Add for research repos making empirical claims |
| `procedures/skills/core/` | 6 everyday spine skills (`swengstack`, `grill-design`, `deepen-architecture`, `diagnose-bug`, `orchestrate-work`, `show-me`) | Installed via `./install.sh user` (or `--core`) |
| `procedures/skills/auxiliary/` | 5 situational specialists (`research-swarm`, `stress-test`, `verify-app`, `benchmark-check`, `harden-repo`) | Installed by default via `./install.sh user` |
| `procedures/agents/independent-reviewer.md` | Read-only review brief covering design review, code review, and whole-repo audits (`APPROVE` / `CLEAN` / `HOLD`) | Copied into `.guidelines/` and installed as a Claude Code, OpenCode, and Pi subagent |
| `templates/` | Shared `AGENTS.md` template and small `CLAUDE.md` import adapter | Rendered by `./install.sh project` |
| `ledger/lessons.md` | Real past failures, their root causes, and the rules preventing them | Read before changing or removing a rule |
| `AGENTS.md`, `CLAUDE.md` | Self-wiring instructions and repo-maintenance charter for agents working on this repo | Loaded automatically in this repo |
| `tests/test_repo.py` | Plumbing-only installer, skill-tier wiring, rule-ID, ledger-link, and tool-neutrality checks | Self-tests for this repo |

## Changing the guidelines

Keep this one holistic, self-contained, tool- and model-agnostic system—not a
growing shelf of disconnected skills. Rules change only from real failures or
recurring craft gaps seen in working repositories:

1. Record the failure, root cause, and owning fix in `ledger/lessons.md`.
2. Sharpen the single owning layer instead of repeating policy across files
   (add a new standalone skill only for a genuinely distinct workflow that does
   not belong in the existing loop, and write complete plain-English sentences
   rather than compressing for arbitrary word counts).
3. Run the verification check below and validate structural changes on real
   coding work.

Removing or weakening a rule requires checking its entry in `ledger/lessons.md`
first.

```bash
bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
```
