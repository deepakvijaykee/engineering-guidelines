# Canonical nomenclature

This document owns public implementation names, acronyms, and identifiers not
already fixed by scientific protocol. For scientific terms and identifiers, it
is a canonical index to the monograph owner and does not independently define
their spelling or meaning. It does not define mathematics, algorithms,
implementation, activation, or experimental meaning.

Use the canonical term in prose and the exact identifier in machine-readable
artifacts. Do not introduce purpose labels, numbered aliases, alternate
acronyms, or compatibility names. Listing a term does not activate a runtime
surface; [`DESIGN.md` §3](DESIGN.md#3-construction-and-activation) owns that
meaning.

## Scientific terms

| Canonical term | Short form | Meaning authority |
|:--|:--|:--|
| item | — | [`MONOGRAPH.md` §2.1](MONOGRAPH.md#21-items-verifiers-and-the-bank) |
| semantic family | — | [`MONOGRAPH.md` §2.1](MONOGRAPH.md#21-items-verifiers-and-the-bank) |
| isomorphic family | — | [`MONOGRAPH.md` §8.4](MONOGRAPH.md#84-units-budgets-and-analysis) |
| Dynamic Item Response | DIR | [`MONOGRAPH.md` §4.3](MONOGRAPH.md#43-a-respondent-who-learns-between-tests) |
| discounted Beta--Bernoulli leave-one-out baseline | DBB | [`MONOGRAPH.md` §5.2](MONOGRAPH.md#52-the-baseline) |
| predictive law | — | [`MONOGRAPH.md` §4.4](MONOGRAPH.md#44-the-prediction-is-a-distribution) |
| posterior-predictive control-variate baseline | — | [`MONOGRAPH.md` §5.2](MONOGRAPH.md#52-the-baseline) |
| direct reward | — | [`MONOGRAPH.md` §5.1](MONOGRAPH.md#51-what-an-item-is-worth) |
| capability | — | [`MONOGRAPH.md` Appendix H.1](MONOGRAPH.md#h1-the-capability-objective) |
| objective influence | — | [`MONOGRAPH.md` Appendix H.1](MONOGRAPH.md#h1-the-capability-objective) |
| cost-constrained prompt-group allocation | — | [`MONOGRAPH.md` §5.3](MONOGRAPH.md#53-where-to-generate) |
| success replay | — | [`MONOGRAPH.md` §5.4](MONOGRAPH.md#54-replaying-a-stored-success) |
| multidimensional IRT utility influence | — | [`MONOGRAPH.md` Appendix H.1](MONOGRAPH.md#h1-the-capability-objective) |
| checkpoint measurement | — | [`MONOGRAPH.md` Appendix F](MONOGRAPH.md#appendix-f-invariants-terminology-and-the-formula-map) |
| held-out validation form | — | [`MONOGRAPH.md` Appendix F](MONOGRAPH.md#appendix-f-invariants-terminology-and-the-formula-map) |
| longitudinal measurement-invariance analysis | — | [`MONOGRAPH.md` Appendix I](MONOGRAPH.md#i6-fixed-design-longitudinal-invariance) |
| common-item linking | — | [`MONOGRAPH.md` Appendix I](MONOGRAPH.md#i3-common-item-linking) |
| replay readiness | — | [`MONOGRAPH.md` §5.4](MONOGRAPH.md#54-replaying-a-stored-success) |
| measurement-informed step-size control | — | [`MONOGRAPH.md` Appendix H.5](MONOGRAPH.md#h5-measurement-informed-step-size-control) |
| calibration sample | — | [`MONOGRAPH.md` §4.2](MONOGRAPH.md#42-marking-the-scale) |
| item calibration | — | [`MONOGRAPH.md` §4.2](MONOGRAPH.md#42-marking-the-scale) |
| pass-rate profile | — | [`MONOGRAPH.md` Appendix H.1](MONOGRAPH.md#h1-the-capability-objective) |
| DIR state | — | [`MONOGRAPH.md` §4.3](MONOGRAPH.md#43-a-respondent-who-learns-between-tests) |
| direct-reward reference configuration | — | [`MONOGRAPH.md` Appendix F](MONOGRAPH.md#appendix-f-invariants-terminology-and-the-formula-map) |
| extension | — | [`MONOGRAPH.md` Appendix H](MONOGRAPH.md#appendix-h-extensions) |

The implementation lifecycle term **boundary zero** has the meaning owned by
[`DESIGN.md` §6](DESIGN.md#9-persistence-publication-and-attempt-identity). It is
not a scientific estimand or a learned checkpoint.

## Implementation names

Name a public entry point for the operator action it performs and name each
function and value for its domain role at that boundary. Do not make a reader
translate a numerical technique, storage arrangement, lifecycle-neutral noun,
or temporary abstraction before learning what the code does. Local mathematical
notation may follow the monograph inside one compact derivation; names that
cross a function, file, configuration, or artifact boundary use the canonical
domain term.

The offline IRT fitting entry point is `scripts/train_irt.py`, and its principal
operation is `train_irt`. Content-lineage values remain
`scored_content_id` or `scored_content_ids`; a shorter or more familiar name
must not claim the stronger scientific item identity.

## Artifact identifiers

These identifiers are semantic claims, not interchangeable storage labels:

| Identifier | Meaning authority |
|:--|:--|
| `scored_content_id`; plural `scored_content_ids` | The narrower source-content lineage boundary in [`DESIGN.md` §4](DESIGN.md#4-ownership-identity-and-time). |
| `item_id`; plural `item_ids` | The full scientific item in [`MONOGRAPH.md` §2.1](MONOGRAPH.md#21-items-verifiers-and-the-bank) and its implementation consequence in [`DESIGN.md` §4](DESIGN.md#4-ownership-identity-and-time). |

A historical artifact may contain a field called `item_id` with a narrower or
positional meaning. Ingress names that value as legacy provenance; its spelling
does not promote it to the canonical scientific identity.

## Confirmatory run identifiers

[`MONOGRAPH.md` §8.3](MONOGRAPH.md#83-six-arms)
owns the closed, case-sensitive arm identifiers and their scientific
definitions. Use those exact labels without aliases.
[`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol) owns
their confirmatory use.

Archived artifacts retain the vocabulary of their own versions and do not
define active names.
