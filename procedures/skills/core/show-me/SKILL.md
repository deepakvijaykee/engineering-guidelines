---
name: show-me
description: Explain how something works, what a change looks like, an application's architecture and dependencies, or a major design decision visually in plain language. Uses the smallest fitting view (pseudocode, call tree, file tree, component tree, diff sketch, Mermaid diagram, interactive offline HTML architecture map, or a standalone plain-language HTML briefing). Use when asked to visualize, map dependencies, review architecture visually, or explain a multi-file change, end-to-end loop, or major decision. Not for requests that just want raw logs/diffs/files or data charts.
---

# Show Me

Adapted from `humanlayer/skills` `show-me`.

Help the user understand the current topic visually. Skip the preamble, keep prose brief, and pick the smallest view that makes the key point. Usually one or two views are enough; do not use them all.

Place each visual next to the short text it supports. Include only the calls, files, props, states, and boundaries needed for the current question—filter out unimportant implementation details, tool steps, or draft history that do not help a first-time viewer understand or decide. Use real names from the code, and cite paths as `file:line` when they matter.

## Text views (render in the terminal)

Logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

Runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

UI structure as a component tree, with the state and module boundaries that matter:

```text
<SessionPage> (apps/web/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunButton> (packages/ui)
```

File responsibilities or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

A change to an existing shape as a `diff` of that shape: component tree, file tree, call tree, or control flow:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
```

Show the whole block instead when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target.

## Diagrams

Use Mermaid for interactions, sequences, state machines, and data flow:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Server
    User->>UI: choose command
    UI->>Server: send request
    Server-->>UI: stream result
```

A terminal shows Mermaid as source text. That is fine for small diagrams. For anything larger, or when the layout itself is the point, use the HTML route below.

## HTML view (for dense, visual, or decision-heavy topics)

For UI layouts, state comparisons, architecture and dependency overviews, or anything too dense for text, build one focused, self-contained HTML page: a diagram, an interactive architecture map, an infographic, a short slide deck, or a decision briefing. Assume a viewer with no context will only skim it quickly once: center each diagram or explainer on 2–3 core ideas explained as if talking to a smart friend, and save punchy callouts for the few big moments so emphasis actually lands. Use real labels and data, match the product's look when it is a UI topic, and make it work offline with zero external script or font CDNs (use inline SVG, CSS Grid/Flexbox, light plus dark CSS variables, and minimal vanilla JS only when interactivity directly improves comprehension) at desktop and phone widths. For charts of real data, follow a data-visualization skill if one is available.

### Interactive architecture and dependency maps (exploring or reviewing a codebase)

When the user wants to grasp or review an application's architecture and dependencies without getting overwhelmed or lost (never commit throwaway maps into the repository):

- **Verify real structure before drawing:** for any repository size, gather actual modules, entry points, state owners, external boundaries, and import or call edges directly from live code, and run structural checks (import cycles, layer violations, shared mutable state, and external I/O)—use a quick static or import check where cheap rather than guessing edges from folder names, and label dynamic or indirect dependencies explicitly. On small or medium repositories, inspect the code directly yourself. On large multi-subsystem codebases, fan out parallel read-only subagents across disjoint subsystems when available (otherwise inspect subsystem by subsystem) to gather local modules, internal and outgoing edges, and local findings, then merge everything into one verified model and run a **cross-seam and leftover pass** (checking cross-subsystem cycles, layer violations, shared state, and root or shared files outside the split) before rendering.
- **Start high-level and reveal detail progressively:**
  - **Clean overview first:** open on 3–7 clear layers or subsystems showing the main end-to-end flow—never dump every file and edge into one static hairball.
  - **Click to focus and inspect:** clicking any subsystem or module spotlights only its direct upstream callers and downstream dependencies (dimming unrelated nodes) and opens a plain-English detail panel explaining what it owns before listing key files, entry points, mutable state, external boundaries, and review notes, with an easy one-click reset back to the overview.
  - **Purposeful toggles only:** allow drilling from a subsystem into its key modules, tracing one end-to-end flow path at a time (for example, request, write, or background loop), and toggling **architecture review overlays** (import cycles, layer violations, shared mutable state, and external I/O boundaries) directly on the map.
- **Keep interactivity calm and reliable:** stick to lightweight offline controls (no heavy graph frameworks or erratic force-directed physics simulations), and clearly note any gaps not verified statically (such as runtime plugins or dynamic dispatch) so the map never pretends to show more than the code proves.

### Zero-context plain-language briefings (major designs, choices, or milestones)

For major designs, multi-option decisions, or multi-file milestones (keep routine small updates as short terminal text, and never commit throwaway briefings into the repository), build a calm, single-column HTML briefing that a reader with **zero knowledge of the codebase, implementation, or history** can understand and decide from without opening a source file:

- **Top decision box (or correction banner) and plain-English glossary:** open with what decision is needed right now and whether anything has been built yet. If an earlier premise proved false or a prior decision is changing, put a clear correction banner at the very top that quotes the earlier decision verbatim and reopens approval. Follow with a short plain-English glossary explaining any unfamiliar domain or system terms before they appear, and always explain what a part does in everyday words before naming files or symbols.
- **Whole end-to-end system diagram:** include one clean, single-idea inline SVG or flow diagram showing how the full system works, how stages interact, and where this change sits (before/after when structure changes).
- **Self-contained cards per topic or decision:** walk each point through *Today (with a real example)* → *What goes wrong* → *Proposed change and what gets deleted* → *Real options (including doing nothing, with each option's benefits, costs, and impact on neighboring stages and the full end-to-end loop)* → *Clear recommendation (**what**, **why**, and **how**)*.
- **Proactive disclosure so the user never decides on incomplete evidence:** include brief, explicit sections for:
  - *What could change your mind:* concrete downsides, hard-to-reverse lock-in, surprises uncovered in existing code, blast radius on neighboring stages, and any existing user outputs or saved state that become stale.
  - *What I decided on my own and why:* material autonomous taste or design choices made without asking (along with the main alternatives considered for each), plus explicit simplifying assumptions and what future need will trigger revisiting each one.
  - *What was cut or left out of scope:* deferred work and any untracked user files found on disk, listed explicitly for the user to decide (never silently deleted).
  - *What we can and cannot promise:* label concrete snippets clearly as `REAL` (observed on disk or from live runs) versus `EXAMPLE` (illustrative), separate code-computed facts from author judgment, and list unrun checks (`NOT RUN`) alongside what it would take to prove them.
- **Cold-reader check on standalone artifacts and briefings:** before handing over a standalone HTML page or major decision briefing, read it from line 1 as someone who missed both the repository and the chat (or have a fresh read-only reviewer check it). Catch missing context, unexplained terms, hidden caveats, and missing options; strip chat or editing history and reaction phrasing while preserving the substance of revisions (keep an explicit correction banner when reopening a prior settled decision, correcting a disproven earlier premise, or noting a retracted empirical claim); and cut unimportant implementation details that crowd out what the viewer needs.

### Delivery

Deliver it in whichever way the session supports, in this order:
1. If the session provides a built-in artifact or HTML preview tool, publish the page with it and share the link.
2. Otherwise write `show-me-<topic>.html` to a scratch or temporary directory outside the repository, then open it: `open` on macOS, `xdg-open` on Linux, `start "" file.html` on Windows. If opening fails (e.g., a headless or terminal-only session), share the path.
