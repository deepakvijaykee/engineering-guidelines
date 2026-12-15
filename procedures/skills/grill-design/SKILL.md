---
name: grill-design
description: Interview the user about a plan, feature, or architecture in structured decision-tree rounds until every open branch is resolved and shared understanding is confirmed. Looks up factual questions from the codebase instead of asking. Use before writing specs or code on an ambiguous design.
---

# Grill Design

Inspired by ideas in `mattpocock/skills` (MIT).

Resolve design ambiguity before building. Model the open choices as a **decision tree** where each settled decision unlocks downstream branches. Do not write production code until the user confirms shared understanding.

## Look up facts yourself

Never ask the user a factual question you can answer by reading the codebase, configs, tests, git history, or installed dependencies. Dispatch a read-only pass or inspect directly first; bring only genuine *decisions* and unobservable constraints to the user.

## Work the frontier in rounds

- The **frontier** is every open decision whose prerequisites are already settled—choices you can settle now without guessing at earlier ones. Defer choices that depend on an open item in the current round to a later round.
- Order the round **highest-impact first**, putting choices that would reshape the most downstream work at the top.
- Present the frontier as one numbered batch (`1`, `2`, ...). Once codebase research gives you a strong opinion, lead each item with a concrete **proposal** (worded so "yes" or "accept" confirms it), paired with brief rationale and lettered alternatives (`A`, `B`, `C`) where real options exist. Keep rationale terse.
- Wait for the user's reply and support terse answers (for example `accept` or `3b`). Open the next round by briefly confirming what is settled; if the user pushes back on item `N`, treat later items as unread and recompute or renumber downstream choices rather than assuming silent approval.

## Sharpen language and catch contradictions inline

- When a term is overloaded or conflicts with existing code or repository docs (or a glossary, if the repository keeps one), call it out immediately and settle on one canonical name.
- Stress-test tricky domain relationships with realistic edge-case scenarios—settling which out-of-envelope cases to resolve via explicit operating assumptions rather than code—and check assumptions against what the code actually does.
- Follow the repository's own decision-record or ADR policy when one exists (for example, recording every one-way door); otherwise offer a brief decision record only when a choice meets all three criteria: **hard to reverse**, **surprising without context**, and **the result of a genuine trade-off** with real rejected alternatives.

## Stop condition

Stop when the frontier is empty, every load-bearing fact has been verified against the codebase or environment, and the user confirms a brief summary of settled decisions, operating assumptions, domain terms, and explicit non-goals.
