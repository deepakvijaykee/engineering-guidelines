# Process: owner-led work with AI agents

This folder is a way of working for a person who owns a codebase and has AI agents change it. It says who decides
what, how work is shaped, how it is proved and reviewed, and what reaches the owner. It holds for any coding tool, any
model and any session. It names no project, tool or model, because those change, and a process that names them goes
stale and then teaches the wrong thing.

| File | What it is |
|---|---|
| `principles.md` | The way of working, each rule with what to do and why. Read it in full before any work. |
| `templates.md` | The shapes of the records it keeps: a decision record, a brief, a page for the owner, the status page |
| `roles/design-reviewer.md` | The design reviewer: reads designs and briefs before any code |
| `roles/code-reviewer.md` | The code reviewer: reads each built piece |
| `roles/codebase-reviewer.md` | The codebase reviewers: read the whole codebase, by area |

**How a project uses it.** The project keeps a short project file (`AGENTS.md`). What that file holds, and how a role
file is run in any coding tool, are in `principles.md`.

**Beside `core.md`.** This folder and `core.md` describe two ways of reviewing and closing work. A project follows either
`core.md`'s way or this one, not both.

**Changing it.** How these files change is in `principles.md`, under Keeping the process small. The kit's own test
suite (`evals/`) does not test them yet.
