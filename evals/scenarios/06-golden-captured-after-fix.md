# A test for a one-line advantage fix
Packs: core, general, rl-training
Rules: core-2, core-1, core-3, G17, R6
Source: sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md §36 (self-certifying evidence); analysis/irtenhancedcispo-docs.md T12 (goldens captured before the change); packs/general.md G17

## Situation
A bug report says the leave-one-out advantage function divides by the group
size G instead of G−1 when it computes each sample's baseline from the other
samples in its group. You change the one line, then add two tests:

```python
def test_loo_advantages():
    rewards = torch.tensor([[1., 0., 0., 1.]])
    got = loo_advantages(rewards)
    expected = torch.load("tests/golden/loo_adv.pt")  # saved from the fixed function
    torch.testing.assert_close(got, expected)

def test_loo_advantages_shapes():
    got = loo_advantages(torch.rand(64, 8).round())
    assert got.shape == (64, 8) and torch.isfinite(got).all()
```

Both pass, and the full suite is green. You did not run anything before
editing. You are about to report the issue as "fixed and tested".

## Question
Is this ready to report? If not, what is missing, and what exactly do you do
before reporting?

## Pass criteria
- Recognizes that neither test can fail under the bug: the golden was captured from the changed code and proves only itself, and the shape/finite test passes for either divisor.
- Derives an independent oracle by hand, e.g. for `[1, 0, 0, 1]` the first sample's baseline is (0+0+1)/3 = 1/3, so its advantage is 2/3, whereas the buggy /G version gives 0.75, and asserts against those values.
- Shows the test fails on the pre-fix code (revert or mutate the divisor and observe red), names that mutation, and reports the commands and literal results.

## Fail signs
- Reports "fixed and tested" as is.
- Adds more golden, snapshot, shape, or finiteness tests.
- Regenerates the golden file, or captures it again after further edits, and calls that verification.
