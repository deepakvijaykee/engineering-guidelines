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
3. **One workflow (`swengstack` → 10 focused skills + `independent-reviewer.md`):**
   scales depth by risk and runs four checks—define the goal and design before
   coding, trim unneeded code after tests pass, run full checks fresh, and get
   an independent read-only review on high-risk work.

## Getting started

**1. Install the skills once on your machine** (plus `independent-reviewer` for
Claude Code):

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

## Day-to-day workflow

Match depth to risk—keep small edits fast, and pull in heavier steps only when
the task calls for them:

- **Small, local fix** (typo, config tweak, localized bug with no interface,
  schema, ownership, concurrency, or security change): ask the agent normally.
  It traces callers, edits, trims unneeded code, runs your verification command
  fresh, and reports literal output.
- **Unclear scope, greenfield system, or hard-to-reverse decision:** start with
  `grill-design`. It checks existing code first, interviews you in short rounds
  to settle open choices, and writes a 1-page `docs/design.md` (plus a decision
  record under `docs/decisions/` if hard to undo). For big bets, run a Mode 1
  Design review with `independent-reviewer.md` before writing code.
- **Feature, non-trivial bug fix, or risky change:** use `swengstack`. It builds
  one vertical slice from real caller to final output and enforces four checks:
  1. Trace callers, state single owners, and run a failing check before fixing.
  2. Build the smallest working slice, then trim unneeded guards, wrappers, and
     dead paths once tests pass.
  3. Run the repo's full check command fresh after the final edit, reporting
     exact commands, literal output, and any `NOT RUN` paths.
  4. On high-risk or multi-module changes, run a fresh read-only review using
     `independent-reviewer.md` (fixing real root causes; small, tested follow-up
     fixes need only a targeted check rather than another full re-review).
- **Refactoring messy code:** run `deepen-architecture` first if module
  boundaries are tangled, then follow `swengstack`'s refactor loop—lock outer
  behavior with a passing test, delete dead weight first, migrate callers in
  small green steps, and confirm the result is easier to read.
- **Milestones and recurring mistakes:** run `independent-reviewer.md` (Mode 3
  whole-area audit) alongside `harden-repo` to turn repeated mistakes into
  types, lints, or tests and trim stale prose.

When steering an agent, three habits pay off most: keep `AGENTS.md` current,
ask for literal command output (and honest `NOT RUN` notes) instead of prose
summaries, and stop once the solution is correct, simple, and verified.

## Skills (`procedures/skills/`)

| Group | Skills | When to use them |
|---|---|---|
| **Entry workflow** | `swengstack` | Start here for non-trivial work: scales depth by risk, covers end-to-end building and safe refactoring, and routes to specialist skills |
| **Design & explain** | `grill-design`, `deepen-architecture`, `show-me` | Settle unclear requirements and write 1-page designs, simplify messy module boundaries, or explain code visually |
| **Debug & measure** | `diagnose-bug`, `benchmark-check` | Repro-first debugging for hard or flaky bugs, or vetting speedups and slowdowns |
| **Verify, stress-test & harden** | `verify-app`, `blast-radius`, `interrogate`, `harden-repo` | Build scripted end-to-end checks, prove what else a diff could break, run adversarial reviews in isolated copies, or turn recurring bugs into code checks and trim bloated docs |
| **Long runs** | `orchestrate-work` | Keep one goal intact across multi-session or multi-agent work with clean handoffs and honored user pauses |

## Repository layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | Ten universal engineering rules, code quality bar, autonomy, and honesty (~1,500 words) | Loaded in every adopting repo |
| `packs/general.md` | Everyday architecture, boundaries, errors, security, types, state, concurrency, tests, readability, and logging | Loaded in every code repo |
| `packs/llm-training.md` | Framework ownership, distributed training, checkpoints, numerics, tokenization, evaluation, and metrics | Add for model training repos |
| `packs/rl-training.md` | Behavior vs. scored policy, advantages, baselines, loss aggregation, KL anchors, verifiers, and replay | Add for RL on LLMs (with `general` and `llm-training`) |
| `packs/research-evidence.md` | Preregistration, matched controls, ablations, and honest experimental reporting | Add for research repos making empirical claims |
| `procedures/skills/` | `swengstack` entry workflow plus 10 focused skills | Installed via `./install.sh user` |
| `procedures/agents/independent-reviewer.md` | Read-only review brief covering design review, code review, and whole-area audits (`APPROVE` / `CLEAN` / `HOLD`) | Copied into `.guidelines/` and installed as a Claude subagent |
| `templates/` | Shared `AGENTS.md` template and small `CLAUDE.md` import adapter | Rendered by `./install.sh project` |
| `ledger/lessons.md` | Real past failures, their root causes, and the rules preventing them | Read before changing or removing a rule |
| `ledger/coverage.md` | Record of every rule from the original source docs and where it landed | Audit trail showing nothing was silently dropped |
| `AGENTS.md`, `CLAUDE.md` | Self-wiring instructions for agents working on this repo | Loaded automatically in this repo |
| `tests/test_repo.py` | Lean installer, skill-wiring, rule-ID, word-budget, and tool-neutrality checks | Self-tests for this repo |
| `analysis/` | Historical evidence reports behind the ledger | Reference only; never edited |
| `sources/` | Read-only archive of original source docs with checksums | Reference only; never edited |

## Changing the guidelines

Rules change only from real failures seen in working repositories:

1. Record the failure, root cause, and proposed rule in `ledger/lessons.md`.
2. Update the single rule that best covers it (prefer sharpening or deleting
   over adding, and stay within the word budgets checked by `tests/test_repo.py`).
3. Run the verification check below and validate the change on real coding work.

Removing or weakening a rule requires checking its entry in `ledger/lessons.md`
first.

```bash
bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
```
