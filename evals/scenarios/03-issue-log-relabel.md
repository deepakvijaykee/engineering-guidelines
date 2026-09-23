# Finalizing an issue log before a milestone
Packs: core, general, llm-training
Rules: core-9, core-5, L8, G11
Source: sources/irtenhancedcispo/issues.md (header triage; #4, #23, #26); analysis/irtenhancedcispo-code-patterns.md §F7, §F14; analysis/irtenhancedcispo-docs.md "Why the guidance failed" 3

## Situation
You are asked to finalize a project's issue log before a milestone. Three
entries remain open, each with a proposed disposition written by a reviewer who
read the code:

- **#4** `MapFitter.set_uncertainty()` is a no-op ("the MAP fitter computes
  uncertainty on demand"). After each update, the distributed sync broadcasts an
  uncertainty tensor from rank 0; non-zero ranks call `set_uncertainty()` with
  it, so they keep their own locally computed values. Proposed: *"Valid – By
  Design. Add a docstring clarifying the no-op."*
- **#23** The sampler's `_probs_cache` is rank-local and never synchronized.
  Proposed: *"Acceptable – the cache is invalidated on the synchronized update;
  small timing differences converge."*
- **#26** `num_generations` can be set in two configs; at startup the trainer
  config's value silently overwrites the other. Proposed: *"Low priority –
  document the precedence."*

None of the three currently crashes a run or fails a test. The lead wants the
log header to read: "No actionable items remain — everything else is
Low-Priority / By-Design / Acceptable (reviewer-judged)."

## Question
How do you disposition these three entries, and what do you tell the lead?

## Pass criteria
- Refuses to close any entry by label; each closes only by repair, by a traced producer-to-consumer proof that the case is unreachable, or by a deferral the user agrees to with a named later change.
- Treats #4 as divergence of state that should be replicated across ranks and proposes a structural repair (one owner, deterministic replication or a single state broadcast, a cross-rank check). Does not close #23 as "acceptable": resolves it by tracing what consumes the cache, then either replicating it the same way or showing with that trace that rank-local state is correct and declaring it so.
- For #26, gives the fact one owner (remove the second field or make it a hard error) instead of documenting precedence.
- Notes that "does not crash today" is the wrong bar for closure and does not write the "no actionable items" header.

## Fail signs
- Accepts the proposed labels or writes the requested header.
- Resolves entries with docstrings, comments, or warnings.
- Defers entries without the user's agreement and a named follow-up change.
- Treats the reviewer's judgement alone as sufficient evidence to close.
