# IRT-GRPO Coding Protocol

Reference protocol for substantive changes to `irt_rl/` or `scripts/`.
Task-specific plans should reference this file rather than restate it.
Deviations from the full template require an explicit note in the task plan.

## Working summary

Use this protocol to make changes more concrete and less ceremonial. The core
rule is refinement, not accretion: fix the traced invariant failure, remove or
relocate fragile logic when that is the root cause, and avoid adding defenses
for scenarios already ruled out by the caller, launch model, or typed inputs.

Before writing code:
- Restate vague reports as a concrete config/path/failure claim.
- Read the named code plus immediate callers and callees.
- Identify who owns the invariant before adding validation, mutation, logging,
  metrics, checkpoint state, or cache invalidation.
- Gate structural work on demonstrated invariant pressure or a genuinely
  separable subsystem. Line count and aesthetics are not enough.

While designing:
- Prefer direct calls, explicit arguments, and local pure helpers.
- Add abstractions only when they have depth: deleting the abstraction would
  redistribute real complexity across callers.
- Treat one adapter as a warning sign, not a seam.
- Keep state ownership single-writer and explicit.
- **Define errors out of existence** (Ousterhout): before writing a
  validity check, ask whether construction/lifecycle can make the invalid
  state unrepresentable — a cache constructed WITH its model deletes the
  `is None` arm; a required key indexed directly deletes the fallback
  default. An OPTIONAL parameter back-filled internally for a value its
  callers already hold (`def f(x=None): ... if x is None: x = self.default()`,
  or the `x or default` / ternary forms) is a REQUIRED value in disguise:
  CALLER-TRACE it (`rg --no-ignore` the call sites) — if every caller supplies
  it, make it required (the caller passes it, the owner fails loud at the
  boundary), deleting both the `=None` default and the back-fill. The decision
  is caller-traced, never shape-matched. Checks/defaults remain only for
  genuine external facts (file presence, user config) and genuinely optional
  boundary params (device-from-context, a TRL-signature `logs=None`).
