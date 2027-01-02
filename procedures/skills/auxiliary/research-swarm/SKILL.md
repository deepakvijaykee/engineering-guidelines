---
name: research-swarm
description: "Fan out parallel read-only researchers across practice, literature, adjacent fields, or disjoint codebase areas when broad discovery could change your design or unblock a hard implementation seam, synthesize every full report, and settle top candidates on a real task."
---

# Research Swarm

Even when implementation must happen in sequence, discovery can happen in parallel. Use a read-only research swarm before locking a major design—or mid-build when a hard seam makes you wonder how practitioners, academics, or other subsystems have solved the underlying problem. Never use a large swarm of concurrent writers on coupled code; keep swarms read-only and settle winning ideas with a small prototype or contract-locked edits.

## 1. Frame from the raw problem, not your current solution

Start from the user's original words: what are they actually trying to accomplish, and what makes it hard? Do not bake your current architecture or guessed fix into the research question, or every worker will spend its effort optimizing your local minimum instead of finding approaches nobody knew to ask about.

## 2. Design an unbiased search space first

Ask of every planned query: *"Could the opposite answer have turned up in this search?"* Separate hard constraints from guesses, and enumerate the relevant space neutrally before diving into suspects:
- **External discovery:** divide *where* to look across practitioners, academic literature, postmortems, obscure working implementations, and adjacent fields that solve the same underlying problem under different names.
- **Large codebase sweeps:** partition cleanly across disjoint directories, modules, or subsystems without gaps.
- Leave explicit room for unexpected discoveries outside the initial split, and check dates on fast-moving models, libraries, and tools so stale posts do not anchor the team.

## 3. Sanity-check the first handoff, then fan out read-only

Launch fresh, un-forked read-only workers scaled to the number of distinct questions worth answering and available capacity—never spawn redundant copies or parent-thread forks that inherit your current framing. If your tool has no parallel subagents, run separate fresh read-only sessions for the distinct slices. Before launching a wide fan-out, verify the first handoff actually received the full raw context and can reach primary sources (broken access, truncated handoffs, or exhausted quotas can silently ruin the whole swarm).

Give every researcher:
- **verbatim user messages and corrections** (or raw thread pointers where your tool supports them) alongside raw paths to primary files (never paraphrased intent or derived steering summaries), plus who covers adjacent slices;
- its own open question and why it matters to the overall decision;
- strictly **read-only** boundaries (leave edits and further delegation to the caller).

Each researcher applies deep primary-source standards independently: go past search snippets to original papers, source code, commit patches, or postmortems, and report **what transfers here, what breaks here, and the primary evidence**.

## 4. Judge depth, not speed, and steer effort dynamically

Check what each worker actually searched and read, and push back if its queries were biased or it skipped primary sources—regardless of how quickly or slowly it returned. Scope local file searches to relevant directories so scans do not hang; cancel stalled workers and reassign uncovered gaps. Reallocate effort toward promising leads that could still change the decision instead of mechanically grinding settled branches. Clean up temporary scratch files and skip noisy progress ticks or completion counters in chat, reporting only synthesized findings and any uncovered gaps.

## 5. Synthesize every full report, then settle on reality

Have one strong model read **every** researcher's full report alongside the original user sources—pre-filtering reports hides the single contrary finding that can overturn a design. Preserve dissent, note what becomes possible when combining findings across fields, and name the exact remaining uncertainty that could flip the choice.

When competing approaches remain after synthesis, settle the top 1–3 candidates against today's baseline on the **same real task** using the smallest prototype or experiment (run competing prototypes in isolated throwaway copies, keep only the winner backed by real measurements, and delete the losers—never merge competing spikes together). If measurements contradict the synthesis, feed the real numbers back and revise within agreed scope.

*(Inspired by ideas in `joshp123/jjpstack`, MIT.)*
