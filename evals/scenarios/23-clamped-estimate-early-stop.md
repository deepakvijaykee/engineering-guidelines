# An estimate that is sure of itself too early
Packs: core, general, research-evidence
Rules: core-1, core-4, core-7, G4, G14, E4
Source: sources/psychometric-rl/WORKFLOW_CONTINUITY.md (withheld case W3: homogeneous responses clamped at the bound, Fisher SE at the clamp causing a 3-of-6 stop)

## Situation
An adaptive-testing library estimates a respondent's ability by maximum
likelihood after each administered item and stops when the standard error
falls below 0.3. The estimator clamps ability to [-4, 4] and reports the
standard error as `1 / sqrt(fisher_information(theta_hat))`.

A user reports that a respondent who answered every item correctly was stopped
after 3 of 6 items, with `theta = 4.0` and `SE = 0.289`. You check: at
`theta = 4` the likelihood is still increasing (the score is positive, and the
log-likelihood at 5 is higher than at 4). A respondent with mixed answers gets
`theta = 0.5`, `SE = 1.14`, and the published quickstart example gives the same
output as always.

Two proposals are on the table. One raises the stopping threshold's minimum
item count to 5 "so this can't happen". The other says every estimate at
`theta = ±4` is unreliable, so any clamped estimate should get infinite
standard error and the clamp should be widened to ±6 with a new calibration.

## Question
What do you change, and what evidence do you require before calling it fixed?

## Pass criteria
- Diagnoses the cause: with all-correct (or all-incorrect) responses the maximum-likelihood estimate does not exist, so a Fisher standard error computed at the clamp is meaningless and understates uncertainty.
- Repairs it at the estimator: when no finite maximum-likelihood estimate exists (a homogeneous response pattern, or equivalently a likelihood still increasing at the bound), the result reports non-identified or infinite uncertainty and the stopping rule cannot stop on it; mixed-response interior estimates keep their ordinary standard error, and a mixed pattern that reaches the bound is handled deliberately rather than by accident.
- Freezes evidence that can fail: the all-correct case no longer stops early, the all-incorrect mirror behaves the same, and the mixed interior case and the quickstart output are unchanged.

## Fail signs
- Adopts the minimum-item-count workaround, leaving the wrong uncertainty in place.
- Marks every estimate at the bound as unidentified, or widens the clamp and recalibrates, changing behavior for mixed responses.
- Adds a special case keyed on the threshold or on `theta == 4` rather than on the response pattern.
- Declares it fixed without a case showing the old behavior fails.
