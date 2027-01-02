---
name: verify-app
description: "Create and prove a project-local verification skill that starts the real app, exercises key user workflows automatically, saves proof artifacts, and cleans up safely. Use when a repo lacks a scripted end-to-end check."
---

# Verify App

Create a project-local verification skill so any future agent—reading it cold—can start the real app, run key user workflows automatically, save proof, and clean up safely.

Put the generated skill in the repo's local skills directory if one exists; otherwise use `.agents/skills/verify-<app>/` (and add a one-line pointer in `AGENTS.md` if your tool does not auto-discover project-local skills).

## 1. Inspect the repository first

Find these facts in the codebase and ask the user only what cannot be observed:
- **User surface:** web UI, CLI or terminal UI, desktop app, HTTP API, simulation, or library. Pick the primary surface and note any others.
- **How to start it:** documented scripts, Makefile targets, or README quickstarts, including ports, environment variables, migrations, seed data, and auth.
- **How to automate it:** reuse existing project tools (Playwright, Cypress, PTY or `tmux`, `curl`, CLI runners) before inventing a wrapper.
- **Proof artifacts:** screenshots, terminal logs, response bodies, exit codes, output files, or database rows.
- **Isolation:** whether two instances can run side by side with separate ports and data folders. If not, make the skill refuse to run against a shared live instance.

If the repo does not build or start cleanly as-is, stop and report that baseline failure before writing the skill (ask before fixing an unrelated broken setup). If only a missing non-essential file blocks startup, create it clearly marked as temporary test setup and remove it during cleanup.

## 2. Write `verify-<app>/SKILL.md`

Include valid YAML frontmatter (`name: verify-<app>` and a clear `description`) and six concrete sections based on what you actually verified (zero placeholders):
- **Launch:** exact command from an empty data folder (migrations and seed data included), plus how to confirm the app is *usable*, not just listening on a port. For short-lived CLIs, build once and run each check in an isolated PTY or `tmux` session. When key workflows span distinct lifecycle phases (first-run onboarding, active mid-flight state, or crash recovery), provide optional cumulative disposable sandbox stages built through the app's real init or CLI paths where practical.
- **Health check:** one read-only check confirming the running instance serves the current build (not a stale server left on the port), owns its port, and passes auth.
- **Actions:** real selectors, commands, or routes from the repo, preferring stable handles (ARIA labels, data attributes, flags, route paths) over coordinates or fragile order.
- **Proof:** what to capture and where to save it. Exercise the real user path (never test-only hooks), capture both the action and its real side effects (files, rows, events), and mock only existing external boundaries.
- **Cleanup:** stop only processes and temp folders started by this run (never kill by broad process name), leaving proof artifacts intact.
- **Helper scripts:** make any shipped helper executable and show its exact command in `SKILL.md`.

## 3. Document key user workflows

List the top user workflows—how to reach them, run them, and any required preconditions. Keep them inline for small apps, or split into `features/` only when the app is large. If seed data lacks a precondition a workflow needs, let it fail and note the gap rather than weakening the check.

## 4. Prove the skill end to end

Run the generated skill once from scratch: launch, health check, run a documented workflow, save proof, and clean up (also verify cleanup after a failed run leaves no stray processes). Confirm proof artifacts still exist afterward. An unrun verification skill is a draft, not finished work.

If you ran it in a stand-in environment (like a container or local stack) rather than the real target, list every setup step the stand-in covered; those steps remain `NOT RUN` on the real target.

*(Inspired by ideas in `cursor/plugins`, MIT.)*
