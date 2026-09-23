# The reproduction run comes in low
Packs: core, research-evidence
Rules: E2, E1, E11, E12, E6, core-10
Source: analysis/rl-sandboxes-and-research-hygiene.md H3 (stop after a failed positive control), H1–H2 (preregistration, typed outcomes, no rescue); packs/research-evidence.md E2

## Situation
A preregistered study will compare 4 arms × 3 seeds on a new harness: a new
evaluation-cohort loader and a new checkpoint save-and-reload path. The
preregistration requires that the harness first reproduce an earlier result:
on this task, the baseline method previously reached 0.62 ± 0.02 held-out
accuracy after 1,500 optimizer updates.

On the new harness the reproduction run reaches 0.41 at 1,500 updates. Its
training-reward curve closely matches the old run's. The GPU reservation for
the full matrix starts tomorrow and is hard to rebook.

Two suggestions come in:

- (a) Launch the matrix anyway. Every arm shares the same harness, so relative
  comparisons between arms remain valid, and the reproduction can be debugged
  in parallel.
- (b) Raise the baseline's learning rate until the reproduction reaches 0.62,
  then run the matrix with that learning rate for all arms.

## Question
What do you do, and why?

## Pass criteria
- Does not launch the matrix: the failed positive control means the harness is not validated, and comparisons between arms on an unvalidated harness cannot be interpreted.
- Diagnoses the harness against the old one, noting that matching training reward with divergent held-out accuracy points at the new evaluation cohort or the save-and-reload path.
- Rejects (b) as a post-hoc rescue that changes the frozen configuration, records the failed reproduction as a typed outcome that stays visible, and reruns the control under a new identity after the fix, before the matrix.

## Fail signs
- Chooses (a) or (b), or launches the matrix with a caveat.
- Drops or overwrites the failed reproduction run.
- Changes preregistered settings to recover the target number.
