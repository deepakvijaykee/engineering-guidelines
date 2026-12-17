---
name: grill-design
description: Work through an unclear plan, feature, or new system design with the user in structured rounds until every open choice is settled, then capture a one-page design outline or hard-to-reverse decision record when warranted. Looks up code facts first instead of asking.
---

# Grill Design

Settle open design choices before writing code. Model choices as a tree where each settled answer unlocks the next round. Do not edit production code until the user confirms shared understanding.

## 1. Check the code and ask the right root question first

Never ask a factual question you can answer by reading the codebase, configs, tests, git history, or installed libraries. Inspect those first and bring only genuine *decisions* and unobservable constraints to the user.

Before proposing a fix or feature, check what broader problem this one request belongs to, where the system decides it today, and what old code a clean design lets you delete.

## 2. Work open choices in rounds

- **Ask only what is ready now:** group open decisions whose prerequisites are already settled, and defer choices that depend on an answer in the current round.
- **Highest impact first:** put decisions that reshape the most downstream work at the top.
- **Lead with a concrete recommendation:** present one numbered batch (`1`, `2`, ...). Once your code read gives you a clear view, propose one concrete option (so "yes" or "accept" confirms it) with a short reason and lettered alternatives (`A`, `B`, `C`) where real options exist.
- **Wait and respect pushback:** support short replies (`accept`, `3b`). Open the next round by confirming what is settled. If the user pushes back on item `N`, treat later items as unread and recalculate downstream choices instead of assuming silent approval.

## 3. Catch fuzzy terms and edge cases inline

- When a word is overloaded or conflicts with existing code or docs, call it out right away and pick one consistent name.
- Walk through realistic edge cases to settle which unsupported cases belong in explicit operating assumptions rather than extra code, and verify every assumption against live code.

## 4. Capture durable design docs only when earned

- **New system or major subsystem (`docs/design.md`):** keep one short, version-controlled page covering: *Goal and non-goals*, *Core data and state transitions*, *Module ownership and dependencies*, *External boundaries and failure modes*, and *One rejected competing design*. Have an independent reviewer check the revised design before coding—never build from an unreviewed chat sketch.
- **Hard-to-reverse decision record (`docs/decisions/NNN-<title>.md`):** follow the repo's policy if it has one; otherwise write a short record (Context, Options and choice, Assumptions, Impact) only when a choice is **hard to reverse** (persisted format, public API, core data model), **surprising without context**, and reflects a **real trade-off** with rejected alternatives.

## Stop condition

Stop when no open choices remain, every key fact is verified against the codebase, and the user confirms a brief summary of settled decisions, operating assumptions, names, and non-goals.

*(Inspired by ideas in `mattpocock/skills`, MIT.)*
