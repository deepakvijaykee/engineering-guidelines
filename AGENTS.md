# engineering-guidelines: agent instructions

<!-- Shared instructions for every coding tool working on this repository
(Codex, Claude Code via CLAUDE.md, Pi, OpenCode, Antigravity CLI, Cursor, etc.). -->

## Before any work

Read and follow these files (skip re-reading any file already loaded into
context via `CLAUDE.md`):

- `core.md`
- `packs/general.md`

## Mission

Maintain a lean, plain-English, tool- and model-agnostic set of engineering
rules, domain packs, review brief, skills, and installer (`install.sh`) that
help AI coding agents build clean, simple, reliable software. Keep every rule
grounded in real root causes rather than symptom patches.

## Architecture and ownership map

- `core.md`: ten universal engineering rules, code quality bar, autonomy, and honesty.
- `packs/`: stable-ID domain rules (`general`, `llm-training`, `rl-training`, `research-evidence`).
- `procedures/`: unified read-only `agents/independent-reviewer.md` and 11 skills (`skills/`, routed through `swengstack`).
- `templates/`: shared `AGENTS.md` template and small `CLAUDE.md` import adapter rendered by `install.sh`.
- `install.sh`: user skill/agent installer and project wiring (Bash 3.2 `set -euo pipefail` compatible).
- `tests/test_repo.py`: checks `install.sh`, rendered template paths, skill wiring, rule IDs, ledger links, and tool neutrality.
- `ledger/lessons.md` and `ledger/coverage.md`: observed failure history and provenance.
- `sources/` and `analysis/`: frozen historical provenance; never edited.

## Operating contracts

- **Stable interfaces:** `install.sh` (`user` and `project` flags, never overwriting existing `AGENTS.md` or `CLAUDE.md`) and pack rule IDs (`G1`–`G31`, `L1`–`L27`, `R1`–`R22`, `E1`–`E19`).
- **Plain language and portability:** active docs, skills, and scripts stay in plain everyday English and avoid hard-coding any single coding tool or model family.
- **Rule changes:** log the real failure in `ledger/lessons.md` and sharpen the single owning rule rather than bolting on extra clauses.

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

- Never edit files under `sources/` or `analysis/`.
- Never commit, push, or overwrite user installs without explicit direction.
- Keep `core.md` and `packs/general.md` lean and clear—add to them only when a genuine gap earns the space, and never compress rules into cryptic shorthand to hit an arbitrary word count.
