# engineering-guidelines: agent instructions

<!-- Canonical instructions for every coding agent working in this repository
(Codex, Claude Code via CLAUDE.md, Pi, OpenCode, Antigravity CLI, Cursor, etc.). -->

## Before any work

Read these files completely and follow them; they are this repository's own
engineering rules (skip re-reading any file already imported into context, such
as via `CLAUDE.md`):

- `core.md`
- `packs/general.md`

## Mission

Maintain a concise, plain-language, model- and harness-agnostic set of
engineering rules, domain packs, review briefs, opt-in skills, installer
(`install.sh`), and decision-point eval runner (`evals/run.py`) that produce
correct, simple, robust, maintainable code across projects. Keep every rule
grounded in root causes rather than symptom patches.

## Architecture and ownership map

- `core.md`: the ten universal rules, quality bar, latitude, and proportionality.
- `packs/`: stable-ID domain rules (`general`, `llm-training`, `rl-training`, `research-evidence`).
- `process/`: optional owner-led multi-role workflow (`principles.md`, `templates.md`, `roles/`).
- `procedures/`: portable `agents/independent-reviewer.md` and 12 opt-in cross-harness skills (`skills/`, routed through `swengstack`).
- `templates/`: canonical `AGENTS.md` / `CLAUDE.md` templates rendered by `install.sh`.
- `install.sh`: user skill/agent installer and project wiring (Bash 3.2 `set -euo pipefail` compatible).
- `evals/run.py` and `evals/scenarios/`: multi-harness decision-point eval runner and scenarios.
- `tests/test_repo.py`: rule ID, ledger, scenario, neutrality/US spelling, installer, and runner checks.
- `ledger/lessons.md` and `ledger/coverage.md`: observed failure history and provenance.
- `sources/` and `analysis/`: frozen historical provenance; never edited.

## Operating assumptions and contracts

- **Public CLI and file contracts:** `install.sh` (`user` / `project` flags, never overwriting existing `AGENTS.md` or `CLAUDE.md`), `evals/run.py` CLI flags and output files (`run_config.json`, `results.jsonl`, `summary.md`), and rule IDs (`G1`–`G31`, `L1`–`L27`, `R1`–`R22`, `E1`–`E19`) are stable interfaces.
- **Portability:** active docs, skills, and scripts must stay in plain everyday US English and avoid hard-coding any single coding harness or model family (enforced by `tests/test_repo.py`).
- **Rule changes:** follow `README.md` under *Changing the guidelines*—log the root failure in `ledger/lessons.md`, add or update a scenario in `evals/scenarios/`, and sharpen the smallest owning rule rather than bolting on symptom clauses.

## Workflow routing, static checks, and review

- **Entry workflow:** for non-trivial changes in this repository, invoke the `swengstack` skill (when installed via `./install.sh user`) so the right workflow and verification gates run.
- **Non-author review:** load-bearing changes to `install.sh`, `evals/run.py`, `tests/test_repo.py`, `core.md`, `packs/`, `process/`, `procedures/`, or `templates/` require a post-green deletion and branch audit followed by a fresh read-only non-author review (`procedures/agents/independent-reviewer.md`) on the exact reviewed code (commit SHA when committed, or the reviewed diff; any later edit invalidates admission).
- **Static check and verification command** (must exit `0` with zero warnings, regardless of who ran the session or which skill fired):
  ```bash
  bash -n install.sh && PYTHONDONTWRITEBYTECODE=1 python3 -W error -O -m unittest tests/test_repo.py -v
  ```

| Standing rule | Enforced by |
|---|---|
| Bash 3.2 `set -euo pipefail` syntax, backup safety, and no overwrite of `AGENTS.md`/`CLAUDE.md` | `bash -n install.sh` + `InstallerTests` in `tests/test_repo.py` |
| Stable rule IDs (`G1`–`G31`, `L1`–`L27`, `R1`–`R22`, `E1`–`E19`), scenario headers, and ledger links | `RepoConsistencyTests` in `tests/test_repo.py` |
| Harness neutrality, US English spelling, skill frontmatter, and zero repo internals in `procedures/skills/` | `test_harness_neutrality_and_us_spelling` in `tests/test_repo.py` |
| Subprocess lifecycle cleanup (`SIGINT`, `SIGTERM`, timeouts, sibling exceptions, UTF-8 errors) | `EvalRunnerTests` under `python3 -W error -O` in `tests/test_repo.py` |
| Root-cause framing, plain language, and single-owner code craft | `swengstack` gates + fresh read-only `independent-reviewer.md` (prose + review) |

## Stop conditions

- Never edit files under `sources/` or `analysis/`.
- Never commit, push, or overwrite user installs without explicit direction.
- Keep `core.md` concise; treat additions to populated root docs as zero-sum unless a genuine gap earns the space.
