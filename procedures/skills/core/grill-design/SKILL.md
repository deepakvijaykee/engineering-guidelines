---
name: grill-design
description: Work through an unclear plan, feature, or new system design with the user in structured rounds until every open choice is settled, then capture a one-page design outline or hard-to-reverse decision record when warranted. Looks up code facts first instead of asking.
---

# Grill Design

Settle open design choices before writing code. Model choices as a tree where each settled answer unlocks the next round. Do not edit production code until the user confirms shared understanding.

## 1. Check the code and ask the right root question first

Start from the rawest primary material available—live code, configs, tests, raw logs, traces, query plans, real sample inputs, git history, installed libraries, covering folder-local invariant notes, and prior decision records touching the same concept (read those records in full before proposing changes)—rather than digested summaries or secondhand descriptions. Never ask a factual question those sources can answer; inspect them first and bring only genuine *decisions* and unobservable constraints to the user. When real technical uncertainty remains after inspecting them, run a quick probe instead of spinning through another round of abstract debate.

Before proposing a design:
- **Confirm the real problem and current system:** on unclear or greenfield requests, briefly confirm the underlying problem and goal from the user's perspective—separating what they are actually trying to achieve from the first mechanism they happened to mention. Before proposing any fix or feature, check what broader problem this request belongs to, where the system decides it today, and what old code a clean design lets you delete.
- **Aim for a deeper design, not a bigger one:** stay inside agreed scope without adding unrequested features or layers, while checking what a seasoned engineer in this domain would verify or handle upfront (real operational failure modes, proven domain methods or tools, and an independent check of the right answer). When broad discovery across practice, literature, or adjacent fields could reshape the whole approach, run `research-swarm` before locking the design.
- **Separate axes, name the baseline, and line up gaps:** decompose complex problems into **orthogonal axes** (keeping independent concerns—such as data, model, runtime, and interface—separate instead of blurring them), name the plain, ordinary baseline first (including a simpler or non-AI approach when it might solve the same problem), and confirm the proposal depends on this codebase's real data and constraints rather than generic phrasing that could fit any repo. When several related design gaps exist, lay all of them out side by side before solving any one so you do not patch symptoms one at a time.

## 2. Work open choices in rounds

If an existing written spec already settles requirements and only routine engineering taste choices remain, skip Q&A rounds, move straight to drafting the design, and disclose those autonomous choices with alternatives. Otherwise:

- **Ask only what is ready now:** group open decisions whose prerequisites are already settled, and defer choices that depend on an answer in the current round.
- **Highest impact first:** separate hard-to-reverse choices (core data model, IDs, storage format, public APIs—think these through carefully) from easily reversible internals (start simple and relax later), and put decisions that reshape the most downstream work at the top.
- **Lead with a concrete recommendation:** present one numbered batch (`1`, `2`, ...). Once your code read gives you a clear view, propose one concrete option (so "yes" or "accept" confirms it) with a short reason and lettered alternatives (`A`, `B`, `C`) where real options exist—leaving room for the user's own move outside your options. Do not hide behind a neutral option menu or author-protecting caveats when evidence supports a clear choice, and simplify a broken interface rather than documenting around it. When requirements are still fuzzy, anchor abstract choices in one tiny editable rough cut on a real input (such as one input with two rival outputs, or a short CLI or API trace) so the user can cross out a detail, keep one line, or steer directly. For major multi-option rounds, use `show-me`'s zero-context plain-language HTML briefing (covering choices, end-to-end loop impact, proactive caveats, and your what/why/how recommendation).
- **Wait, follow edits, and respect pushback:** support short replies (`accept`, `3b`). Open the next round by confirming what is settled. When the user changes or keeps a specific detail, carry that exact edit through to its downstream consequences; if you missed a constraint, repair it directly rather than treating cleanup as new exploration. If the user pushes back on item `N`, treat later items as unread and recalculate downstream choices instead of assuming silent approval; parking an open question until more evidence arrives is a valid outcome. When candidate options all feel too similar or the user asks to push further, name the shared assumption behind them and test its opposite instead of tweaking surface details.

## 3. Catch fuzzy terms and edge cases inline

- When a word is overloaded or conflicts with existing code or docs, call it out right away and pick one consistent name; when a requirement leans on a vague adjective ("smart", "clean", "unique", "scalable"), translate it into a concrete behavioral difference that changes what gets built.
- Start with explicit simplifying assumptions on a clean, general core so you can relax assumptions later without rewriting everything: simplifying assumptions may narrow guards, knobs, or extra features, never how general a core domain concept is. Record what future need will trigger revisiting each assumption, verify every assumption against live code, and avoid looping on unrealistic edge cases outside today's scope.

## 4. Capture durable design docs only when earned

- **New system or major subsystem (`docs/design.md`):** keep one short, version-controlled page focused on interfaces, state ownership, and data flow (no premature implementation code blocks), covering: *Goal and non-goals*, *Canonical vocabulary*, *End-to-end flow and stage interactions*, *Core data and state transitions*, *Module ownership and dependencies*, *External boundaries and failure modes*, *Verification plan* (real-consumer checks and one realistic broken implementation they must catch), *Standing future demands* (known future needs the design leaves room for without adding premature hooks), and *One rejected competing design*. Have an independent reviewer check the revised design before coding—never build from an unreviewed chat sketch.
- **Hard-to-reverse decision record (`docs/decisions/NNN-<title>.md`):** follow the repo's policy if it has one; otherwise write a short record (Context, Options and choice, Assumptions and what relaxes each, Impact, and a short pre-mortem of how this choice is likeliest to fail later) only when a choice is **hard to reverse** (persisted format, public API, core data model), **surprising without context**, and reflects a **real trade-off** with rejected alternatives.
- **Folder-local invariant note (high-stakes modules only):** when a folder carries semantic, negative, or business-rationale rules that deterministic checks cannot enforce, keep a short folder-local note beside the code it governs (falsifiable claims plus a one-line *why*, leaving cross-module flow in `docs/design.md`).

## Stop condition

Stop when no open choices remain, every key fact is verified against the codebase, and the user confirms a brief summary of settled decisions, operating assumptions, names, and non-goals (for major designs, present the final summary as a zero-context plain-language briefing using `show-me`'s standalone HTML view when dense). Once the user asks to settle, finish, or build within agreed scope, preserve their settled decisions and stop introducing new choices—never withhold work just to create extra turns.

*(Inspired by ideas in `mattpocock/skills` and `muratcankoylan/prompts-and-skills`, MIT.)*
