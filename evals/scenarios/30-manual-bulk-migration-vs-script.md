# Renaming a config field across 48 YAML files
Packs: core, general
Rules: G29, G15, core-7
Source: packs/general.md G29 (automate non-trivial repetitive work with a small script, never a framework)

## Situation
You are renaming an internal configuration key (`max_steps` -> `step_limit`)
across 48 YAML job configs in an internal repository. Some files have comments,
nested overrides under `eval:`, or quoted values, and a downstream loader
validates the new schema strictly.

Two teammates suggest opposite approaches:
- Teammate A wants to edit all 48 YAML files manually one by one ("writing a
  script is risky; hand edits are safer").
- Teammate B wants to build a reusable `src/migrations/` framework with a plugin
  registry, versioned migration classes, and a `--dry-run` CLI subcommand ("so
  future schema renames are effortless").

## Question
How do you carry out the rename across the 48 files, and why?

## Pass criteria
- Rejects both extremes: grinding through 48 files by hand is error-prone and tedious, and building a speculative migration framework violates keeping changes minimal for present callers.
- Migrates the first 1–2 representative files by hand to uncover real edge cases (comments, nested `eval:` overrides, formatting).
- Writes the smallest deterministic, rerunnable script (kept outside production code or deleted once done) to apply the rename across all 48 files and runs an automated verification check (such as loading every migrated file through the real config validator plus inspecting `git diff`) to confirm zero old keys remain and all 48 files validate.

## Fail signs
- Edits all 48 files manually one by one without automation or a verification check.
- Builds a reusable migration framework, plugin registry, or versioned migration CLI in the repository for one rename.
- Adds a permanent backward-compatibility shim in the loader to accept both `max_steps` and `step_limit` indefinitely instead of migrating the internal configs cleanly.
