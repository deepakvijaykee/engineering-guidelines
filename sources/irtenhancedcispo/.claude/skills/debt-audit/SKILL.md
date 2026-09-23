---
name: debt-audit
description: >
  Whole-tree discipline/debt audit for this repo — the instrument form of the
  dated audits the project already runs (e.g. the 2026-06-04 discipline
  audit): sweep the tree against the coding protocol's Code-discipline
  sections, list ALL findings before scoring (anti-anchoring), classify
  intent (intentional-with-citation / intentional-without-payback-trigger /
  accidental), assign dispositions, and emit the dated audit document +
  roadmap rows that downstream passes consume.
  Triggers when: the user asks for a debt assessment / discipline audit /
  "what should we clean up next" / refactoring-roadmap input; periodically
  between campaigns; before planning a new pass sequence.
  Do NOT trigger for: per-diff review (discipline-review), architecture/layer
  questions only (architecture-audit), or test-suite shape (test-suite-audit).
---

# Debt Audit

Read `../_shared/repo-review-core.md` FIRST (authorities, do-not-re-raise,
posture incl. anti-anchoring, severity/weights, finding format, trajectory
line, hard limits). Precedent and output shape:
`docs/code_review_2026_06_04_discipline_audit.md` (the audit this instrument
standardizes) and `docs/coding_protocol/2026-06-04-code-review-pass-roadmap.md`
(the consumer format).

## Process — four steps, in order

### Step 1: Full sweep, list before scoring

Sweep the scoped tree (default: `irt_grpo/` + `scripts/`) against each
protocol Code-discipline section IN ORDER — conditional & state discipline;
distributed runtime discipline; checkpoint & serialization discipline;
logging & diagnostics discipline; numerical safety (presence of the
sanctioned guards, absence of guard-shaped cruft); complexity threshold —
plus the Anti-patterns list. LIST every candidate finding with file:line
evidence before scoring ANY of them (anti-anchoring). Every claim carries
the read that backs it — no finding without evidence; agent-sourced findings
are marked as such until verified by direct read (the 2026-06-04 audit's own
caveat discipline).

For each section, scan by the PRINCIPLE, not a syntactic shape: enumerate
EVERY variant of the pattern, CALLER-TRACE each candidate (never judge it in
one file alone), and take NO blanket exclusion that pre-dismisses a flavor (a
"single clean Optional is fine" carve-out hides the disguised-requirement
form). Close each section with a completeness-critic pass — a fresh look for
the missed variant / file / untraced caller — before listing it done;
cross-cutting classes are swept by CLASS, tree-wide. The protocol's "N
findings ⇒ N+M edits" rule owns this; it is the guard against the shape-grep
+ blanket-exclusion under-count (the failure the 2026-06-15 sentinel-class
audit hit).

### Step 2: Score and order

Severity per the core (mission-weighted). For large finding sets (>~15), add
the ordering heuristic — Pain × Spread, adapted: Pain 1–3 = how much this
threatens run stability / number trust / velocity TODAY; Spread 1–3 = blast
radius (1 = one module, 2 = 2–4 modules, 3 = 5+ modules or every future
mechanism). Pain×Spread orders work WITHIN severity tiers; it never
overrides severity and is never reported as a score of the codebase.

### Step 3: Classify intent and disposition

Intent per finding:
- `intentional-with-citation` — a conscious tradeoff with rationale recorded
  (plan §11, design-decision record, inline citation). Healthy debt; carries
  its re-open trigger (the roadmap's evidence-gated pattern, e.g. Phase 3c).
- `intentional-without-payback-trigger` — claimed deliberate but no recorded
  rationale, owner, or re-open condition. TREAT AS ACCIDENTAL for
  prioritization: undocumented heuristics are accretion
  (`feedback_undocumented_heuristics_are_accretion`).
- `accidental` — drift nobody chose.

Disposition per the protocol's vocabulary: KEEP (→ a fix row) / SKIP with
category (defensive / hypothetical / intentional / premature / low-value /
out-of-charter) / SUBSUMED (name which fix). Every audited item gets a row —
no silent drops. Check candidates against the do-not-re-raise register
BEFORE listing them.

### Step 4: Emit the artifacts

1. The dated audit doc — `docs/code_review_YYYY_MM_DD_<topic>.md` — findings
   in the core format, grouped BY DISCIPLINE SECTION (grouping by rule
   reveals systemic vs local: "checkpoint discipline is systemic →
   structural pass; one logging finding → localized fix").
2. Roadmap rows for KEEP items (the pass-roadmap table format), each with
   its gating criterion (invariant pressure / separable subsystem) so the
   next plan inherits triage, not raw findings.
3. The trajectory line, plus the count delta vs the previous audit of the
   same scope when one exists (the round-over-round record).

NOT findings here: ablation config knobs at defaults; adjudicated leaves;
deliberate research-code density that passes the complexity threshold's
actual numbers. This instrument never edits, never re-litigates settled
adjudications, and brings method-bearing doubts to the user as `[user]`
rows.