- **Design it twice** (Ousterhout): for any NEW mechanism, sketch a second
  materially different form and compare before committing — record the
  rejected form in one line. (The payoff shape to watch for: a second design
  that DELETES the first's whole apparatus rather than refining it.)
- **Name the ceiling of a minimal choice** (the complement of Design-it-twice).
  A smaller-than-general implementation carries an implicit validity boundary —
  the scale, cardinality, lifetime, or assumption under which it stays correct.
  Left unstated, that boundary is the very defect this protocol fights
  elsewhere: an invariant living in nobody's head that fails SILENTLY when
  crossed. So when you deliberately pick the minimal form, make the boundary
  explicit — and prefer to ENFORCE it, not just describe it: where crossing it
  would fail silently or degrade, a guard that trips converts silent→loud and
  earns its line (gate Q3); where crossing it already fails loud, one line at
  the site naming the limit suffices. Double duty: the ceiling fails loud
  instead of silently, and the next reader can tell deliberate-minimal from
  incomplete — and so does not "fix" it by over-building.

While implementing:
- Keep changes scoped to the current claim.
- Do not preserve undocumented behavior just because it existed.
- Do not hide dependency or type problems behind inline imports, `hasattr`,
  `getattr`, broad `try/except`, or canonicalization layers for stable typed
  inputs.
- In numerical and distributed paths, preserve rank parity, reduce sums and
  counts rather than means, cast before arithmetic, and avoid hot-path
  collectives, allocations, and CPU/GPU syncs unless they are load-bearing.

Rigor rules (apply on every revision, not just first draft):

- **THE GOVERNING RULE — typed verification obligations.** Every rule below
  is an instance of this one. Forward: each claim inside a decision carries
  an evidence OBLIGATION typed by the claim's kind — quantitative ⇒
  measurement; code-state ⇒ the read; universally-quantified ("all
  callers", "every site", "only owner") ⇒ enumeration; semantic/method ⇒
  derivation; design-shape ⇒ framework precedent. The decision is
  ADMISSIBLE only when each obligation is discharged with evidence of the
  MATCHING type — substituting an available proxy (a reviewer's assertion,
  a plausible declaration, a remembered fact) for the required type is the
  shortcut, whatever it looks like; the typing comes from the claim, so
  this covers failure shapes no catalog anticipates. Backward: every
  change RE-OPENS the discharged obligations of whatever depended on the
  changed element — they are re-discharged before the change is done
  (sweeps, propagation passes, and re-reads are approximations of this).

- **No claim without evidence.** Every factual assertion in a plan, comment,
  or review response must be backed by a grep / read / git log already
  performed. "I think X is true," "X is probably," "X is never overridden"
  are not statements — they are hypotheses pending verification. Verify
  before writing.
- **No placeholder code.** If a snippet appears in a plan (test body,
  refactored function, helper), the body is complete or it is explicitly
  marked as a sketch with the reason. "... same setup ...", "... rest
  unchanged ...", and trailing ellipses inside code blocks are not
  acceptable unless preceded by an explicit out-of-scope marker. The
  reviewer must be able to read the snippet as final.
- **Invariants are checked at every entry point, not asserted from one.**
  Before claiming "X is true," enumerate the callers / entry points / public
  APIs through which the state arrives. A guarantee that holds on one path
  is not a global invariant. Grep the call graph; do not extrapolate from a
  sample.
- **Effect analysis before handoff — contract-level design is not enough.**
  For every behavioral claim in a plan or fix, execute the
  implementation-level trace BEFORE any review round:
  (a) *boundary arithmetic* — plug the code's ACTUAL constants into your own
  formulas and compute the edge cases (a "1 chunk ≡ non-chunked" claim dies
  at ceil(300/256)=2);
  (b) *type/state lattice* — enumerate every input kind a predicate can see
  (Python bool / np.bool_ / torch.bool 0-d are three different things);
  (c) *temporal/lifecycle walk* — who touches this state before and after,
  in what order, from EVERY entry point (a lazy singleton touched before
  init_process_group freezes wrong). This applies to PROSE CLAIMS about
  behavior, not only code: a label like "failure-path-only collective" is
  a claim — walk the happy path against it (e.g. a "failure-path-only"
  error fold that in fact fires on every restore, with only its raise on
  the failure path) — because an implementer
  building from the label may gate the collective on a rank-local
  condition, recreating the exact hang it prevents. Labels inherited from
  reviewers get the same walk as labels you wrote;
  (d) *cadence/gating map* — which existing sites run gated vs ungated, and
  does the new shape preserve each (one producer before a gate is a
  different contract from the producers after it);
  (e) *framework precedent* — when the design shape exists in
  Accelerate/Lightning/TRL/Megatron/PyTorch, read their installed source or
  docs and cite how they solved it; do not re-derive a solved problem from
  scratch. This is MANDATORY for any invented mechanism (singletons, test
  seams, registries, override channels): if the proposed form does not
  appear in a mature framework, that absence is evidence AGAINST it — find
  what they do instead (e.g., Accelerate tests its borg singleton with a
  one-line _reset_state + real groups, not an in-module override channel).
  Shallow contract-level reasoning produces review iterations; the trace is
  cheaper than the rounds it saves.

Before handoff:
- Run a skeptical review before broad tests.
- **The self-review walk is fixed, not remembered:** walk the
  Generated-code self-review checklist (below — the COMPLETE row inventory)
  over every generated or changed artifact BEFORE it is shared, handed to
  Codex, or committed; report findings as Symptom → Source → Consequence →
  Remedy, and adopted findings
  then flow through this protocol's normal gate. Reason per row with named
  evidence — never tick (the checklist's own walk rules govern). When this
  repo wires review instruments (skills/automation that execute the walk),
  they are walks OVER this protocol, never a second rule source — the
  checklist below stays canonical.
- Classify review findings as real bug, hypothetical, already guaranteed,
  over-engineered, or out of scope before editing again.
- Verify the behavior that matters, not just that a helper exists.
- **Every regression/parity test names its mutation**: state the concrete
  change that would make it fail. A test whose failure cannot be provoked
  is decoration (golden fixtures captured post-refactor prove equivalence
  to themselves; a coverage claim nobody falsified is prose).
- **Net-deletion accounting**: every integration round states what it
  DELETED. Rounds that only add (guards, predicates, fields, rules) are
  the accretion signature — justify or reduce. One definition site per
  concept in design docs too: a schema or decision is defined once and
  referenced elsewhere (duplicated definitions WILL drift).
- Document deliberate behavior changes, skipped issues, and remaining risk.
- **The discipline gate — one gate for every code artifact, whether you
  wrote it or a reviewer proposed it** (a finding's validity does not
  validate its proposed fix; fluent generation defaults to the
  distribution's mode — defensive guards, lazy-init fallbacks, presence
  probes, test seams — and the gate selects the discipline tail instead).
  Five questions, in order: (1) does it make the invalid state
  unrepresentable, or does it probe for it? Centralizing a compound
  presence-check into a named predicate still enshrines the optional
  state — restructure instead. (2) does it guard a contract-excluded or
  PRODUCER-IMPOSSIBLE scenario? The contract doc owns the excluded ones
  (launch model, frozen stack, typed inputs); for the rest, enumerate the
  value's actual producers (YAML parser output types, argparse-typed CLI,
  framework return contracts) — an input no producer can emit needs no
  guard, regardless of how real the failure mode feels. (3) does failure
  stay loud — and is the check NON-VACUOUS?
  A check earns its line only by converting a SILENT failure into a loud
  one, or materially improving the diagnosis of a PLAUSIBLE failure at
  the right time; converting one loud immediate failure into another with
  a nicer message, for an input nobody writes, is cruft — let the natural
  failure speak (e.g. a quoted "false" steering a run silently earns its
  bool check; `section: [..]` already crashing loudly at `.keys()` does
  not earn an isinstance). Any fallback-return or retry-later path that
  silently degrades a long run is the disease; retries need an explicit
  bound and terminal state. (4) framework precedent per effect-analysis
  (e) — an invented mechanism absent from mature frameworks is evidence
  against itself. (5) does it DELETE more than it adds?
  The gate routes four ways: RESTRUCTURE the bad state out of existence
  (best — Q1); DOCUMENT the contract and write no guard (Q2-excluded, or Q3
  already-loud); write no check (Q2 producer-impossible); or — only when the
  value is reachable AND human-produced AND silently-wrong-without-it AND
  unrestructurable — CHECK once, at the boundary, loudly.
- **Integration is atomic, verified, and swept — the unit of review is the
  ARTIFACT SET, not the edit.** One workflow, three steps:
  (1) ATOMIC: multi-site edits are all-or-nothing — anchors re-grepped
  from the CURRENT artifact, a failed anchor aborts the whole batch, and
  recovery re-runs the COMPLETE batch, never a follow-up carrying half the
  edits. (2) VERIFIED: after the write, sentinel-check every edit
  (whitespace- and comment-marker-tolerant); an edit, coverage claim, or
  stated rule is DONE only when re-read present in the artifact — never
  when issued ("test N covers X" requires re-reading test N; a rule
  announced in prose but never landed is the canonical failure). Reviews
  launch only after verification — reviewing a half-integrated artifact
  produces phantom findings. (3) SWEPT, at three levels — and the sweep is
  a READING pass, not a token grep: greps LOCATE candidate sites; only
  reading the surrounding text/code as a reader ADJUDICATES whether
  meaning, framing, and cross-references still hold (a grep for the new
  token cannot see a stale SENTENCE that uses no searchable token — the
  dominant escaped-defect class: stale sentences with no searchable token
  survive every token sweep and fall only to an end-to-end read). Read, understand,
  internalize, address — never pattern-match a fix into place.
  Full-document reads are scheduled work after heavy integration
  sequences, not an emergency response. Levels: CROSS-DELTA —
  every concept changed this round grepped across ALL its reference sites
  (and the wider codebase for exported symbols; a fix landed at one of two
  sites is a new contradiction); INTRA-ARTIFACT — sketches executed
  against the invariants stated in their own blocks, every "test N covers
  X" claim re-read against test N's current text, mirror cases of every
  asymmetric behavior; FULL-SET — global integrity no delta view shows:
  numbering/count claims, two-way symbol tables, cross-references, and
  CROSS-ARTIFACT consistency (plan ↔ protocol ↔ DESIGN.md/DDP_OPERATIONS.md
  — a contract
  sentence contradicting a plan decision is a finding, wherever it lives).
- **One scope for both reviewers.** Codex and the self-review operate on
  the SAME full scope every round: the plan, this protocol, `DESIGN.md`
  and its companion docs, and the relevant codebase — never deltas, never "just the
  latest fix" (scope divergence between reviewers breeds
  iteration churn: one side reviews the whole, the other polishes a
  corner, and the difference arrives as next round's findings). The
  review prompt names the full artifact set as in-scope subjects, and the
  post-integration sweep covers the same set.
- **Self-review against the protocol before each Codex handoff.** Walk the
  11-section template top to bottom against the current revision; each
  section present and concrete, or skipped with a stated reason
  (particularly Section 1 reproduction trace, Section 5 test bodies,
  Section 7 assumptions, Section 8 acceptance criteria). Form a committed
  position on every open question first — Codex is a principal-engineer
  peer for what survives your own scrutiny, never an offload for thinking
  and never a linter for your own edits.
- **N findings ⇒ N + M edits.** When a review returns N findings, the
  prior self-review missed those N — and almost certainly others of the
  same class. Re-scan for ADJACENT failure modes of each finding's shape
  (an inline import caught ⇒ grep all inline imports) before declaring
  the revision done. When the target is an anti-pattern CLASS (not one
  site), define the scan by the PRINCIPLE, not a syntactic shape: enumerate
  EVERY variant (`if x is None` / `x or default` / ternary / kwarg-default /
  `.get(default)`), CALLER-TRACE each candidate instead of judging it in one
  file, take NO blanket "looks-legit" exclusion that pre-dismisses a whole
  flavor (the "single clean Optional is fine" carve-out is exactly how the
  disguised-requirement flavor slips through), and run a completeness-critic
  pass — a fresh look for the missed variant / file / untraced caller — until
  it returns nothing new. A shape-grep plus a blanket exclusion under-counts
  a cross-cutting class (the dominant audit-miss); sweep such classes by
  CLASS, tree-wide, not one subsystem at a time.

Use the full template below for nontrivial behavior changes, refactors, public
API/config changes, distributed logic, checkpoint/resume changes, or numerical
semantics changes. For tiny local edits, apply the summary and relevant hard
rules without manufacturing an 11-section plan.

## Generated-code self-review checklist (exhaustive — walk EVERY row)

Run this walk over EVERY change to the codebase — source, tests, scripts,
contract-bearing docs; no batch-size or artifact-type exemption — BEFORE it
is shared, handed to Codex, or committed (the `discipline-review` skill is
its executor; this protocol owns the rows). Depth scales with blast radius;
COVERAGE never does: a one-line edit still gets every row answered, most in
one honest "n/a + why" line. The walk is exhaustive by construction: every
row is answered — pass-with-evidence, a finding, or "n/a + why" — never
silently skipped; selective application (walking only the rules top of
mind) is the characteristic failure mode. Iterate: generate → FULL walk → fix → FULL walk
again, until a complete walk returns clean — a fix re-opens every row that
touches the changed element (the governing typed-obligations rule's
backward direction). Rows are POINTERS: the named sections of this protocol
are canonical; on any divergence the section wins. Rule text here stays
GENERAL — principles, not repo state, finding labels, or dated incidents;
history and current registers live in the progress log, plans, and memos,
and rule text points there instead of copying them (a copied register
drifts).

**How to walk it — reason, never tick.** Each row is answered by reasoning
with NAMED evidence — what was read, traced, enumerated, or derived for
that row (file:line, the input lattice, the entry points walked); a bare
"pass" with no evidence is itself a walk violation. Take the adversarial
stance per row: actively try to CONSTRUCT the violation (which input, which
rank, which step count, which resume point would break this?) and report
why the construction fails — confirming compliance by pattern-matching the
diff's surface against rule names is the tick-farming mode that defeats the
instrument. Reason as the repo's PRINCIPAL ENGINEER — the person who owns
the experiments' correctness and will debug them mid-run: for every line
ask what reality it serves (which producer emits this input, which consumer
reads this field, what does this failure look like days into an A100 run),
and reject any line whose justification needs a hypothetical instead of a
producer. Depth scales with blast radius: a distributed or checkpoint row
over touched code gets a full trace; a genuinely inapplicable row gets one
honest line. The walk's purpose is finding the violation you have not
imagined yet, not completing a form.

**Grounding and growth.** Rows encode failure classes OBSERVED in practice
— in the predecessor codebase's audits and reviews, and in this project's
own review history as it accrues — not speculative hygiene.
When any review (user, Codex, gate, or this walk itself) catches a failure
class no row names, the row set is amended in the same pass that fixes the
finding: the checklist grows from reviews, never from imagination.

1. **Evidence & precedent** — every factual claim in code, comments, or the
   report is backed by a performed read/grep/measurement (typed
   obligations; no claim without evidence); no placeholder bodies; NEW
   mechanisms carry framework precedent and a recorded design-it-twice
   alternative.
2. **Ownership & layer** — the invariant's owner identified BEFORE adding
   validation/mutation/logging/metric/checkpoint/cache state; one writer
   per side effect, no arbitration-by-race; script orchestration and
   operational logging stay in scripts/, library value objects carry no
   operational side effects; no reach-through chains; import direction
   holds (library never imports scripts).
3. **State & modes** — run modes resolved once into typed state (plan /
   snapshot / enum), consumers read fields; no read-time re-derivation, no
   class-identity branches; no sentinels or correlated Optionals encoding
   routes; no truthiness on config values, paths, tensors, or serialized
   state; optional collaborators boundary-only; stateful side channels
   scoped (context manager / explicit context object).
4. **Branches earn their place** — each new conditional is a math case,
   input/schema validation, numerical safety, a library/data boundary, a
   rank-consistent sync decision, or a true lifecycle phase — never
   construction uncertainty; identical ops lifted out of branches; every
   side channel gated, not just the primary path; no flag arguments (a
   boolean/mode parameter steering a function into two unrelated behaviors
   is a missing split) and no signatures whose parameters are consumed by
   disjoint mode arms without the split being named; complexity threshold
   respected (refactor before adding a branch past it).
5. **Checks are non-vacuous AND their inputs are real** (gate Q1–Q3) —
   for each check, ENUMERATE the actual producers of the guarded value
   (the YAML parser's output types, argparse-typed CLI, framework return
   contracts, upstream typed inputs): a check whose violating input no
   producer can emit is dead code wearing a safety label — delete it, and
   cite the producer enumeration. For real inputs, ask HOW LIKELY the
   trigger is and whether DOCUMENTING the constraint suffices: a check
   earns its line only by converting a silent failure (or a hang — the
   worst, on long runs) into a loud one, or materially improving a
   PLAUSIBLE failure's diagnosis at the right time; an unlikely violation
   that already fails loudly gets a sentence of documentation, not code;
   no loud→loud restyling; no guards for contract-excluded scenarios; no
   duplication of framework/upstream guarantees; one gate per axis (two
   fields of one constraint are one gate, not two); failure stays loud
   (no silent fallback or unbounded retry); `if/raise`, never `assert`.
6. **Deletion test & accretion** (gate Q4–Q5) — every new abstraction,
   helper, field, or seam concentrates real complexity (deleting it would
   redistribute, not erase); two adapters per seam; no shallow extraction
   or speculative generality; net-deletion accounted — an all-adding diff
   is justified or reduced, and accretion across REVIEW ROUNDS (one
   plausible guard/probe/seam added per fix) is watched as its own
   signature; nothing preserved merely because it existed; no
   backward-compat shims (migrate every call site, regenerate artifacts;
   only the two cited exceptions).
7. **Hacks ban** — no isinstance/hasattr/getattr type-dispatch; no inline
   imports; no broad try/except outside reporting-only diagnostics and
   cooperative DDP boundaries (always with traceback); no canonicalization
   layers for stable typed inputs; no regex-registry completeness claims.
8. **Distributed discipline** — collectives and rank predicates confined
   to the runtime surface and its coordinators; no rank-local condition
   gates a collective; rank-0 work runs the cooperative protocol (enter
   together, broadcast/reduce the outcome, commit or fail together);
   happy-path collective count and order preserved unless the plan names
   the exception; reduce sums and counts, never means; staging devices
   correct; the distributed contract (DESIGN §14, the §6 update protocol,
   and `distributed.py`'s surface) plus `DDP_OPERATIONS.md` read for every
   touched region.
9. **Numerical & checkpoint safety** — cast before precision-sensitive
   arithmetic; sanctioned guards present where state can corrupt
   (finite / denominator / empty / dtype / clamp); transactional
   snapshot-step-rollback around corrupting subroutines; checkpoint code
   decodes and validates EVERYTHING before any mutation; save/load schemas
   are one definition; no `.get()` default for an always-written key;
   hot-path allocations, CPU/GPU syncs, and extra collectives treated as
   experiment risks.
10. **Method-model fidelity** — names, comments, metric keys, and config
    fields match the method spec's math; comments cite the invariant that
    makes their claim true (no overclaim); method-semantics doubts
    escalate to the user, never self-adjudicated.
11. **Tests** — every regression/parity test names its mutation;
    deterministic fault injection at the exact line (never blowup or
    step-1 proxies); new failure paths gain failure-path tests; goldens
    captured pre-change with pinned seeds (a post-change baseline proves
    equivalence to itself); tests deterministic end-to-end (seeds pinned
    wherever sampling occurs; no wall-clock or collection-order
    dependence); external-artifact dependencies named; test data exercises
    the real shapes the contract supports (non-contiguous and duplicate
    ids, ragged lengths — not only the convenient uniform case); no
    test-only production code; stale tests updated to corrected behavior
    and noted in the progress log.
12. **Effect analysis & propagation** — boundary arithmetic computed with
    the code's actual constants; the input type/state lattice enumerated;
    temporal/lifecycle walk from EVERY entry point; cadence/gating map
    preserved per site; every change's consequences walked (cross-delta,
    intra-artifact, full-set sweeps — a change re-opens its dependents'
    obligations).
13. **Scope & honesty** — the change is scoped to the current claim
    (orthogonal finds flagged, not folded in); deliberate behavior changes
    documented; skipped things named; "done" means mechanically verified
    present, never "edit was issued"; the report states what the walk
    changed.
14. **One definition site** (groups with rows 2–3) — no decision is
    expressed in more than one place: schemas pair by construction; a
    formula is computed once and sinks consume it; one validator per
    boundary; defaults and derivations have ONE authority — re-implementing
    a resolution the owning type already performs (its constructor,
    post-init, or factory) is the disease even when the copy is correct
    today; no naming drift (one concept under two names, or a name that
    misdescribes what the code does).
15. **Comments serve a context-free reader** — a comment or error message
    explains the technical invariant self-containedly, for a reader with
    NO access to internal discussions, plans, review rounds, or session
    history (no "the campaign/freeze/pass decided…", no finding labels);
    it cites the invariant, not the process that produced it; file
    references point only to git-TRACKED durable artifacts; no external-
    library line numbers (they rot across versions — state the behavior,
    name the library); deep domain rationale lives with its owning module,
    not in every caller's comment.

Closing question, every time: would a senior engineer writing this codebase
from scratch ship every line of this diff — and is there a simpler, more
principled form (lens G) that was actively looked for and not found?

## Before drafting the plan

**Session transition.** If this pass follows a prior one, the sequence is:
1. Capture what the previous pass accomplished (delta + outcome), where things
   stand, and upcoming scope — in the pass's commit message, and in a memory
   note when there is ongoing cross-session state or a reusable rule.
2. Surface the handoff; user types `/compact`.
3. Drafting begins automatically — no need to wait for further prompt.

This is load-bearing: the memory index auto-loads at the top of every turn and
survives `/compact`, so context persists into the next pass without manual
carry-over.

**Restate the question first.** Before accepting an external-review claim or
starting a fix, restate it in fully concrete terms — every implicit detail made
explicit. The vague form ("the curriculum has a bug under DDP") may mask a
weaker claim than the concrete form, which names the exact config and world
size, the per-rank observation, the violated expectation, and the raise site
("with `<config, world_size=N>`, rank R observes `<shape/value>`, `<function>`
expects `<contract>` and raises at `<file:line>`"). Act on the concrete form,
not the framing.

**Exploration before plan drafting.** No plan gets drafted until the bug story
is built end-to-end:
1. **Read** the named files / line ranges from the trigger, plus immediate callers
   and callees. `Explore` subagent if scope is uncertain; direct `Read` + `grep`
   if contained.
2. **Map callsites.** For every function being touched: where is it called from,
   what does each caller assume, what's the upstream invariant?
3. **Walk one failing path** end-to-end. State the *exact* config + step at which
   the bug fires, not a category ("DDP run") — see the reproduction trace bar in
   Section 1.
4. **`git log -p` the relevant lines** when behavior is surprising — a recent
   commit may have introduced or already partially fixed the issue.

The plan is a *consequence* of the exploration, not a prerequisite for it.
Drafting before exploration produces plans that act on phantom problems.

## Gating: should the change happen at all?

Structural changes require one of
1. **Demonstrated invariant failure** — at least one recent bug whose root
   cause was the code encoding too many invariants inline. Two independent
   bugs in the same area is strong signal.
2. **Clearly separable subsystem** — stable public API boundary around a
   genuinely distinct concern; extraction is mechanical, not redesign.

Line count, prettiness, and "mixed levels of abstraction" are not sufficient.
Default cadence is localized review-triggered fixes.

**Deletion test** (sharpens criterion 2; from "Design It Twice" / Ousterhout via
Pocock): imagine deleting the proposed module. If complexity *vanishes*, it was
a pass-through — don't extract. If complexity *reappears across N callers*
(each one re-implementing what the module did), it was earning its keep — real
seam, extract it. A "yes, concentrates" answer is the signal.

A second sharpener: **two adapters = real seam.** If only one concrete
implementation will exist, the abstraction is hypothetical. Wait until a
second adapter is genuinely needed before introducing the seam.

## No backward compatibility

This is research code under active refinement, not a shipped library. There
are no external users; old checkpoints, old configs, old import paths, and
old call sites are not design constraints. The codebase is being built from
scratch and revised as we go, so when a name, format, signature, or contract
changes:

- **Migrate every internal call site in the same pass.** Do not re-export the
  old name from its old module to keep imports working.
- **Re-generate persisted artifacts.** Checkpoints, response matrices,
  embedding caches, and calibration files are products of the current code —
  regenerate them rather than branching loaders on saved version.
- **Delete the old field outright.** Configs and function parameters take one
  name; never `old_name OR new_name`.
- **Remove `if x is None → old default` shims** when the only callers passing
  `None` are legacy paths that have themselves been updated.

Two valid exceptions, both cited inline at the surviving code:
1. **Live-experiment continuity** — a long-running training mid-flight, where
   re-launching from scratch is expensive. Name the specific run; remove the
   shim when the run completes.
2. **Third-party version handling** — torch / transformers / TRL version
   variation across machines. That is library compat, not ours.

"Some old script in `scripts/` still imports the old name" is not a valid
exception — fix the script in the same pass. "Old checkpoints on disk would
break" is not a valid exception — they get regenerated.

Anything else is accretion — see the backward-compatibility-shim entry under
Anti-patterns.

## Plan structure

Every task plan must have these sections. Skip one only if substantively empty;
say why.

### 1. Context

- **What flagged it** — external review, Codex round, bug observed in a run,
  own intuition. Date + origin.
- **Concrete problem** — code-traced with `file.py:line_lo-line_hi` citations.
- **Reproduction trace** — the *specific* config + observed failure that
  demonstrates the bug *now* (not hypothetical). Required form:
  > *Verified: with `<exact config + world_size>`, rank 0 observes
  > `<shape/value>`, rank 1 `<shape/value>`, but `<site>` expects `<contract>`
  > — raises at `<file:line>`.*
  Every element is a performed observation, never a plausible reconstruction.
  Without this, plans act on phantom problems.
- **Cross-check / false-positive register** — when multiple reviewers or agents
  raised adjacent claims, document the ones dismissed with one-line reason per
  claim. Prevents re-auditing them next round. Required form:
  > - "<the claim as raised>" — dismissed: <the performed read or enumeration
  >   that refutes it, with `file:line`>.
  A dismissal cites evidence of the matching type, never a counter-assertion.

### 2. Scope table

```
# | File | LOC | Severity | Concern
```

Per-fix row. **Severity** is one of `CRIT / HIGH / MED / LOW` — matches
Codex vocabulary. LOC budget is typically ±10 per file for focused fixes;
subsystem extraction is allowed more but gets its own plan. Anything that
touches a public API gets its own plan.

When the trigger is an N-item external audit, add a **disposition sub-table**
— every item gets a row, no silent drops:

```
ID | Disposition       | Reason
R1 | KEEP              | <the traced invariant failure, one line>
R2 | KEEP              | <second real finding>
R3 | SKIP (defensive)  | <no concrete failure path — producers enumerated>
R4 | SKIP (intentional)| <author rationale exists; cite where>
R9 | SUBSUMED          | folded into R1's verification step
```

Disposition values:
- **KEEP** — will be implemented; corresponds to a row in the Scope table above.
- **SKIP** — will not be implemented; parenthesize the category: `(defensive)`,
  `(hypothetical)`, `(intentional)`, `(premature)`, `(low-value)`, `(out of charter)`.
- **SUBSUMED** — addressed as a side-effect of another fix; name which.

### 3. Per-fix block (for each KEEP row)

- **Design principle** (optional, when multiple fixes share an anti-pattern) —
  one-sentence rule the fix enforces. Example: *"DDP collectives must not be
  gated by rank-local conditions."* Converts local patches into named rules.
- **Problem** — code-cited line range.
- **Fix** — exact code to write, as a snippet. Not prose.
- **Call-site impact** — enumerate current callers; confirm semantics hold
  after the edit. (Not "preserve compatibility with old artifacts" — see the
  No backward compatibility section.)
- **Risk** — one sentence.

### 4. Design decisions

For non-obvious choices: list rejected alternatives and the reason each loses.
Skip if only one option obviously works. Example: *"A new error class is not
worth the API surface in a research repo."*

### 5. Tests

Deterministic fault injection:
- Monkeypatch at the exact failure line.
- Never numerical blow-up via extreme hyperparameters (brittle across library
  versions).
- Never step-1 failures when the bug is about partial-mutation rollback.

Pre-existing tests that encoded the bug (passed on old wrong behavior) must be
updated to encode the corrected behavior — the fix is not rewritten to keep
wrong tests passing. Note the update in the progress log.

### 6. Reused utilities

Helpers already in the repo that the fix leverages — prevents reinventing.
Example:
> - `OutcomeCounts` carrier (`sufficient_statistics.py`) — reuse; never a second (k, n) shape.
> - `distributed.cooperative_raise_on_error` — wrap the new rank-local failure path;
>   do not hand-roll a second error-fold.

Skip this section if the fix introduces no new machinery.

### 7. Assumptions

Unstated dependencies the fix relies on. When they shift later, the fix breaks
silently — listing them here makes the fragility visible. Examples:
- "The pinned TRL version calls `_generate_and_score_completions` exactly once per chunk
  per rank."
- "`per_device_train_batch_size * steps_per_generation` is divisible by
  `num_generations`."
- "Launcher guarantees 1 GPU per rank under NCCL."

### 8. Verification

Executable gates in order, narrowest reliable check first. Run *after* Codex #2
is clean, not before. The gate map is `TEST_PLAN.md` (the eleven gates, each
naming the regression class it makes unconstructable); a change runs the gates
its touched rules map to — kernel exact-equation (Gate 1) for mechanism math,
DDP rank-identity (Gate 2) for anything near a collective or fit, checkpoint
round-trip (Gate 3) for persistence, row-packet/replay (Gate 4), TRL signature
(Gate 5) for adapter or stack changes, numerics (Gate 6), verifier (Gate 7),
simulate-all-paths (Gate 8) for lifecycle/ordering, diagnostics reporting-only
(Gate 9), scientific validity (Gate 10), and the calibration-grounding artifact
(Gate 11). Concrete suite commands are pinned here as each phase (DESIGN §27)
lands its suites; until then a plan names its gates by number and the behavior
each observes.

**When a gate fails after Codex #2 was clean:**
- **Default: fix forward.** Most failures are missing edge cases or stale
  test fixtures, not structural design issues.
- **Never weaken the test to pass.** Tolerance widening, removing assertions,
  marking flaky — all forbidden. If a test is wrong, fix the test (and note
  the update in the progress log per Section 5); if the test is right, fix
  the code.
- **Stale-test case:** if the test encoded the *old* (wrong) behavior and the
  fix changes it, update the test to encode the corrected behavior. Document
  the update in the progress log under that pass's Round entry.
- **Structural-failure case:** if the failure reveals a design flaw the plan
  didn't anticipate (e.g., a fix that breaks an unforeseen invariant), return
  to plan stage. Don't patch around it. Do another Codex #1 round on the
  amended design.
- **Three-fail rule.** If the same gate fails three times after fix attempts,
  stop iterating and bring it to user — likely missing context.

**Acceptance criteria** — append a checklist to the bottom of the plan
naming the *observable* behaviors the fix must produce. One bullet per
KEEP-row in Section 2. Borrowed from `triage-issue` (Pocock); the value
is that "tests pass" alone doesn't tell you what behavior was verified.
Example:

```
- [ ] reduce_outcome_counts is bit-exact under DDP world_size=2 with a zero-contribution rank
- [ ] No NCCL hang when one rank saw no fresh outcomes at an ability boundary
- [ ] Existing Gate 1 kernel exact-equation tests still pass
- [ ] Gate 8 simulate-all-paths: all scenarios green
```

The checklist describes outcomes, not implementation steps. If a criterion
can't be made observable through tests / scripts / runs, restate it until
it can.

### 9. Staff-engineer sanity check

Address each point explicitly:
- Minimal LOC; no new public symbols / config fields unless justified.
- No band-aids — root cause attacked, not symptom.
- DDP-safe — explicit invariant-preservation argument if relevant.
- Feedback-memo alignment — cite each memo the fix honors.
- **Impact claim** — either "no behavior change on the happy path" (for
  byte-identical refactors) or "deliberate numerical change, scoped to cases
  X and Y" (for bug fixes that alter output). Make the distinction explicit so
  the Codex #2 lens D (functional-regression risk) has something concrete to
  verify.

### 10. Memory updates post-implementation

Named up front. Either:
- Record the pass (delta + outcome) in its commit message, or
- Create or update a memory note — a feedback memo if the session taught a
  reusable rule, or the active-work project note for ongoing campaign state.

### 11. Out of scope / deferred

For tangential issues surfaced mid-pass (Codex review, exploration, testing)
that *won't* be fixed in this pass. Deferral is acceptable, silent drop is not.

```
Concern | Location | Severity | Reason for deferral
```

Reason categories:
- **Cross-subsystem** — fix would cascade beyond the pass's stated scope.
- **Needs design consult** — not obviously correct; deserves its own Codex #1.
- **Out of charter** — different problem axis (e.g., paper-level vs. stability).
- **Pre-existing intentional** — author rationale exists; cite where.

Anything not covered by these categories is not a valid deferral — fix it now.
"Wasn't from this session" is not a category (per refinement filter below).

This section is distinct from the Section 2 disposition table:
- **Disposition table** = up-front N-item audit triage (KEEP/SKIP/SUBSUMED).
- **Out of scope section** = mid-pass discoveries with explicit deferral rationale.

## Codex checkpoints

Three checkpoints. Skipping any is a protocol violation unless the plan
explicitly justifies it.

### Codex #1 — design consult (pre-implementation)

After plan is drafted, before any code is written.

**Generating the A/B/C/D options — "Design It Twice."** Borrowed from Pocock's
`design-an-interface` (which cites Ousterhout's *A Philosophy of Software
Design*): your first idea is rarely the best. The load-bearing technique is
**constraint-driven diversity**, not parallelism — generate each option under
a deliberately distinct constraint to force radical difference:

- *Option A*: minimize public surface — fewest methods / smallest config.
- *Option B*: maximize flexibility — separate concerns, allow future use cases.
- *Option C*: optimize for the *most common* call site.
- *Option D*: take inspiration from a specific paradigm (state-machine,
  visitor, capability-token, etc.) — name one, force the lens.

Each option needs: signature sketch + usage example + what it hides +
one-paragraph tradeoff. **Default: generate inline.** I have the file context
loaded and the constraint list above is enough to force divergence at zero
extra token cost.

**Escalate to parallel sub-agents** (`Agent` tool, `general-purpose`) only
when one of:
1. **Subsystem extraction** — proposing a new module boundary; the design space
   is genuinely large and worth multiple parallel takes.
2. **Public API design** — interface that other modules will commit to;
   getting it wrong is expensive to undo.
3. **Sibling-options sanity check** — drafted 4 options inline and they all
   sit on one axis. Spawn sub-agents to break the bias.

Skip option generation entirely when the fix is one-line and obvious (a
literal typo, an off-by-one). Say so in the plan.

**Codex #1 prompt shape:**
- Point Codex at the algorithmic spec when method semantics are in scope:
  `PPO_AdaptiveMeasurement_paper.pdf` (in this doc set) is the method's
  source of truth, with `DESIGN.md` as the authoritative design spec —
  method doubts resolve against the paper, not against incumbent code.
- State the problem scope.
- List the 3–4 generated design options (A/B/C/D) with tradeoffs.
- Ask for: principled alternatives; scenario coverage gaps; placement/ordering
  concerns; what standard frameworks do for the same problem; a "ship once,
  well" sketch of helper signatures.
- **Require a preferred-design proposal.** If none of A–D is satisfactory,
  Codex must (a) say so explicitly and (b) propose its own option E with
  the same level of detail it would expect from us — design rationale, helper
  signatures, scenario coverage, tradeoffs vs. A–D. The default in past consults
  has been for Codex to rank A–D; this is insufficient when the real answer is
  "neither — here's option E." Make the ask explicit so we don't have to
  re-prompt.

**For a method EXTRACTION, the COMPLETENESS self-review is the implementer's
job BEFORE the first consult — Codex #1 VALIDATES a complete design; it does
not DISCOVER its gaps.** Before sending, enumerate yourself (`rg --no-ignore`
across `irt_rl/ scripts/` and the test trees): (a) EVERY caller of every moved
method — each needs a path preserving its exact sequence (incl. lifecycle and
cross-object callers, not just the obvious one); (b) EVERY `self.<ref>` inside
every relocated body — each must be a held operand or resolve on the new owner
(mind digits in names: match `[a-z0-9_]+`, not `[a-z_]+`, or `*_rank0` calls
vanish silently). A consult that surfaces a missed caller or internal call means
the self-review was INCOMPLETE — that is a self-review failure, not a Codex win;
letting the iterate-to-clean rounds find them is offloading the implementer's
own completeness work. The consult STILL iterates to a clean round ("ship with
amendments" is NOT clean: incorporate + re-run; convergence observed) and
independently re-enumerates as a CHECK — but the enumeration is DONE FIRST.
(The two caller shapes that hide from an incomplete enumeration: a lifecycle
hook calling the moved method — the on_save/on_train_end class of caller — and
a relocated body's internal self-call; both fall to complete enumeration, not
to review rounds.)
- Explicit: *"do not modify any tracked files"*, *"this is a design question,
  not a code review."*

After the consult, decide which design to ship. Four outcomes:
1. **Codex agrees with one of A–D** — adopt it (apply refinement filter
   first; Codex's preferred option may still be over-engineered).
2. **Codex proposes option E and it's better** — adopt E. Briefly note in
   the plan's Design-decisions section why E beat A–D so the reasoning is
   captured.
3. **Codex proposes option E and it isn't better** — stay with our pick.
   Document the rejection: name the specific concern E adds, and the
   upstream invariant or scope limit that makes it unnecessary here. "Codex
   suggested E but we kept A because…" lives in Design-decisions.
4. **Codex reframes the problem** — not "pick from A–D vs E" but "the axis
   itself is wrong" (the characteristic shape: a 3-state enum replaced not by
   a sibling enum but by a different decomposition entirely).
   When this happens, redraft the plan's Section 1 (Context) with the
   corrected framing, then redo Codex #1 against the new options. Note the
   reframe in Design-decisions.

The decision is ours, not Codex's — Codex's value is surfacing alternatives
we didn't consider, not picking the winner. But the choice must be reasoned
in writing, not silent.

**Scope-expansion rejection.** If Codex's E (or its reframe) expands the pass
beyond its gating criterion — e.g., turns a localized bug fix into a subsystem
refactor — reject it for *this* pass regardless of merit, and track as a future
candidate in the memory backlog (the open-follow-ups note). Otherwise the
gating rule gets undermined by the consult itself. Codex doesn't see the gating context;
we do.

**"Clean" threshold for Codex #1.** Iterate until *all four* hold:
- Codex commits to a single recommendation (no "any of these is fine").
- No unresolved tradeoff flags on the chosen design.
- No "missing scenario" warnings against the plan's coverage.
- Chosen design respects this pass's gating scope (no scope-expansion baked in).

Apply the refinement filter. Iterate plan. Start coding only after #1 is clean
by all four bars.

### Codex #2 — code review (post-implementation, pre-test)

After code written, before any pytest or simulate. Scope strictly to tracked
files + their changes (`git diff` and `git diff --cached`). Do NOT include
untracked files — they typically hold preexisting scratch that dilutes the
review.

Every #2 prompt also grounds the reviewer: name the frozen stack (the
Distributed-runtime-discipline section's stack contract), point method-bearing
scope at the algorithmic spec (`PPO_AdaptiveMeasurement_paper.pdf` +
`DESIGN.md`), and instruct: when unsure, consult
the installed library source / official docs / research literature and cite
what was checked — do not reason from remembered library behavior. And
instruct HOLISTIC judgment: weigh every finding and resolution against ALL
guidelines jointly — protocol layers, method semantics, stack contract,
mission — never as separate checklists; a fix satisfying one guideline by
violating another is not a fix. The same holism binds our own integration
turns.

Mandatory seven-lens prompt (every pass, every time):
- **A. Goal alignment** — does the code achieve the stated goal? any scope
  drift? any missing coverage?
- **B. Refinement, not accretion** — for each defensive element: does the
  scenario it defends against actually happen here, given launch model,
  callers, and upstream invariants? Would a senior engineer starting blank
  include this code? If removal is the principled fix, say so.
- **C. DDP + scale readiness** — 2/4/8/16+ ranks; collective identity across
  ranks in count and order; hot-path cost; device correctness;
  resume/determinism.
- **D. Functional-regression risk** — NEVER SKIP. Does this alter numerical
  results for cases that used to work? If yes, deliberate bugfix or accidental?
  Is single-GPU behavior bit-identical (or within stated float tolerance) to
  the pre-change version?
- **E. Comprehensiveness** — all cases covered, not just happy path.
- **F. Merge readiness** — would you land this into an active large-scale run?
- **G. Simpler / more principled alternative** — GENERATIVE, not just
  evaluative. Independent of whether the diff is correct: is there a simpler,
  more elegant, more principled, or more robust way to achieve the SAME
  behavior? Actively look for a better implementation of the intent (fewer
  moving parts, an existing seam reused, a guard deleted because an upstream
  invariant already covers it, a clearer ownership boundary). If one exists,
  propose it as a unified diff with the trade-off; if the current approach is
  already the simplest principled form, say so explicitly.

For each finding above NIT, Codex must propose a principled fix as a
unified-diff block, enumerate rejected alternatives with reasons, and stay
within scoped files. Explicitly flag — and reject — any hack, band-aid,
needless defensive code, over-engineering, or functional regression; a fix that
swaps one of these for another is not acceptable, and "it works" is not
sufficient if a simpler principled form exists (lens G). Codex must not modify
tracked files; spikes allowed only in `/tmp`.

### Codex #3 — execute mode (optional)

Use when: numerical parity claim, regression repro, or harness too expensive
to write locally. Skip when: small pass with local pytest coverage already
exists.

Prompt shape:
- Concrete hypothesis, not open-ended "try something."
- Specify harness: imports, invariant, pass criterion.
- Require report format: hypothesis → harness used → result (pass/fail +
  evidence) → **proposed diff as text block, not applied**.

### "Clean" threshold for iteration

Iterate Codex #1 and #2 until **no CRIT / HIGH / MED findings remain**. LOW
and NIT findings may be deferred with a one-line rationale in the plan or
progress log. Do not run the test gates (Section 8) while CRIT / HIGH / MED
findings are open — they gate the suite for a reason.

**The generative ask is standing on every round.** Every Codex round — #1 and
#2 alike, including later iteration rounds that re-check fixes — must re-ask
lens G: independent of correctness, is there a simpler, more principled, more
elegant implementation of the same behavior? A round that only verifies the
previous round's fixes is incomplete. Codex must either propose the better
form (as a unified diff with the trade-off) or state explicitly that the
current form is the simplest principled one.

**Every round re-reviews the full scope, not the delta.** Follow-up rounds
must re-run the complete seven-lens review over the *entire* scoped diff
(for #2) or the full plan (for #1) — never a narrow "are the previous
round's fixes fine?" prompt. Round-N findings are evidence the rest of the
diff holds more of the same class, and a delta-only prompt structurally
cannot surface them; past passes that narrowed follow-up rounds to fix
verification let adjacent issues survive to later reviews. The fix-specific
questions are *added on top of* the full-scope prompt, not substituted for
it.

**Never prime the verdict — convergence is observed, not requested.** Do not
name a round a "sign-off round," announce it as the final round, or ask the
reviewer to emit a specific clean-verdict phrase when satisfied. A reviewer
primed with the expectation of cleanliness lowers its bar, and a demanded
phrase measures compliance, not quality. Every round uses the same neutral
full-scope prompt as any other round; asking for a per-bar PASS/FAIL
structure is fine, telling the reviewer which verdict to reach is not.
Convergence is *declared from the outcome* — a round that returns nothing
above residue, arrived at naturally — and the declaration is made by us in
the plan/progress log, never solicited from the reviewer.

**Round-count expectation for Codex #2.** The observed norm is 1–3 review
rounds, with three the
upper end of normal. If round 4 still surfaces CRIT / HIGH / MED on the same
axis, **stop iterating and escalate to user** — at that point it's likely a
design-stage issue masquerading as a code-review issue, and another round of
finding-and-fixing won't converge. Bring back to plan stage or to user
judgment.

### Refinement filter on Codex findings

Codex's default bias is robustness (propose defenses); this codebase's goal
is refinement (often deletion). For every finding, write a one-liner BEFORE
editing code:
- `REAL BUG — accept` + principled minimal fix.
- `HYPOTHETICAL — reject` + name the upstream invariant that already holds.
- `OVER-ENGINEERED — amend` + simpler form.

Iterate only on findings that survive the filter. Rejecting Codex is valid —
but only on merit, and a rejection is **argued, not silent**. Push back in
the next round's prompt ONLY when one of:
- you hold a concretely better solution — more principled, more robust, more
  elegant — and you present it, not just a preference;
- the finding is factually wrong, refuted with evidence (file:line);
- the defended scenario is ruled out by a NAMED upstream invariant.
Anything else gets accepted without ceremony — the merits decide, not the
source, and "defending my version" is not a category. When a finding is
accepted despite a live counter-argument (e.g., strictness that is free vs.
an argued exception), record the weighing in the plan's Design-decisions
section, not just the fix. Both directions serve one objective: a robust,
scalable, principled, elegant codebase that follows the protocol.

**Preexisting bugs are not a valid rejection category.** If Codex surfaces a
real bug that the current session did not cause, it still gets `accept` (fix inline) or
explicit deferral with location + severity + reason in the progress log.
"Wasn't from this session" is not a dismissal — context is fresh, files are
loaded, fix it now or document why not.

### Invocation (all three modes)

```bash
codex exec --skip-git-repo-check \
  -c 'sandbox_permissions=["disk-full-read-access","network-full-access"]' \
  -c approval_policy=never \
  -
```

## Anti-patterns — hard no

Grounds for rejection at both plan review and code review stages. The
old-implementation instances of each pattern are catalogued in
`ANTIPATTERN_CATALOGUE.md`.

- **Band-aids** — patching symptoms instead of attacking root cause.
- **Hacks** — `hasattr`/`getattr`/`isinstance` for type dispatch, inline imports, regex registry completeness.
- **Defensive cruft** — `try/except` swallowing real bugs; null checks
  duplicating framework guarantees; over-validation at internal boundaries;
  tolerance widening to mask numerical issues; fail-closed handlers for types
  that never appear in the data; **vacuous checks** that re-style an
  already-loud immediate failure for implausible inputs (gate question 3:
  a check earns its line by converting silent→loud or improving a plausible
  failure's diagnosis — never by prettifying a crash nobody will hit).
- **Premature abstraction** — registries, plugin points, helpers with one
  caller, canonicalization layers for inputs with stable types.
- **Accretion disguised as preservation** — keeping undocumented heuristics
  because they existed.
- **Backward-compatibility shims** — re-exports of moved symbols, aliases for
  renamed fields, dual-name function parameters, `if version == 1:` branches
  in checkpoint loaders, `if x is None → old default` fallbacks for inputs no
  current caller omits. This codebase has no external users; old artifacts get
  regenerated. See the No backward compatibility section above for the two
  valid exceptions.
- **`assert` for runtime invariants** — use explicit `if/raise`.
- **Cooperating booleans / scattered inequalities** — signals a missing named
  abstraction.
- **Required value disguised as optional** — a parameter defaulting to `None`
  then internally back-filled (`if x is None: x = self.default()`, `x or
  default`, or ternary) for a value its callers already supply. Caller-trace
  and make it required (caller passes it / owner fails loud at the boundary);
  see "Define errors out of existence". Distinct from a genuine boundary
  Optional (device-from-context, library-signature `logs=None`).
- **Overclaim comments** — comments must cite the invariant that makes the
  claim true.
- **Bidirectional wiring hidden in setter side-effect**.
- **Stacked redundant guards** — one gate per distinct axis.
- **DDP reduction of pre-averaged means** — reduce sums and counts, not means.
- **Step-1 / numerical-blowup failure-path tests** — use deterministic fault
  injection.
- **Arbitration-by-race for ownership** — ownership is an explicit contract
  by type / rank / lifecycle.
- **New code without checking invariant ownership** — before writing, find
  who already owns the invariant; extend, don't shadow.
- **Choosing the update point before defining the quantity** — define the
  quantity precisely first, the update site is then forced.
- **Same operation duplicated in branches** — lift common ops out; identical
  action in two branches is duplication, not refinement.
- **Gating only the primary path** — every side channel for an invariant
  must be gated, not just the obvious one.
- **Shallow extraction** — pulling code out into a "module" whose interface
  is nearly as complex as its implementation. Adds dispatch cost without
  leverage. Apply the Deletion test (Gating section) before extracting.
- **Single-adapter seam** — introducing an interface for a hypothetical
  second implementation that doesn't exist yet. Two adapters = real seam;
  one adapter = premature abstraction. Wait until the second is needed.
- **Sibling options** — A/B/C/D that all sit on one axis (variations of the
  same idea). Signal of insufficient option-generation. Use parallel
  sub-agents with distinct constraints (Codex #1 section) to force radical
  difference.
- **Structural-discipline violations** — scattered raw DDP rank primitives, a
  rank-local condition gating a collective, class-identity branches, ambiguous
  truthiness, sentinel-encoded routes, unscoped side channels, interleaved
  checkpoint decode+mutate, duplicated metric formulas across sinks, and
  complexity-threshold breaches. Each is defined in the Code discipline section;
  rejectable at plan and code review, gated by the Deletion test.

## Principled-solution defaults

When choosing between approaches, prefer:
- **Deletion** over defense — removing fragile code is often the principled fix.
- **Upstream invariant** over downstream check — trust the caller's guarantee;
  if it doesn't guarantee, fix at the caller.
- **Typed object** over cooperating booleans — enum / dataclass / named value.
- **Single writer** over arbitration — ownership is contract, not race.
- **Mechanical coverage** over curated lists — drift-proof.
- **Rename** over parallel names — canonicalize once, no aliases.
- **Migrate or regenerate** over dual-support — when an internal name, format,
  or contract changes, update every call site in the same pass and re-generate
  any persisted artifacts. No `old_name OR new_name`, no "v1 branch" in
  loaders.

Rule of thumb: *a senior engineer writing this codebase from scratch would ship
this line.* If not, refine until they would.

## Code discipline

Structural shapes the code should converge toward. They are still gated by the
Gating section and the Deletion test — adopt a shape when invariant pressure or a
genuinely separable subsystem justifies it, not speculatively. This section is
principle-only; the dated code-review / audit docs hold the concrete instances
against any given tree.

### Conditional and state discipline

A branch must earn its place by expressing one of:
- a mathematical/model case
- input or schema validation
- numerical safety
- an external library/data adapter boundary
- a rank-consistent distributed synchronization decision
- a true lifecycle phase

Do not use conditionals to compensate for late construction, ambiguous state,
optional collaborators, or mixed responsibilities.

Resolve run modes once into typed state:
- Use RunPlan / MechanismPlan / CalibrationPlan / ResumePlan objects.
- Do not repeatedly rederive feature predicates from raw config.
- After typed config construction, do not read the same section through raw dict helpers.
- Do not branch on trainer class identity; branch on explicit capabilities in a plan object.

Avoid ambiguous truthiness:
- Do not use truthiness for config values, paths, tensors, strings, aligned batch columns, or serialized state.
- Normalize at the boundary and use exact predicates: `is None`, `len(x) == 0`, enum states, or named methods.

Optional collaborators are boundary-only:
- Internal active training paths should receive required handles, no-op strategy objects, or separate callback implementations.
- If the same optional collaborator is checked more than once, resolve it earlier through a runtime binding object.

Do not represent multi-state algorithms with sentinels:
- Prefer enums, dataclasses, route records, typed snapshots, or strategy objects.
- Do not use optional local placeholders for algorithm routes.
- Example: a typed route record or plan object, not a constellation of
  `something = None` locals that later branches decode into a route.

Stateful side channels must be scoped:
- Use context managers or explicit context objects for temporary reward-wrapper state, sample propensities, replay metadata, and batch provenance.
- Set/clear lifetimes must be visible in one place.

### Distributed runtime discipline

DDP is not an exception to conditional discipline.

Distributed behavior must be expressed through a runtime/strategy/coordinator object.
Raw rank queries, collectives, barriers, broadcasts, and rank-local save/load checks
belong only in that layer (or the checkpoint coordinator / bootstrap), never scattered
through training logic.

Any rank-local condition that affects a collective, checkpoint, update, logging reduction,
or control-flow decision must first be converted into a rank-consistent decision through
gather/reduce/broadcast.

Rank-0-only work must use a cooperative API:
- all ranks enter the same synchronization protocol
- rank 0 performs the mutation/work
- success/failure is broadcast or reduced
- all ranks either commit the same state transition or fail together

Single-GPU and DDP should be separate strategy implementations, not scattered branches.

This is the same broad pattern used by PyTorch DDP, Accelerate, Lightning, TRL, and
Megatron: distributed concerns are real, but they belong in a strategy/runtime layer,
not scattered through research logic. The contract and invariants live in
DESIGN §14 (with the §6 update protocol, the §8 deterministic-fit contract, and
`distributed.py` as the sole collective surface) — read them before touching any
collective or rank-gated branch.

**Long-run operations:** `DDP_OPERATIONS.md` carries the operational
runbook (data-order determinism invariant, NCCL triage, SDC
playbook leveraging byte-determinism as the replay oracle) — read it before
launching or debugging multi-day runs.

**The frozen stack.** Distributed work is grounded in ONE concrete stack, not
an abstract capability space. The exact version pins are owned by DESIGN §28
(trl/transformers/torch/accelerate/datasets, plus vLLM and its torch-family
pins on the replay path), validated at import by `validate_pinned_versions`:
- Launcher: `torchrun` (exports `WORLD_SIZE`/`RANK` before Python starts;
  plain `python` for single-process entry points). Runtime strategy resolves
  from the live process group (`dist.is_initialized()` and `world_size > 1`);
  genuine pre-init decisions read launcher env directly at their owning site.
- LLM lifecycle (group init, gradient sync, dataloader sharding, mixed
  precision): Accelerate, owned via the TRL `GRPOTrainer` stack — never
  reimplemented or reached around.
- IRT-layer collectives: raw `torch.distributed` primitives confined to
  `distributed.py`, the sole collective surface. Accelerate's
  metric-convenience wrappers are NOT used for these (different padding/
  dedup/op semantics).
- Hardware contract: bf16-capable GPUs always, NCCL in production with
  1 GPU per rank; gloo only in multi-rank-on-one-GPU tests.
- Topology contract: one global process group, world size fixed for the
  process lifetime (a world-size change is the offline `rebalance`, never a
  resume-path re-key — DESIGN §16); no IRT-owned subgroups. Generation runs
  vLLM colocate/server as a TRL knob (DESIGN §18); the replay path requires
  vLLM-IS. The IRT layer is O(num_items), replicated, never sharded; a
  sharded policy backend must use SHARDED_STATE_DICT/DCP, and 32B/MoE is
  UNVALIDATED and out of experimental scope (DESIGN §19).
Reviews and designs must be grounded in this stack's actual behavior: when
unsure how a layer behaves, read the installed library source
(site-packages: torch / accelerate / transformers / trl) or its docs, and
for method semantics the research literature — never reason from a
remembered or generic version of either.

### Checkpoint and serialization discipline

Checkpoint loading must decode first, mutate second.
- Decode serialized dicts into typed snapshots.
- Validate schema, shapes, world size, item authority, and required fields before mutating runtime state.
- Do not interleave `"key" in state` probes with partial restoration.

Current research checkpoints should fail closed.
- Compatibility fallbacks are allowed only in named legacy adapters.
- Do not silently synthesize sentinel values that later consumers cannot process.
- If pending state says data exists, all required tensors must exist.

Save and load schemas must be paired:
- Prefer `Snapshot.from_runtime()` and `Snapshot.from_checkpoint()`.
- Avoid open-ended checkpoint dict assembly with unrelated optional inserts.

### Logging and diagnostics discipline

Metric production and metric sinks must be separate.
- Use metric collectors registered from the run plan.
- JSONL, Aim, TensorBoard, etc. should consume the same metric batch.
- Do not duplicate metric formulas across sinks.

Diagnostics must be explicit tasks.
- Reporting-only diagnostics may fail without killing training, but must return/log a typed `DiagnosticResult`.
- Broad `except Exception` is allowed only for reporting-only diagnostics or cooperative DDP failure boundaries, and must log traceback.

### Numerical safety discipline

Numerical guards are not hacks when they guard a real failure mode.
Keep and document:
- finite loss checks
- finite gradient checks
- finite parameter checks
- denominator guards
- empty tensor guards
- dtype/device checks
- clamp/log/softmax stability guards

For optimizer subroutines that can corrupt state:
- use transactional updates
- snapshot mutable parameters before the step
- roll back on non-finite loss, gradients, or parameters

### Complexity threshold

A lifecycle, orchestration, or hot-path function must be refactored before adding another branch if it has:
- nesting depth greater than 2
- more than roughly 7 conditionals
- repeated checks of the same collaborator/capability
- multiple mode flags controlling unrelated responsibilities
- both validation and mutation in the same branch cluster

Preferred refactor tools:
- plan object
- enum state
- typed snapshot
- strategy object
- collector
- coordinator
- context manager
- small adapter at the boundary

### Review checklist

Before accepting a conditional, ask:
1. What invariant does this branch protect?
2. Is this a real domain/math/distributed case, or construction uncertainty?
3. Could this state be resolved earlier?
4. Will every DDP rank take compatible collective paths?
5. Does this branch mix validation with mutation?
6. Is `None` representing absence, not-yet-initialized, disabled, legacy schema, or failure?
7. Would a typed object make the branch disappear without changing behavior?

## Architectural vocabulary

Use these terms with consistent meaning when discussing modules, refactors,
and gating decisions. Borrowed from Pocock's `improve-codebase-architecture`
(which derives from Ousterhout's *A Philosophy of Software Design*). Don't
drift into "service," "component," "API," "boundary" — they all mean
something specific elsewhere; these terms have load-bearing definitions
here.

- **Module** — anything with an interface and an implementation: a function,
  a class, a package, a vertical slice. Scope-agnostic.
- **Interface** — *everything* a caller must know to use the module: types,
  invariants, error modes, ordering guarantees, config knobs. Not just the
  type signature.
- **Implementation** — the code inside the module.
- **Depth** — leverage at the interface: significant behavior behind a small
  interface. **Deep** = high leverage / small surface (good).
  **Shallow** = interface ≈ implementation (avoid; see anti-patterns).
- **Seam** — where an interface lives; a place behavior can be altered
  without editing in place. Use this term, not "boundary."
- **Adapter** — a concrete thing satisfying an interface at a seam. *One
  adapter = hypothetical seam. Two = real seam.*
- **Leverage** — what callers gain from depth (less code, fewer mistakes).
- **Locality** — what maintainers gain from depth: change, bugs, knowledge
  concentrated in one place rather than scattered.

These terms shape three concrete checks:
- **Deletion test** (Gating): does removing the module concentrate or
  redistribute complexity?
- **Shallow-extraction anti-pattern**: extraction with no depth gain.
- **Single-adapter-seam anti-pattern**: extraction without a real second
  caller.

## Task-plan header template

Plans referencing this protocol open with:

```markdown
# <Task Title>

**Mission anchor:** <one sentence: what repo-level goal this pass serves —
the experiments, not the artifact; findings and review rounds are weighed by
IMPLEMENTATION IMPACT toward that goal, and a review round whose findings
all fall below that bar is convergence, not an invitation to keep polishing
the document>
**Protocol:** `coding_protocol.md` (this doc set's engineering protocol) applies.
**Trigger:** <external-review round N / bug report / run observation — include date>
**Gating:** <which criterion this meets — invariant pressure or separable subsystem — one line>
**Severity of bundled fixes:** <CRIT/HIGH/MED/LOW, or "mixed" with breakdown>
**Codex checkpoints:** #1 design consult (before implementation), #2 code review (before tests). #3 execute mode: <used for X / skipped — rationale>.
**Files modified:** <count + bullet list of paths, including new files / new tests>
**Estimated impact:** <LOC delta — e.g., "~30 lines across 3 source files + 1 new test (~40 lines)"; flag if any public API or config field changes>
```

These two header lines do double duty: they let Codex #2 scope its review
correctly, and they make scope drift detectable — if implementation doubles
the file count or LOC vs. the header, the pass has drifted and needs a
plan-stage check before continuing.

Task plans then fill sections 1–11 above.
