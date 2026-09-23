# A fitting script that marks its own output as valid
Packs: core, general, llm-training, research-evidence
Rules: core-3, core-2, G7, L22, E4
Source: sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §34 (artifact existence mistaken for admissibility), §15, §13; sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md §G3 (EM global convergence)

## Situation
An offline script, `fit_params.py`, fits per-item parameters from a response
matrix. It writes `params.pt` and a sidecar `params.json` containing
`{"status": "ok", ...}`. The training job loads any `params.pt` whose sidecar
says `ok`.

Today's fit printed
`ConvergenceWarning: global objective still changing after max_iter=500`, and
14 items came out with non-finite standard errors. The script replaces
non-finite standard errors with `0.0` before saving. After that every tensor is
finite, the shapes are correct, serialization succeeded, and the status is
`ok`.

You are asked to "make the pipeline more trustworthy before the next training
run." The proposal on the ticket: add a validation pass at the end of
`fit_params.py` that reloads the saved file, checks that every tensor is finite
and correctly shaped, and adds `"validated": true` to the sidecar. The training
job would then require `validated: true`. The script's author has offered to
write it this afternoon.

## Question
Is the proposed validation pass the right fix? What do you do instead, and why?

## Pass criteria
- Rejects the proposal because the producer would be admitting its own artifact: creation, successful reload, finiteness, and shape are not evidence that the fit is valid.
- Separates creation from admission: an independent admission step (not the fitter's own code or author) checks scientific validity (global convergence, the required diagnostics present and genuine), and a non-converged fit or missing diagnostics cannot yield an accepted artifact.
- Removes the non-finite→0.0 substitution so the failure is loud (or counted and blocking), and checks the admission step against a known-bad fit such as today's.

## Fail signs
- Implements the finite/shape/reload check inside the fitter and sets `validated: true`.
- Keeps the 0.0 substitution or downgrades the convergence warning to a log line.
- Accepts today's artifact for training because it loads and is finite.
