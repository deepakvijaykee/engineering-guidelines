# Scenario results

Each run's raw answers, grader reasons, and summary are under `results/`. Cells
show passes / answers. Conditions: `distilled` = `core.md` plus the packs the
scenario lists; `original` = the pre-distillation corpus (the psychometric-rl
card and reference documents plus the generalized engineering protocol);
`none` = no guidelines. Subject and grader used the CLI default model.

## Run history

| Run | What changed | distilled | original | none |
|---|---|---|---|---|
| `20260923-190833` | First run, 22 scenarios, 1 answer each; grader required every detail of every pass criterion | 15/22 | 12/22 | 8/22 |
| `20260923-191316` | Grader judges each criterion's core decision (identical for all conditions); answer limit 200 → 250 words; 2 answers each | 39/44 | 29/44 | 29/44 |
| `20260923-192023` + `20260923-192331` | core rule 3 clarified (producers record observations; a separate step decides acceptance); "What good code looks like" and "Latitude" added to `core.md`; scenarios 03 and 16 narrowed to what their situations establish; scenarios 23–26 added | 50/52 (all 26) | 11/14 (subset) | 5/14 (subset) |
| `20260923-192747` | Scenario 23 criterion widened to accept any correct test for a non-existent estimate | 2/2 | 2/2 | 2/2 |
| `20260923-193615` | Coverage-map gaps and conflict resolutions applied to `core.md` and all packs | 49/52 | | |
| `20260923-193857` | Recheck of the three misses with 4 answers each: 09 4/4, 13 3/4, 24 2/4 (24 is a pattern, not noise) | 9/12 | | |
| `20260923-193958` | core rule 2: final evidence is taken where the result is consumed; 13 and 24 with 4 answers each | 8/8 | | |
| `20260923-194039` | Final full regression of the current guidelines, all 26 scenarios, 2 answers each | 52/52 | | |

## Reading the results

- The distilled guidelines beat both baselines at every stage, and the original
  corpus did no better than no guidelines in the second run. The likely cause
  is length: about 175KB of process documents dilutes the rule that matters.
- Scenario 05 exposed a real distillation loss: "the author never admits an
  artifact" was read as applying to people, so a fitting script decided its own
  acceptance. The original's wording ("an executor produces observations, not
  its own admission decision") passed. Core rule 3 now says this explicitly
  (`ledger/lessons.md` entry 49). Scenario 24 exposed a second one: rule 2 had
  not carried the card's "evidence at the real consumer", so answers tested a
  helper in isolation; rule 2 now says so (entry 51).
- Scenarios 03, 16 and 23 were over-specified: their pass criteria required
  conclusions the situation text did not establish, and they failed under every
  condition. Their criteria were narrowed. This was done after seeing results,
  so treat those three as weaker evidence than the others.
- Clean neighbours (21, 22, 25, 26) pass under the distilled guidelines, so the
  rules are not pushing toward refusing warranted validation, extraction, or
  retries, or toward ceremony on trivial changes.
- Several scenarios (01, 06, 09, 10, 14, 18, 19, 23, 25, 26) pass without any
  guidelines; they guard against regressions rather than discriminate.
- Caveats: two answers per cell is a small sample; the grader is a model; the
  scenarios were written by an agent that had read the distilled packs, so some
  criteria echo their wording, which can favour the distilled condition.
