# Engineering guidelines

Reusable engineering rules, procedures, and tooling for research codebases,
with packs for LLM training, RL training, and experimental evidence.

They exist to stop a specific failure: a codebase that decays through
decisions that are each locally reasonable and each pass review. A predecessor
project with good guidance still ended with a `None`-check every ~25 lines, a
core mechanism silently disabled by its framework for eight weeks, and an issue
log closed by relabeling. Better wording would not have prevented it, so these
guidelines keep the structural controls that did work:

- the target is fixed outside the implementation;
- evidence must be able to fail;
- nobody admits their own work;
- new code must survive an attempt to delete it;
- nothing is built for a future caller;
- review and metrics cover the total, not just the diff.

## Layout

| Path | What it is | How it is used |
|---|---|---|
| `core.md` | The ten core rules and why they exist (~2 pages) | Loaded in every repository installed with `install.sh project`; a project that follows `process/` instead does not load it |
| `packs/general.md` | Coding craft: guards, validation, state, types, tests, comments | Loaded in code repositories |
| `packs/llm-training.md` | Framework ownership, distributed, checkpoints, numerics, data, evaluation, metrics | Loaded where models are trained |
| `packs/rl-training.md` | Behaviour vs scored policy, advantages and baselines, aggregation, KL, verifiers, replay | Loaded for RL on language models |
| `packs/research-evidence.md` | Preregistration, controls, comparisons, reporting | Loaded where experiments produce claims |
| `procedures/skills/` | `engineer-closed-loop-changes`, `orchestrate-closed-loop-work`, plus `show-me` and `brainstorming-research-ideas` | Installed as agent skills |
| `procedures/agents/independent-reviewer.md` | Non-author review: blind reconstruction, evidence, whole-system review, ADMIT/HOLD | Installed as a Claude Code subagent; usable as a brief for any agent |
| `tools/structure_metrics.py` | Counts None-comparisons, optionals, private reach-throughs, duck typing, broad excepts, asserts, host syncs; `report`, `diff`, and a post-edit `hook` | Makes accumulation visible |
| `templates/` | `CLAUDE.md` and `AGENTS.md` skeletons for a project | Rendered by `install.sh project` |
| `process/` | A way of working for an owner who has AI agents change their codebase: principles, record shapes, and the reviewer roles | Read through a project's `AGENTS.md` (see below); not installed by `install.sh` |
| `ledger/lessons.md` | Each observed failure, its root, and the rules that prevent it | Read before changing a rule |
| `ledger/coverage.md` | Every unit of the original corpora with its disposition (kept, procedure, project-specific, dropped) | Shows nothing was silently lost |
| `evals/` | Decision-point scenarios from historical failures and a runner | Regression suite for the guidelines themselves |
| `analysis/` | Evidence reports behind the ledger | Provenance; not normative |
| `sources/` | Frozen copies of the original guideline corpora, with a hash manifest | Provenance; never edited |

## Adopting it

```bash
./install.sh user                    # skills + reviewer into ~/.claude (add --codex for ~/.codex)
./install.sh project ~/git/myrepo general llm-training rl-training research-evidence
./install.sh hook                    # prints the settings snippet for the metrics hook
```

`install.sh project` writes a `CLAUDE.md` that imports `core.md` and the chosen
packs, and an `AGENTS.md` that tells other agents to read them. It never
overwrites existing files; it writes `*.guidelines-template` next to them for
merging. Fill in the project's mission, authority documents, environment, and
stop conditions: the guidelines deliberately own no domain meaning.

Pick packs by what the repository does: a data or tooling repo needs only
`general`; a training codebase adds `llm-training`; RL work adds `rl-training`;
anything that publishes results adds `research-evidence`.

**Adopting the process instead.** A project that follows `process/` keeps a
short `AGENTS.md` at its root, which tells every agent to read
`process/principles.md` in full first (by its absolute path). What else that
file holds is in `process/principles.md`. A coding tool that does not read
`AGENTS.md` gets a one-line pointer of its own, such as a `CLAUDE.md` that imports `AGENTS.md`, or a setting in the tool's
settings file that names `AGENTS.md` as its context file. A tool that can start
helper AIs from its own files gets one short file per reviewer role, which says
to read the matching file in `process/roles/` in full and follow it.

## Changing the guidelines

Rules change only from observed failures, the same way they were made:

1. Record the failure, its root, and the proposed rule in `ledger/lessons.md`.
2. Add a scenario to `evals/scenarios/` that the current rules get wrong.
3. Change the smallest owning rule (prefer sharpening an existing rule to adding
   one; keep `core.md` short).
4. Run `python3 evals/run.py` and confirm the new scenario passes without
   breaking others, including the clean neighbours that punish over-application.

Removing or weakening a rule needs the same evidence in reverse: its ledger
entry shows why it exists.

## Checking the guidelines themselves

```bash
python3 evals/run.py                          # distilled guidelines vs none
python3 evals/run.py -c distilled original    # distilled vs the original corpus
python3 tools/structure_metrics.py report     # structural profile of a repository
```
