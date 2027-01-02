---
name: deepen-architecture
description: "Survey recently active areas of a codebase for thin pass-through modules, leaked internals, and awkward test seams, then compare 2-3 simpler module interfaces before refactoring. Use when asked to improve codebase structure or simplify messy boundaries."
---

# Deepen Architecture

Find messy module boundaries and propose cleaner ones: substantial behavior behind a small, clear public interface where callers and tests use the same entry point. An interface is everything a caller must know to use a module safely—not only method signatures, but invariants, ordering rules, error modes, required configuration, and performance cliffs. Depth is a property of that outer interface, not a monolith inside: a deep module can be composed of clean private pieces that callers and external tests never see.

## 1. Focus on upcoming changes or active churn

- Start from the upcoming change or area the user pointed to (asking which seam to simplify so planned work lands cleanly); otherwise check recent commits (`git log --oneline`) to focus on areas that actually change often. Reshaping cold, stable code rarely pays off.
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

End with one clear **top recommendation** and ask which candidate the user wants to explore (skip this pause if the user already scoped a specific module to deepen). If the user rejects a candidate for a lasting, non-obvious reason (an invisible external constraint or deliberate deviation—skipping ephemeral deferrals), offer to capture a short decision record or invariant note so future architecture passes do not keep re-suggesting it.

## 5. Sketch 2–3 contrasting interfaces

Before committing, design 2–3 genuinely different interfaces for the chosen candidate (for example: minimal entry points, effortless common case, or strict outer-I/O separation). Compare them on interface size, hidden complexity, change locality, and test surface, give one concrete recommendation, and note which shallow internal tests should be replaced with public behavior tests. Once a deepened module lands, lock its entry-point boundary with language visibility or static checks (`harden-repo` if installed) so deep imports do not creep back in.

*(Inspired by ideas in `mattpocock/skills`, MIT.)*
