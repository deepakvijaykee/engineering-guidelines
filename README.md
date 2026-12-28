# Engineering guidelines

Plain-English engineering rules, domain packs, a read-only review brief, and
focused skills for building clean, simple, reliable software with AI coding
agents across tools (Codex, Claude Code, Pi, OpenCode, Antigravity CLI, Cursor,
and fresh CLI sessions) and model families.

Works across everyday apps, libraries, AI agents, simulators, and ML/RL training
code using one unified workflow instead of competing rulebooks.

## Why it exists

Codebases decay through small changes that each look reasonable in review—until
a project ends up with a `None` check every 25 lines, a core feature silently
disabled for eight weeks, and real bugs closed as "acceptable." These guidelines
rely on structure instead of reminders:

1. **Automated checks (repo-owned):** linters, typecheckers, tests, and CI
   declared in `AGENTS.md` enforce mechanical rules on every run.
2. **Always-on rules (`AGENTS.md` → `core.md` + `packs/`):** loaded in every
   session to hold the engineering and domain rules linters cannot check.
3. **One workflow (`swengstack` → 11 focused skills + `independent-reviewer.md`):**
   scales depth by risk and runs four checks—define the goal and design before
   coding, trim unneeded code after tests pass, run full checks fresh, and get
   an independent read-only review on high-risk work.

## Getting started

**1. Install the skills once on your machine** (plus `independent-reviewer` for
Claude Code, OpenCode, and Pi):

```bash
./install.sh user --all
```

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
| **4. Verify & stress-test** | `verify-app` + `blast-radius` + `interrogate` + `independent-reviewer.md` (Mode 2) | Scripted end-to-end app proof, runnable downstream impact proofs, isolated adversarial bug-hunting, and read-only non-author code review (checking code and specs or invariant notes against each other, deleted or weakened specs, tests, and safeguards, whole-loop fit, and full lifecycles). |
| **5. Prevent rot & tighten** | `independent-reviewer.md` (Mode 3) + `harden-repo` | Whole-repo and milestone audits (weighing what to change, remove, preserve, or defer) plus turning recurring bugs into types, lints, or tests, keeping unavoidable semantic invariants in short folder-local notes beside code, and deleting bloated or replaced prose. |

When steering an agent, three habits pay off most: keep `AGENTS.md` current,
ask for literal command output (and honest `NOT RUN` notes) instead of prose
summaries, and stop once the solution is correct, simple, and verified.

## Skills (`procedures/skills/`)

| Group | Skills | When to use them |
|---|---|---|
| **Entry workflow** | `swengstack` | Start here for non-trivial work: scales depth by risk, covers end-to-end building and safe refactoring, and routes to specialist skills |
| **Design, research & explain** | `grill-design`, `research-swarm`, `deepen-architecture`, `show-me` | Settle unclear requirements and write 1-page designs; fan out read-only parallel research swarms and isolated prototype bake-offs before locking an approach or across hard mid-build seams and disjoint codebase sweeps; simplify messy module boundaries; or explain code, review architecture and dependencies interactively, and frame major decisions with plain-language visuals and offline HTML briefings |
| **Debug & measure** | `diagnose-bug`, `benchmark-check` | Repro-first debugging for hard or flaky bugs, or vetting speedups and slowdowns |
| **Verify, stress-test & harden** | `verify-app`, `blast-radius`, `interrogate`, `harden-repo` | Build scripted end-to-end checks, prove what else a diff could break, run adversarial reviews in isolated copies, or turn recurring bugs into code checks and trim bloated docs |
| **Long runs** | `orchestrate-work` | Keep one goal intact across multi-session or multi-agent work with clean handoffs and honored user pauses |

## Repository layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | Ten universal engineering rules, code quality bar, autonomy, and honesty | Loaded in every adopting repo |
| `packs/general.md` | Everyday architecture, boundaries, errors, security, types, state, concurrency, tests, readability, and logging | Loaded in every code repo |
| `packs/llm-training.md` | Framework ownership, distributed training, checkpoints, numerics, tokenization, evaluation, and metrics | Add for model training repos |
| `packs/rl-training.md` | Behavior vs. scored policy, advantages, baselines, loss aggregation, KL anchors, verifiers, and replay | Add for RL on LLMs (with `general` and `llm-training`) |
| `packs/research-evidence.md` | Preregistration, matched controls, ablations, and honest experimental reporting | Add for research repos making empirical claims |
| `procedures/skills/` | `swengstack` entry workflow plus 11 focused skills | Installed via `./install.sh user` |
| `procedures/agents/independent-reviewer.md` | Read-only review brief covering design review, code review, and whole-area audits (`APPROVE` / `CLEAN` / `HOLD`) | Copied into `.guidelines/` and installed as a Claude Code, OpenCode, and Pi subagent |
| `templates/` | Shared `AGENTS.md` template and small `CLAUDE.md` import adapter | Rendered by `./install.sh project` |
| `ledger/lessons.md` | Real past failures, their root causes, and the rules preventing them | Read before changing or removing a rule |
| `AGENTS.md`, `CLAUDE.md` | Self-wiring instructions for agents working on this repo | Loaded automatically in this repo |
| `tests/test_repo.py` | Lean installer, skill-wiring, rule-ID, and tool-neutrality checks | Self-tests for this repo |

## Changing the guidelines

Rules change only from real failures seen in working repositories:

1. Record the failure, root cause, and proposed rule in `ledger/lessons.md`.
2. Update the single rule that best covers it (prefer sharpening or deleting
   over adding, and keep every rule in clear, complete plain English).
3. Run the verification check below and validate the change on real coding work.

Removing or weakening a rule requires checking its entry in `ledger/lessons.md`
first.

```bash
bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
```
