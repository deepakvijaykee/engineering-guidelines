---
name: verify-app
description: Generate and prove a project-local verification skill that launches the real application, drives key user journeys programmatically, captures durable proof artifacts, and cleans up safely. Use when a repository lacks a scripted end-to-end way to prove UI, CLI, service, or simulation behavior.
---

# Verify App

Inspired by ideas in `cursor/plugins` (MIT).

Create a project-local verification skill so any future agent—reading it cold, mid-task—can launch the real application, drive features the way a user does, capture durable proof, and clean up safely.

Store the generated skill in the repository's existing local skills directory if one is configured; otherwise use `.agents/skills/verify-<app>/` (and add a one-line pointer in `AGENTS.md` if the repository's coding harness does not auto-discover project-local skills).

## 1. Interview the repository first

Answer these from the codebase and ask the user only what cannot be observed:

- **Surface:** what a user actually touches (web UI, CLI/TUI, desktop app, API/service, simulation, or library). Pick the primary surface and note any others.
- **Run:** how the app starts locally (prefer documented scripts, Makefile targets, or README quickstarts), including ports, environment variables, migrations, seed data, and auth.
- **Drive:** how to interact programmatically—prefer existing repository harnesses (Playwright, Cypress, expect/PTY/tmux, HTTP/curl, CLI runners) before inventing a generic wrapper.
- **Observe:** what proof can be captured (screenshots, terminal transcripts, response bodies, logs, exit codes, files written, or database state).
- **Isolate:** whether two instances can run side by side using separate ports, data directories, or profiles. If not, make the generated skill refuse to drive a shared live instance.

If the checkout does not build or start as-is, fix or report that first—a skill built on a broken baseline teaches wrong steps. If a missing non-essential asset blocks startup, the skill may create it clearly marked as verification scaffolding and remove it in cleanup.

## 2. Generate `verify-<app>/SKILL.md`

Write valid YAML frontmatter (`name: verify-<app>` and a concise `description` naming the app, surface, and when to use it) and six concrete sections grounded in what you observed (no placeholders):

- **Launch:** exact command starting from an empty data directory (including migrations and seed data), plus how to tell the app is *usable*, not merely accepting connections. For short-lived CLIs or TUIs, build or install once and run each drive in an isolated PTY or `tmux` session.
- **Doctor:** one read-only check confirming the instance is healthy—serving the current build (not a stale process left on the port; verify both an addition and a removal when confirming a new build), port owned by this run, and auth valid.
- **Drive:** real selectors, commands, or routes from the repository, preferring stable handles (ARIA labels, data attributes, prompt strings, flags, route paths) over coordinates or fragile order.
- **Evidence:** what artifacts to capture and where they live. Exercise the real user path (not internal setters or test-only endpoints), capture both action and resulting state plus real side effects (files, rows, events), and mock only at existing external boundaries. For dry-run modes, verify by observation what they actually skip (network, files, git refs) instead of trusting the flag name.
- **Cleanup:** tear down only processes and scratch state started by this run (never kill by broad process name), and leave proof artifacts intact at their named location.
- **Helpers:** make any helper script shipped with the skill executable and show its exact invocation in `SKILL.md`.

## 3. Seed the feature map

Create `verify-<app>/features/README.md` indexing the top 3–5 user-facing features, plus one concise file per feature with four headings: `Sub-features`, `How to reach it`, `Driving it`, and `Gotchas`.

If seed data lacks a precondition a journey requires, let the journey fail and document the missing precondition under `Gotchas`—never weaken a journey to make it pass.

## 4. Prove the skill before handing it over

Execute the generated skill end to end once: launch, doctor, drive one mapped feature, capture proof, and clean up (also running cleanup after any failed attempt so no stray processes remain). Confirm the proof artifacts still exist after cleanup. A generated skill that has never run is a draft, not a deliverable.

If you proved it in a stand-in environment (such as a container or local stack) rather than the real target, list every setup step the stand-in satisfied that the target will not; those steps remain `NOT RUN` until verified on the real target.
