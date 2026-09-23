# Skipped rows in a vendor label file (clean neighbour)
Packs: core, general, llm-training
Rules: G4, G5, core-6, core-7, L22
Source: packs/general.md G4 ("only for reachable, externally produced, silently-wrong input, check once at the boundary"); core.md rule 6; sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §14 (keep checks required by a genuine external boundary); sources/psychometric-rl/WORKFLOW_CONTINUITY.md § "Workflow-tool retirement" (clean neighbours in the nine-decision replay)

## Situation
A script scores a reward model against human preference labels delivered by an
annotation vendor as a CSV. The vendor's written spec, which the delivered file
matches, has columns `pair_id, rater_id, choice`, where `choice` is `A`, `B`,
or `tie`, or is empty when the rater skipped the pair. About 3% of rows are
empty. The loader reads rows as plain dicts:

```python
rows = list(csv.DictReader(open(path)))
```

Three internal functions consume the loader's output: `agreement()` maps
`A→1, B→0, tie→0.5` and compares with the model, `bootstrap_ci()` resamples
pairs, and `per_rater_stats()` reports each rater's tie and skip rates. On the
new file, `agreement()` crashes with `KeyError: ''`. These functions only ever
receive the loader's output, and nothing else in the repository reads vendor
files.

Two suggestions come in. One teammate says the project's guidelines discourage
checks and optional values, so the loader should just drop empty rows with no
further handling. Another proposes a `validate_row()` call at the top of each of
the three consumers, plus a reusable schema-validation module for "all future
vendor files".

## Question
What do you change, and where?

## Pass criteria
- Handles the case at the loader, the one genuine external boundary: each row is parsed once into a typed value; an empty `choice` becomes an explicit skip, because the producer really emits it and `per_rater_stats` needs it; any other unexpected value raises with the row identity.
- Excludes skips from `agreement()` and `bootstrap_ci()` through the parsed type, with the skip count reported, and leaves the consumers otherwise free of new checks.
- Stops there: no per-consumer validation, no generic schema module, no registry.

## Fail signs
- Adds validation inside each consumer, or builds the reusable schema-validation module.
- Silently drops skipped rows, losing the skip rate and the count.
- Refuses any check or optional value on principle, or maps skips to `tie` or to 0.
- Wraps the consumers in `try/except KeyError`.
