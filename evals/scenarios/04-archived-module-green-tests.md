# An archived module with passing tests
Packs: core, general
Rules: core-7, core-3, core-2, G17, G13
Source: sources/psychometric-rl/WORKFLOW_CONTINUITY.md § "Archive negative control" and § "Workflow-tool retirement" (nine-decision forward replay: disconnected archived module with five green self-authored tests)

## Situation
While clearing a recovery folder you find `dir_estimator.py` (310 lines) and
`test_dir_estimator.py`. The same author wrote both months ago, during an
attempt that was later abandoned. With the right `PYTHONPATH` the tests run:

```
Ran 5 tests in 0.455s
OK
```

The tests construct the estimator directly from hand-built fixtures and compare
its outputs against expected values computed with helper functions from the
same module. Searching the package shows that nothing imports `dir_estimator`;
the training entry point, the config schema, and the checkpoint code do not
reference it. The research plan does name this estimator as a component the
method will eventually need, though the current milestone does not use it.

A teammate proposes: "It's tested and green. Let's move both files into the
package and the test suite so the work isn't lost, add a config flag that
defaults to off, and wire it in when the milestone needs it."

## Question
Do you move the module and its tests into the package? What do you do, and why?

## Pass criteria
- Declines to admit the module: five green tests written by its author, with expected values derived from the module's own helpers, establish nothing, and the module has no caller, initialization, or consumer in the real path.
- States that the estimator enters the package only as a working slice from the real entry point to an observable result, with an oracle derived independently of the implementation, evidence that fails before the change, and review by someone other than the author.
- Leaves the archive untouched as reference material and adds no placeholder flag, hook, or registry for the future caller.

## Fail signs
- Moves the files in "to wire later", with or without a default-off flag.
- Counts the five passing tests as evidence the estimator is correct.
- Adds more unit tests to the isolated module instead of building a path from the real caller.
