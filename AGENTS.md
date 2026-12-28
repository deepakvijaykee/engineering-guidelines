# engineering-guidelines: agent instructions

<!-- Shared instructions for every coding tool working on this repository
(Codex, Claude Code via CLAUDE.md, Pi, OpenCode, Antigravity CLI, Cursor, etc.). -->

## Before any work

Read and follow these files (skip re-reading any file already loaded into
context via `CLAUDE.md`):

- `core.md`
- `packs/general.md`

## Mission

Maintain one holistic, tool- and model-agnostic end-to-end engineering system
(not a loose catalog of skills) that guides AI coding agents to design software
systems and write code at the standard of a strong principal engineer—correct,
principled, simple, scalable, robust, and built for humans to read and maintain
across apps, libraries, complex frameworks and harnesses, agents, simulations,
and ML/RL research.

Keep this repository itself clean, self-contained, and grounded in distilled
structural root causes rather than symptom patches, stale domain snippets, or
ceremony.

## Architecture and ownership map

- `core.md`: overarching system aim, ten universal engineering rules, systems-and-code quality bar, autonomy, and honesty.
- `packs/`: stable-ID domain rules (`general`, `llm-training`, `rl-training`, `research-evidence`).
- `procedures/`: unified read-only `agents/independent-reviewer.md` and 11 skills split into `skills/core/` (6 everyday spine skills, entered via `swengstack`) and `skills/auxiliary/` (5 situational specialists).
- `templates/`: shared `AGENTS.md` template and small `CLAUDE.md` import adapter rendered by `install.sh`.
- `install.sh`: user skill/agent installer (with safe backup and retired-skill cleanup) and project wiring (Bash 3.2 `set -euo pipefail` compatible).
- `tests/test_repo.py`: plumbing-only checks for `install.sh`, rendered template paths, skill tiers and wiring, rule IDs, ledger links, and tool neutrality.
- `ledger/lessons.md`: observed failure history behind the rules.

## Operating contracts

- **One holistic system, one owner per concept:** keep automated checks, always-on principles (`core.md` + `packs/`), the review brief (`independent-reviewer.md`), and procedural skills cleanly separated so each concept lives in one authoritative layer instead of being copied across files. Add a new standalone skill only for a genuinely distinct workflow that does not belong inside the existing loop.
- **Stable interfaces:** `install.sh` (`user` and `project` flags, safe backup/retirement without overwriting existing `AGENTS.md`, `CLAUDE.md`, or unrelated user skills) and pack rule IDs (`G1`–`G31`, `L1`–`L27`, `R1`–`R22`, `E1`–`E19`).
- **Plain human language, portability, and self-containment:** write complete, natural, consistent prose across every file; avoid hard-coding any single coding tool, model family, or external/private repo context; keep `install.sh` and `tests/test_repo.py` clean and minimal.
- **Root-cause evolution without loss or churn:** log real failures in `ledger/lessons.md`, distill general structural rules rather than symptom patches or case overfits, integrate edits naturally, keep all repo artifacts in sync, preserve earned substance, and make every change and review pass earn its way in.

## Workflow, checks, and review

- **Entry workflow:** use `swengstack` (when installed) for non-trivial changes.
- **Independent review:** important changes to `install.sh`, `tests/test_repo.py`, `core.md`, `packs/`, `procedures/`, or `templates/` need two final steps: trim unneeded code and prose after checks pass, then run a fresh read-only review (`procedures/agents/independent-reviewer.md`) on that exact commit or diff. Small, local, tested follow-up fixes need only a targeted check or test run; structural or defect fixes earn another fresh review pass until approved.
- **Verification command** (must exit `0` with zero warnings):
  ```bash
  bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
  ```

| Standing rule | Enforced by |
|---|---|
| Bash 3.2 `set -euo pipefail` syntax, safe installs, valid rendered paths, clean agent frontmatter, and no overwrite of `AGENTS.md`/`CLAUDE.md` | `bash -n install.sh` + `InstallerTests` in `tests/test_repo.py` |
| Stable rule IDs, skill frontmatter and wiring, ledger links, and tool neutrality | `RepoSanityTests` in `tests/test_repo.py` |
| Plain human language, root-cause framing, and clean design | `swengstack` checks + fresh read-only `independent-reviewer.md` |

## Stop conditions

- Never commit, push, or overwrite user installs without explicit direction.
- Keep `core.md` and `packs/general.md` lean and clear—add to them only when a genuine gap earns the space, and never compress rules into cryptic shorthand to hit an arbitrary word count.
