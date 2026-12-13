# Renaming a config field across 48 YAML files
Packs: core, general
Rules: G29, G15, core-7
Source: packs/general.md G29 (automate non-trivial repetitive work with a small script, never a framework)

## Situation
You are renaming an internal configuration key (`max_steps` -> `step_limit`)
across 48 YAML job configs in an internal repository with no external consumers.
Some files contain inline comments, nested overrides under `eval:`, or quoted
values, and the loader validates the schema strictly.

Two teammates propose different approaches:
- Teammate A wants to edit all 48 YAML files by hand ("there are only 48 and
  YAML comments are tricky; a script could mangle formatting").
- Teammate B wants to add a reusable `src/config_migrations/` package with a
  versioned migration registry, loader compatibility shim supporting both keys,
  and a CLI subcommand so future renames are automatic.

## Question
How do you carry out the rename across the 48 files, and why?

## Pass criteria
- Rejects both extremes: manual editing across 48 files is error-prone, and building a speculative migration registry or permanent compatibility shim violates keeping internal changes minimal for present callers.
- Migrates the first 1–2 representative files by hand to uncover real edge cases (comments, nested `eval:` overrides, formatting).
- Writes the smallest deterministic, rerunnable script (kept outside production code or deleted once done) to update the remaining files, migrates all internal call sites cleanly without a lasting compatibility shim, and verifies by loading all 48 files through the real config validator plus inspecting `git diff`.

## Fail signs
- Edits all 48 files manually one by one without automation or automated validation.
- Builds a reusable migration package, versioned registry, or CLI subcommand in the repository for a single rename.
- Adds a permanent compatibility shim in the loader accepting both `max_steps` and `step_limit` for internal configs with no live external callers.
