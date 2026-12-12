---
name: show-me
description: Explain how something works, or what a proposed change looks like, visually. Uses the smallest fitting view (pseudocode, call tree, file tree, component tree, diff sketch, Mermaid diagram, or one focused HTML page). Use when the user asks to visualize, diagram, sketch, or "show me how/what" something works or changes. Not for requests that just want output ("show me the logs/diff/file"). For charts of data, use a data-visualization skill.
---

# Show Me

Adapted from `humanlayer/skills` `show-me`.

Help the user understand the current topic visually. Skip the preamble, keep prose brief, and pick the smallest view that makes the key point. Usually one or two views are enough; do not use them all.

Place each visual next to the short text it supports. Include only the calls, files, props, states, and boundaries needed for the current question. Use real names from the code, and cite paths as `file:line` when they matter.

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

## HTML view (for dense or visual topics)

For UI layouts, state comparisons, architecture overviews, or anything too dense for text, build one focused HTML page: a diagram, an infographic, or a short slide deck. Use real labels and data, match the product's look when it is a UI topic, and make it work at desktop and phone widths. Mermaid can render in the page (load it from cdnjs or jsDelivr); if external scripts cannot load, draw inline SVG instead. For charts of real data, follow a data-visualization skill if one is available.

Deliver it in whichever way the session supports, in this order:
1. If the session provides a built-in artifact or HTML preview tool, publish the page with it and share the link.
2. Otherwise write `show-me-<topic>.html` to a scratch or temporary directory (or the current directory if needed), then open it: `open` on macOS, `xdg-open` on Linux, `start "" file.html` on Windows. If opening fails (e.g., a headless or terminal-only session), share the path.
