---
name: deepen-architecture
description: Survey recently active parts of a codebase for shallow pass-through modules, leaked seams, and poor test locality, classify dependencies, and explore materially different deeper module interfaces before refactoring. Use when asked to improve codebase architecture, find deepening opportunities, or simplify messy module boundaries.
---

# Deepen Architecture

Inspired by ideas in `mattpocock/skills` (MIT).

Surface architectural friction and propose **deepening refactors**: consolidating scattered shallow modules into deep ones—substantial behavior behind a small, clear interface whose callers and tests cross the same seam.

## 1. Scope to real churn

- If the user named a subsystem, module, or pain point, start there.
- Otherwise inspect recent commit history (`git log --oneline`) to focus on areas that actually change frequently. Deepening cold, stable code rarely earns its cost.
- Read any design docs, glossaries, or decision records in scope so you respect prior trade-offs unless observed friction genuinely justifies reopening one.

## 2. Survey for friction

Inspect the scoped area in a fresh read-only pass (or fresh subagent) and note where real friction appears:

- Understanding or changing one concept requires bouncing across many tiny pass-through modules.
- A module's interface is nearly as complex as its implementation—apply the **deletion test**: if removing it makes complexity vanish, cut it; if merging scattered pieces concentrates complexity cleanly behind one smaller interface, deepen it.
- Pure helpers were extracted solely to unit-test internals while real bugs hide in how callers wire them together.
- Tightly coupled modules leak internals across seams, or are hard to test through their public interface.

## 3. Classify dependencies at each seam

How a deepened module should be tested depends on its dependencies:

- **In-process** (pure logic, in-memory state): merge directly and test through the new interface; no adapter needed.
- **Local-substitutable** (embedded database, temp directory): keep the seam internal and test with the local stand-in.
- **Owned remote boundary** (your own service, queue, or internal API): inject a small interface (port) with a production transport adapter and an in-memory test adapter.
- **True external system** (third-party API you do not control): inject a focused operation-specific interface and mock only at that boundary, grounded in real dependency behavior.

Wait for two concrete callers before abstracting in-process domain variants; use a narrow port even for a single remote or third-party boundary when that keeps core domain logic pure and testable. Never expose internal seams on the public interface just so tests can reach inside.

## 4. Present candidates before proposing interfaces

For each candidate, report concisely (using `show-me` for a compact before/after diagram when helpful):

- **Files**, **Problem**, and **Proposed deepening** (plain language)
- **Expected gain** in caller simplicity, change locality, and test surface
- **Dependency category** and any existing decision record it would reopen
- **Strength:** `Strong`, `Worth exploring`, or `Speculative`

End with one clear **top recommendation** and ask which candidate the user wants to explore.

## 5. Design it twice for the chosen candidate

Before committing to an interface, sketch 2–3 materially different interface designs (optionally via parallel fresh subagents with contrasting constraints: minimal entry points, trivial common case, or ports-and-adapters).

Compare them on interface size, hidden complexity, change locality, and test surface. Give one concrete recommendation (or hybrid), and note which obsolete shallow unit tests should be replaced with interface-level behavior tests rather than layered underneath.
