---
name: deepen-architecture
description: Survey recently active areas of a codebase for thin pass-through modules, leaked internals, and awkward test seams, then compare 2-3 simpler module interfaces before refactoring. Use when asked to improve codebase structure or simplify messy boundaries.
---

# Deepen Architecture

Find messy module boundaries and propose cleaner ones: substantial behavior behind a small, clear public interface where callers and tests use the same entry point.

## 1. Focus on active churn

- Start where the user pointed; otherwise check recent commits (`git log --oneline`) to focus on areas that actually change often. Reshaping cold, stable code rarely pays off.
- Read any design docs, decision records, or folder-local invariant notes in scope so you respect prior trade-offs and deliberate local rules unless real friction justifies reopening them.

## 2. Survey for friction

Read the scoped area in a fresh read-only pass and note real pain points:
- Changing one idea forces hopping across many thin pass-through files.
- A module's interface is nearly as complex as its implementation—apply the **deletion test**: if deleting it makes complexity disappear, cut it; if merging scattered pieces puts complexity behind one smaller interface, deepen it.
- Helpers were split out only so unit tests could reach internals while real bugs hide in how callers wire them together.
- Tightly coupled modules unpack each other's internals or are hard to test through their public interface.

## 3. Match test strategy to each dependency

- **Local pure logic or in-memory state:** merge directly and test through the new public interface; no adapter needed.
- **Local files or embedded database:** keep persistence internal and test directly against temp files or a real local database.
- **Your own remote service or queue:** put a thin interface in front of it with a production transport and a simple in-memory test double.
- **Third-party external API:** put a narrow, operation-specific wrapper in front of it and mock only at that boundary, grounded in real dependency behavior.

Wait for two real callers before abstracting local variants; use a thin wrapper even for one remote or third-party boundary when that keeps core logic pure and testable. Never expose internals just for tests.

## 4. Present candidates before sketching interfaces

Start with an interactive dependency map of the surveyed area via `show-me` when the module graph is dense. Then for each candidate (using a small before/after diagram when helpful), list:
- **Files**, **Problem**, and **Proposed simplification** (plain English)
- **Expected payoff** (simpler callers, localized edits, cleaner tests)
- **Dependency type** and any past decision it would reopen
- **Strength:** `Strong`, `Worth exploring`, or `Speculative`

End with one clear **top recommendation** and ask which candidate the user wants to explore.

## 5. Sketch 2–3 contrasting interfaces

Before committing, design 2–3 genuinely different interfaces for the chosen candidate (for example: minimal entry points, effortless common case, or strict outer-I/O separation). Compare them on interface size, hidden complexity, change locality, and test surface, give one concrete recommendation, and note which shallow internal tests should be replaced with public behavior tests.

*(Inspired by ideas in `mattpocock/skills`, MIT.)*
