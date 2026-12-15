# Process: owner-led work with AI agents

This folder adds an optional **structured multi-role workflow** on top of
`core.md` and `packs/` for an owner who directs AI agents across a larger or
longer-lived codebase. It defines who decides what, how milestones and slices
are shaped, how work is verified and reviewed, and what reaches the owner.

It holds for any coding agent (Codex, Claude Code, Pi, OpenCode, Antigravity
CLI, Cursor, or any fresh session) and any strong model. It names no project,
tool, or model.

| File | What it is |
|---|---|
| `principles.md` | The owner-led operating model: roles, lifecycle, review standards, and owner communication. |
| `templates.md` | Concise record shapes: standing design, decision record, slice brief, owner update, and status note. |
| `roles/design-reviewer.md` | Reviews milestone designs, one-way-door decisions, and slice briefs before coding. |
| `roles/code-reviewer.md` | Reviews each completed slice against its brief, design, `core.md`, `packs/general.md`, and any loaded domain packs. |
| `roles/codebase-reviewer.md` | Reviews whole codebase areas to catch cross-module drift and accumulation. |

## How it works with `core.md` and `packs/`

`core.md` and `packs/general.md` (plus any specialized packs when relevant:
`packs/llm-training.md`, `packs/rl-training.md`, `packs/research-evidence.md`)
own the engineering and correctness rules.
This folder does not replace or restate them; it replaces the standalone
`swengstack`, `engineer-closed-loop-changes`, `orchestrate-closed-loop-work`,
and `independent-reviewer` loop while the remaining specialized design,
debugging, verification, impact/adversarial, performance, and hardening skills
complement both workflows. It adds role separation and milestone management on
top with three deliberate workflow choices:

1. **Role split scaled to risk:** the orchestrator designs, plans, verifies,
   and decides, while separate implementers write code and fresh reviewers judge
   it—with an explicit fast path for small, bounded, reversible fixes so routine
   work stays brisk while load-bearing milestones stay protected against decay.
2. **Convergence on minor readability polish:** structural flaws and behavioral
   defects (including factually misleading names) close only by repair
   (`core.md` Rule 9). Minor line-level polish in correct code (stylistic
   naming, dense-but-true prose, local tidy-ups) is folded into an
   already-needed repair round (or applied directly for wording-only doc edits)
   and otherwise dropped—never spinning another review round or modifying
   reviewed product code after `accept` without re-review.
3. **Durable architecture vs. local working scratch:** standing design documents
   and one-way-door decision records live in version-controlled project docs
   (for example `docs/`), while ephemeral session records (slice briefs and an
   optional compact owner status note) live in a local, untracked working
   folder named in `AGENTS.md`.

## Adopting it

Run `./install.sh project --process <repo-dir> [packs...]` to generate an
`AGENTS.md` (plus a thin `CLAUDE.md` pointer) wired to `core.md`, your
chosen packs, and `process/principles.md`. To run a reviewer role in any coding
agent, launch a fresh subagent or fresh session with the matching file in
`process/roles/` and the review request.

## Changing it

Follow `principles.md` under *What reaches the owner, records, and safety*.
Make changes to shared process rules in the source guidelines repository rather
than editing a copied `.guidelines/` directory directly.
