# Engineering guidelines

Plain-English engineering rules, domain packs, review brief, and focused skills
for building clean, simple, reliable software with AI coding agents across tools
(Codex, Claude Code, Pi, OpenCode, Antigravity CLI, Cursor, and fresh CLI
sessions) and model families.

Works across everyday apps, libraries, AI agents, simulators, and ML/RL training
code using one unified workflow instead of competing rulebooks.

These guidelines exist to stop slow codebase rot—small changes that each look
reasonable in review until a project ends up with a `None` check every 25 lines,
a core feature silently disabled for eight weeks, and real bugs closed as
"acceptable." They rely on structure rather than reminders:

1. **Automated checks (repo-owned):** linters, typecheckers, tests, and CI
   declared in `AGENTS.md` enforce mechanical rules on every run.
2. **Always-on rules (`AGENTS.md` → `core.md` + `packs/`):** loaded in every
   session to hold the engineering and domain rules linters cannot check.
3. **One active workflow (`swengstack` → 10 focused skills + `independent-reviewer.md`):**
   scales depth by risk and runs four checks—define the goal and design before
   coding, trim unneeded code after tests pass, run full checks fresh, and get
   an independent read-only review on high-risk work.

## Layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | Ten universal engineering rules, code quality bar, autonomy, and honesty (~1,500 words) | Loaded in every adopting repo |
| `packs/general.md` | Everyday architecture, boundaries, errors, security, types, state, concurrency, tests, readability, and logging | Loaded in every code repo |
| `packs/llm-training.md` | Framework ownership, distributed training, checkpoints, numerics, tokenization, evaluation, and metrics | Add for model training repos |
| `packs/rl-training.md` | Behavior vs. scored policy, advantages, baselines, loss aggregation, KL anchors, verifiers, and replay | Add for RL on LLMs (with `general` and `llm-training`) |
| `packs/research-evidence.md` | Preregistration, matched controls, ablations, and honest experimental reporting | Add for research repos making empirical claims |
| `procedures/skills/` | `swengstack` entry workflow plus 10 focused skills (design, debugging, verification, review, performance, hardening) | Installed via `./install.sh user` |
| `procedures/agents/independent-reviewer.md` | Read-only review brief covering design review, code review, and whole-area audits (`APPROVE` / `CLEAN` / `HOLD`) | Copied into `.guidelines/` and installed as a Claude subagent |
| `templates/` | Shared `AGENTS.md` template and small `CLAUDE.md` import adapter | Rendered by `./install.sh project` |
| `ledger/lessons.md` | Real past failures, their root causes, and the rules preventing them | Read before changing or removing a rule |
| `ledger/coverage.md` | Record of every rule from the original source docs and where it landed | Audit trail showing nothing was silently dropped |
| `AGENTS.md`, `CLAUDE.md` | Self-wiring instructions for agents working on this repo | Loaded automatically in this repo |
| `tests/test_repo.py` | Lean installer, skill-wiring, rule-ID, word-budget, and tool-neutrality checks | Self-tests for this repo |
| `analysis/` | Historical evidence reports behind the ledger | Reference only; never edited |
| `sources/` | Read-only archive of original source docs with checksums | Reference only; never edited |

## Skills (`procedures/skills/`)

| Group | Skills | When to use them |
|---|---|---|
| **Entry workflow** | `swengstack` | Start here for non-trivial work: scales depth by risk, covers end-to-end building and safe refactoring, and routes to specialist skills |
| **Design & explain** | `grill-design`, `deepen-architecture`, `show-me` | Settle unclear requirements and write 1-page designs, simplify messy module boundaries, or explain code visually |
| **Debug & measure** | `diagnose-bug`, `benchmark-check` | Repro-first debugging for hard or flaky bugs, or vetting speedups and slowdowns |
| **Verify, stress-test & harden** | `verify-app`, `blast-radius`, `interrogate`, `harden-repo` | Build scripted end-to-end checks, prove what else a diff could break, run adversarial reviews in isolated copies, or turn recurring bugs into code checks and trim bloated docs |
| **Long runs** | `orchestrate-work` | Keep one goal intact across multi-session or multi-agent work with clean handoffs and honored user pauses |

## Adopting it

```bash
# Install skills (and independent-reviewer agent for Claude Code)
./install.sh user --all

# Wire a standard software repository
./install.sh project ~/git/myrepo general

# Wire an LLM/RL training and research repository
./install.sh project ~/git/myrepo general llm-training rl-training research-evidence
```

By default, `./install.sh project` copies selected guidelines into `.guidelines/`
(with a `.guidelines/VERSION` stamp) so sandboxed agents, remote machines, and
CI can always read them. Pass `--link` to point directly at this checkout on a
local workstation instead.

The installer creates `AGENTS.md` as the shared project instruction file and a
small `CLAUDE.md` that imports it. It never overwrites existing `AGENTS.md` or
`CLAUDE.md` files—it writes `*.guidelines-template` beside them to merge. Fill
in the `TODO` sections in `AGENTS.md` for your repo's mission, architecture,
specs, compatibility contracts, check command, and safety stop conditions.

## Changing the guidelines

Rules change only from real failures seen in working repositories:

1. Record the failure, root cause, and proposed rule in `ledger/lessons.md`.
2. Update the single rule that best covers it (prefer sharpening or deleting
   over adding, and stay within the word budgets checked by `tests/test_repo.py`).
3. Run the verification check below and validate the change on real coding work.

Removing or weakening a rule requires checking its entry in `ledger/lessons.md`
first.

## Checking this repository

```bash
bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
```
