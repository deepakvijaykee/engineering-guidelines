# Engineering Protocol — Generalised

A portable, code-free statement of the engineering principles. It carries no
file paths, line numbers, symbol names, tool names, library versions, dates, or
incident labels — those rot, and a protocol that names them ages into fiction.
Only the principles remain, because only the principles stay true. Where a rule
below needs a concrete anchor (a repro trace, a stack version, a reference site),
that anchor lives in the project's own working notes, never here.

**The core rule: refinement, not accretion.** Fix the traced invariant failure;
remove or relocate fragile logic when that is the root cause; do not add defenses
for scenarios already ruled out by the caller, the launch model, or the types.
The default posture toward any change is *does this need to exist* — and toward
any existing thing, *does deleting it remove complexity*.

---

## 1. The governing rule — typed verification obligations

Every other rule is an instance of this one.

**Forward.** Each claim inside a decision carries an evidence *obligation typed by
the claim's kind*:
- quantitative claim ⇒ a measurement,
- code-state claim ⇒ the actual read,
- universally-quantified claim ("all callers", "every site", "only writer") ⇒ an
  enumeration,
- semantic / method claim ⇒ a derivation,
- design-shape claim ⇒ a precedent in a mature framework.

The decision is admissible only when each obligation is discharged with evidence
*of the matching type*. Substituting an available proxy — a reviewer's assertion,
a plausible declaration, a remembered fact — for the required type is the
shortcut, whatever it looks like. Because the typing comes from the claim itself,
this catches failure shapes no catalogue anticipates.

**Backward.** Every change re-opens the discharged obligations of whatever
depended on the changed element; they must be re-discharged before the change is
done. Sweeps and propagation passes are approximations of this.

**No claim without evidence.** "I think X," "X is probably," "X is never
overridden" are not statements — they are hypotheses pending verification. Verify
before writing, in code, comments, plans, and review replies alike.

---

## 2. Before you change anything

- **Restate the report concretely.** Turn a vague claim ("it breaks under
  concurrency") into an exact configuration, path, and observed failure. The
  vague form often masks a weaker claim than the concrete one. Act on the
  concrete form, not the framing.
- **Read the named code plus its immediate callers and callees.** Build the
  failure story end-to-end before drafting a fix; walk one failing path to the
  exact state at which it fires, not a category. When behaviour is surprising,
  read the history of the relevant lines — a recent change may have introduced or
  half-fixed it. The plan is a *consequence* of exploration, not a prerequisite
  for it; drafting first produces plans that act on phantom problems.
- **Identify who owns the invariant** before adding any validation, mutation,
  logging, metric, checkpoint state, or cache invalidation. Extend the owner;
  do not shadow it with a second writer.
- **Gate structural work** on demonstrated invariant pressure or a genuinely
  separable subsystem. Line count and aesthetics are never sufficient (see §7).

---

## 3. While designing

- Prefer direct calls, explicit arguments, and local pure helpers. Data flows
  through arguments and return values, not through instance scratch state
  consumed elsewhere by incidental call order.
- Keep state ownership single-writer and explicit. Ownership is a contract by
  type, rank, or lifecycle — never settled by a race.
- Keep dependency direction one-way and layering explicit. Orchestration, I/O,
  and operational logging belong to the outer/driver layer; the inner library of
  value objects and domain logic carries no operational side effects and never
  imports back toward the driver. No reach-through chains that thread across one
  object's internals to reach a third — a module depends on its collaborators'
  interfaces, not their guts.
- Add an abstraction only when it has **depth**: deleting it would redistribute
  real complexity across callers, not merely erase a pass-through. One adapter is
  a warning sign, not a seam.

**Define errors out of existence.** Before writing a validity check, ask whether
construction or lifecycle can make the invalid state unrepresentable. A cache
constructed *with* its model deletes the "is it present?" arm. A required key
indexed directly deletes the fallback default. An *optional* parameter that is
back-filled internally for a value its callers already hold is a *required* value
in disguise: trace the call sites — if every caller supplies it, make it required
(caller passes it, owner fails loud at the boundary), deleting both the default
and the back-fill. The decision is caller-traced, never shape-matched. Genuine
checks and defaults survive only for real external facts (file presence, user
config) and genuinely optional boundary parameters (a value derived from context,
a framework-signature optional).

**Design it twice.** For any new mechanism, sketch a second materially different
form and compare before committing; record the rejected form in one line. Force
divergence by generating each candidate under a distinct constraint — smallest
surface, maximum flexibility, optimised for the commonest call site, or through a
named paradigm (state machine, visitor, capability token). Candidates that all
sit on one axis are a sign of insufficient generation, not of convergence. Often
the second design deletes the apparatus the first one needed.

**Name the ceiling of a minimal choice.** A smaller-than-general implementation
carries an implicit validity boundary — the scale, cardinality, lifetime, or
assumption under which it stays correct. Left unstated, that boundary is an
invariant living in nobody's head that fails *silently* when crossed. So when you
deliberately pick the minimal form, make the boundary explicit — and prefer to
*enforce* it, not just describe it: where crossing would fail silently or
degrade, a guard that trips converts silent→loud and earns its line; where
crossing already fails loud, one line naming the limit at the site suffices. This
does double duty: the ceiling fails loud instead of silently, and the next reader
can tell *deliberate-minimal* from *incomplete* — and so does not "fix" it by
over-building.

---

## 4. While implementing

- **Reason wide, edit narrow.** Keep the *edit* scoped to the current claim —
  orthogonal finds are flagged, not folded in — but keep the *reading* wide. To
  know how a change propagates, build the real import and call graph for every
  symbol you touch — direct calls, string dispatch, registry or factory lookup,
  inheritance resolution, even unexecuted scripts — across the whole affected
  package, its tests, any offline oracle or validation script, and the installed
  source of any library whose behaviour is in question. A hand-written file list
  is a hypothesis to verify, never the boundary of your reasoning. The change
  re-opens the obligations of *every* consumer of the surface it touches —
  callers, tests, scripts, and the contract-bearing docs that describe it — and
  all of them are migrated in the same pass; cutting tests, scripts, or docs from
  scope is the incomplete-work pattern that ships a silent regression. When the
  wide read shows a ripple reaching a surface outside the intended edit set, stop
  and surface it — never silently widen the edit; silent scope expansion is the
  thrash pattern, and surfacing the ripple is the correct move.
- Do not preserve undocumented behaviour merely because it existed.
- Do not hide dependency or type problems behind runtime type-dispatch
  (`hasattr`/`getattr`/`isinstance`), inline imports, broad `try/except`, or
  canonicalisation layers for inputs that already have stable types.
- In numerical and distributed paths: preserve rank parity; reduce sums and
  counts, never pre-averaged means; cast before precision-sensitive arithmetic;
  and keep the hot path free of collectives, allocations, and host/device syncs
  unless they are load-bearing.

---

## 5. Evidence and rigor (every revision, not just the first draft)

- **No placeholder code.** A snippet in a plan is complete, or it is explicitly
  marked a sketch with the reason. Trailing ellipses and "rest unchanged" inside
  a code block are not acceptable without an out-of-scope marker; the reader must
  be able to treat the snippet as final.
- **Invariants are checked at every entry point, not asserted from one.** Before
  claiming "X holds," enumerate the callers, entry points, and public APIs
  through which the state arrives. A guarantee on one path is not a global
  invariant. Enumerate the call graph; do not extrapolate from a sample.
- **Effect analysis before handoff** — run the implementation-level trace for
  every behavioural claim, in prose or code, *before* any review round. Five
  traces:
  1. *Boundary arithmetic* — plug the actual constants into the formulas and
     compute the edge cases (a "one chunk ≡ non-chunked" claim dies the moment
     the real sizes force two chunks).
  2. *Type / state lattice* — enumerate every input kind a predicate can see
     (a native bool, a library bool, and a zero-dim tensor bool are three
     different things).
  3. *Temporal / lifecycle walk* — who touches this state before and after, in
     what order, from *every* entry point (a lazy singleton touched before the
     runtime initialises freezes the wrong value).
  4. *Cadence / gating map* — which sites run gated vs ungated, and does the new
     shape preserve each (one producer before a gate is a different contract from
     producers after it).
  5. *Framework precedent* — when the design shape exists in a mature framework,
     read its installed source or docs and cite how it solved the problem; do not
     re-derive a solved problem. This is mandatory for any invented mechanism
     (singletons, test seams, registries, override channels): if the proposed
     form does not appear in a mature framework, that absence is evidence
     *against* it — find what they do instead.
  A label is a claim: "failure-path-only collective," "runs once per step" — walk
  the happy path against it, because an implementer building from the label may
  reintroduce the exact fault it was meant to prevent. Labels inherited from a
  reviewer get the same walk as labels you wrote. Shallow contract-level
  reasoning produces review iterations; the trace is cheaper than the rounds it
  saves.

---

## 6. Guards — the discipline gate

Fluent generation defaults to the distribution's mode: defensive guards,
lazy-init fallbacks, presence probes, test seams. The gate selects the discipline
tail instead. Ask five questions, in order, of every check — one you wrote or one
a reviewer proposed (a finding's validity does not validate its proposed fix):

1. **Does it make the invalid state unrepresentable, or does it probe for it?**
   Centralising a compound presence-check into a named predicate still enshrines
   the optional state — restructure it out instead (§3).
2. **Does it guard a contract-excluded or producer-impossible scenario?** The
   contract owns the excluded ones (launch model, frozen stack, typed inputs).
   For the rest, enumerate the value's actual producers — a parser's output
   types, a typed CLI, a framework's return contract. An input no producer can
   emit needs no guard, regardless of how real the failure mode *feels*.
3. **Does failure stay loud — and is the check non-vacuous?** A check earns its
   line only by converting a *silent* failure (or a hang — the worst, on long
   runs) into a loud one, or materially improving the diagnosis of a *plausible*
   failure at the right time. Converting one loud immediate failure into another
   with a nicer message, for an input nobody writes, is cruft — let the natural
   failure speak. Any fallback-return or retry-later path that silently degrades
   a long run is itself the disease; retries need an explicit bound and a
   terminal state.
4. **Framework precedent** (per §5.5) — an invented mechanism absent from mature
   frameworks is evidence against itself.
5. **Does it delete more than it adds?** (§7)

The gate routes four ways: **restructure** the bad state out of existence (best);
**document** the contract and write no guard (for contract-excluded, or
already-loud, cases); **write no check** (producer-impossible); or — only when the
value is reachable *and* externally/human-produced *and* silently-wrong-without-it
*and* unrestructurable — **check once, at the boundary, loudly.**

Two standing corollaries: **one gate per axis** (two fields of one constraint are
one gate, not two), and **fail loud via an explicit raise, never a silent
assertion that can be stripped away.**

---

## 7. Deletion and accretion

- **Deletion test.** Imagine deleting the module. If complexity *vanishes*, it
  was a pass-through — do not extract. If complexity *reappears across the
  callers*, each re-implementing what it did, it was earning its keep — a real
  seam. A "yes, concentrates complexity" answer is the signal.
- **Two adapters make a seam.** One concrete implementation means the abstraction
  is hypothetical. Wait for the second genuine adapter before introducing the
  seam.
- **Net-deletion accounting.** Every integration round states what it *deleted*.
  A round that only adds — guards, predicates, fields, rules — is the accretion
  signature; justify it or reduce it. Accretion accumulates *across rounds*: one
  plausible guard or probe or seam added per fix, each defensible alone, is how a
  disciplined-looking sequence of passes still ends in bloat. Watch the running
  total, not the single diff.
- **One definition site per concept.** A schema, a decision, a formula, a
  validator is defined once and referenced everywhere else — in design documents
  as much as in code. Duplicated definitions *will* drift. Re-implementing a
  resolution the owning type already performs (its constructor, its factory) is
  the disease even when today's copy is correct.

---

## 8. Distributed discipline

Distributed behaviour is not an exception to conditional discipline — it is where
the discipline matters most, because its failures are hangs and silent
divergence.

- **Confine collectives and rank predicates to a runtime / strategy /
  coordinator layer.** Raw rank queries, collectives, barriers, broadcasts, and
  rank-local save/load checks belong only there, never scattered through the
  domain logic. Single-process and distributed are *separate strategy
  implementations*, not scattered branches inside one.
- **No rank-local condition may gate a collective.** Any rank-local fact that
  would affect a collective, a checkpoint, an update, a logging reduction, or a
  control-flow decision is first converted into a rank-consistent decision via
  gather / reduce / broadcast. The empty-or-degenerate check is derived from the
  *gathered consensus after* the collective, never from local state *before* it:
  a rank with no local data participates by sending a zero-count or null padding
  and reading the global result; the operation disables only when the global
  total is zero — a state all ranks agree on by construction.
- **Rank-restricted work uses a cooperative protocol.** All ranks enter the same
  synchronisation; the designated rank performs the work; success or failure is
  broadcast or reduced; every rank commits the same state transition or fails
  together.
- **Reduce sums and counts, not means.** Averaging before reduction corrupts the
  result.
- **Ground the design in the actual installed stack**, not a remembered or
  generic version of it. When unsure how a layer behaves, read its installed
  source or docs; for method semantics, the primary literature. The topology
  contract — how many process groups, whether the world size is fixed for the
  process lifetime, which communicators exist — is explicit and stated, not
  assumed.
- **Keep the hot path allocation-, sync-, and collective-free.** Diagnostics
  reduce once at log cadence, on-device; never per-step host syncs or
  collectives.

---

## 9. Numerical and checkpoint safety

- **Sanctioned numerical guards are not hacks** when they guard a real failure
  mode: finite-loss, finite-gradient, finite-parameter, denominator, empty-tensor,
  dtype/device, and clamp/log/softmax-stability checks. Keep and document them.
  Cast before precision-sensitive arithmetic; do not leave small-denominator math
  correct only by accident of the surrounding dtype.
- **Transactional updates around any subroutine that can corrupt state.**
  Snapshot the mutable parameters — *exactly the mutation surface, no wider* —
  before the step; roll back on non-finite loss, gradient, or parameter. The
  restore must run before any broadcast or persistence, so a failed step never
  propagates partial mutation.
- **Fail closed.** On numerical failure inside a fitting or calibration loop,
  abort loudly rather than warn-and-continue: stopping an inner loop while the
  outer loop proceeds over corrupted state is the silent-corruption path. When
  filtering or validation would change the data the caller parameterised, raise
  rather than silently falling back to unfiltered or default data — silent
  fallback here is experiment contamination.
- **Decode first, mutate second.** Checkpoint loading decodes serialised data
  into typed snapshots and validates schema, shapes, world size, authority, and
  required fields *before* mutating any runtime state. Do not interleave presence
  probes with partial restoration.
- **Save and load schemas are paired and single-sourced.** Persist named state
  verbatim from an explicit presence signal; never infer state, or "feature off,"
  from a key's presence or absence. An always-written key is read directly, never
  through a defaulting accessor. A "schema-only" empty state must round-trip as
  valid, not be dropped.

---

## 10. Testing

- **Every regression or parity test names its mutation** — the concrete change
  that would make it fail. A test whose failure cannot be provoked is decoration;
  a golden fixture captured *after* the change proves only equivalence to itself.
- **Deterministic fault injection at the exact failure line.** Never induce
  failure through extreme hyperparameters (brittle across library and hardware
  versions), and never through a step-one failure when the bug is about rollback
  *after* prior mutation. Prefer a stubbed routine with a call counter that trips
  on call *K*, or a direct override at the check boundary. Assert bit-identical
  state for a rollback, not approximate equality.
- **Parameterise over the real dispatch axes**, not a proxy that does not
  determine the branch, so no failure site is silently left uncovered after a
  later refactor.
- **Exercise the real shapes** the contract supports — non-contiguous and
  duplicate identifiers, ragged lengths — not only the convenient uniform case.
  Pin every seed where sampling occurs; no wall-clock or collection-order
  dependence. No test-only code paths in production. When a test encoded the old
  wrong behaviour, update it to the corrected behaviour rather than bending the
  fix to keep it green.

---

## 11. No backward compatibility (for code under active refinement)

Research code with no external users has no obligation to old checkpoints,
configs, import paths, or call sites. When a name, format, signature, or contract
changes:

- **Migrate every internal call site in the same pass.** Do not re-export the old
  name to keep imports working.
- **Regenerate persisted artifacts** rather than branching loaders on a saved
  version.
- **Delete the old field outright.** One name per config key or parameter; never
  `old OR new`.
- **Remove `is-None → old-default` shims** once the only callers passing the
  sentinel are themselves updated.

Two exceptions, each cited inline at the surviving code: a *named* long-running
experiment mid-flight where relaunching is expensive (remove the shim when the
run completes), and genuine *third-party version* handling across machines. "An
old script still imports the old name" is not an exception — fix the script in
the same pass.

---

## 12. Integration is atomic, verified, and swept

The unit of review is the *artifact set*, not the edit.

- **Atomic.** Multi-site edits are all-or-nothing: anchors re-checked against the
  *current* artifact, a failed anchor aborts the whole batch, and recovery re-runs
  the complete batch — never a follow-up carrying half the edits.
- **Verified.** After the write, re-read every edit. An edit, a coverage claim, or
  a stated rule is *done* only when re-read present in the artifact — never when
  *issued*. "Test N covers X" requires re-reading test N; a rule announced in
  prose but never landed is the canonical failure. Reviews launch only after
  verification — reviewing a half-integrated artifact produces phantom findings.
- **Swept — and the sweep is a *reading* pass, not a token search.** A search
  *locates* candidate sites; only reading the surrounding text as a reader
  *adjudicates* whether meaning, framing, and cross-references still hold. A
  search for the new token cannot see a stale *sentence* that uses no searchable
  token — the dominant escaped-defect class. Read, understand, address; never
  pattern-match a fix into place. Three levels: *cross-delta* (every concept
  changed this round located across all its reference sites, and the wider tree
  for exported names — a fix landed at one of two sites is a new contradiction);
  *intra-artifact* (sketches executed against the invariants in their own blocks,
  every coverage claim re-read against the current text, mirror cases of every
  asymmetric behaviour); and *full-set* (global integrity no delta view shows —
  counts, two-way symbol tables, cross-references, and consistency *across*
  artifacts, where one document's sentence contradicting another's decision is a
  finding wherever it lives).
- **N findings ⇒ N + M edits.** When a review returns *N* findings, the prior
  self-review missed those *N* and almost certainly adjacent ones of the same
  shape. Re-scan for the neighbours before declaring done. When the target is an
  anti-pattern *class*, define the scan by the *principle*, not a syntactic shape:
  enumerate every variant, trace each candidate at its call sites rather than
  judging it in one file, take no blanket "this flavour is fine" exclusion (that
  carve-out is exactly how the disguised variant slips through), and run a
  completeness pass until it returns nothing new. Sweep cross-cutting classes
  tree-wide, not one subsystem at a time.

---

## 13. Reviewing and structuring a change

- **Reproduction trace, concrete not hypothetical.** State the specific
  configuration and observed failure that demonstrates the problem *now*. Without
  it, the plan acts on a phantom.
- **No silent drops.** When an audit raises N items, every item gets an explicit
  disposition — *keep*, *skip* (with a category: defensive, hypothetical,
  intentional, premature, low-value, out-of-charter), or *subsumed by* (naming
  which). Tangential issues found mid-pass are deferred with a category and a
  location, not dropped. "It wasn't from this session" is not a category: context
  is fresh and the files are open — fix it now or record why not.
- **Classify every finding before editing** — real bug, hypothetical, already
  guaranteed, over-engineered, or out of scope — and act only on those that
  survive. A rejection is argued from merit (a concretely better solution you
  present, a refutation with evidence, or a named upstream invariant that already
  holds), never a silent dismissal and never "defending my version." A real
  pre-existing bug still gets fixed or explicitly deferred; its age is not a
  dismissal.
- **Acceptance criteria are observable behaviours**, one per kept fix. "Tests
  pass" does not say what behaviour was verified; if a criterion cannot be made
  observable through a test or run, restate it until it can.
- **The generative ask is standing.** Independent of whether a change is correct,
  ask whether a simpler, more elegant, more principled, or more robust form
  achieves the *same* behaviour — fewer moving parts, an existing seam reused, a
  guard deleted because an upstream invariant already covers it, a clearer
  ownership boundary. Actively look for it; propose it, or state explicitly that
  the current form is already the simplest principled one. A review round that
  only verifies the previous round's fixes is incomplete.
- **Review the full scope every round, not the delta.** Round-N findings are
  evidence the rest holds more of the same class; a delta-only pass structurally
  cannot surface them.
- **Do not prime the verdict.** Convergence is *observed* from a round that
  naturally returns nothing above residue — never requested, announced as final,
  or solicited as a phrase. A reviewer told to expect cleanliness lowers its bar.
- **Escalate a method-semantics doubt to the human owner**; never self-adjudicate
  what the method is supposed to compute.

---

## 14. Anti-patterns — hard no

A scannable index; each expands into a principle above.

- **Band-aids** — patching a symptom instead of the root cause.
- **Hacks** — runtime type-dispatch, inline imports, regex-registry completeness
  claims, canonicalisation layers for stable typed inputs.
- **Defensive cruft** — `try/except` swallowing real bugs; null checks duplicating
  a framework guarantee; over-validation at internal boundaries; tolerance
  widening to mask a numerical issue; guards for inputs no producer emits; vacuous
  checks that restyle an already-loud failure for an input nobody writes (§6.3).
- **Premature abstraction** — registries, plugin points, single-caller helpers,
  seams for a second implementation that does not exist.
- **Accretion disguised as preservation** — keeping an undocumented heuristic
  because it existed.
- **Backward-compatibility shims** — re-exports, renamed-field aliases, dual-name
  parameters, versioned branches in loaders, `is-None → old-default` fallbacks for
  inputs no caller omits (§11).
- **Assertions for runtime invariants** — use an explicit raise (§6).
- **Cooperating booleans / scattered inequalities** — a missing named type.
- **Required value disguised as optional** — a `None`-defaulting parameter
  back-filled for a value all callers hold; make it required (§3).
- **Overclaim comments** — a comment must cite the invariant that makes its claim
  true.
- **Bidirectional wiring hidden in a setter side-effect.**
- **Stacked redundant guards** — one gate per axis.
- **Reducing pre-averaged means** in a distributed reduction (§8).
- **Step-one or numerical-blowup failure-path tests** — use deterministic fault
  injection (§10).
- **Ownership settled by a race** — ownership is a contract by type, rank, or
  lifecycle.
- **Writing new code without finding the invariant's existing owner** — extend,
  do not shadow.
- **Choosing the update site before defining the quantity** — define the quantity
  precisely first; the site is then forced.
- **The same operation duplicated across branches** — lift it out.
- **Gating only the primary path** — every side channel for an invariant is gated.
- **Shallow extraction** — a module whose interface is nearly as complex as its
  implementation.
- **Single-adapter seam** — an interface for a hypothetical second implementation.

---

## 15. Principled-solution defaults

When choosing between approaches, prefer:

- **Deletion** over defense.
- **An upstream invariant** over a downstream check — trust the caller's
  guarantee; if it does not guarantee, fix it at the caller.
- **A typed object** (enum, dataclass, named value) over cooperating booleans.
- **A single writer** over arbitration.
- **Mechanical coverage** over a curated list — drift-proof.
- **A rename** over parallel names — canonicalise once, no aliases.
- **Migrate or regenerate** over dual-support.

Rule of thumb: *a senior engineer writing this codebase from scratch would ship
this line.* If not, refine until they would.

---

## 16. Conditional and state discipline

A branch earns its place only by expressing one of: a mathematical or model case,
input or schema validation, numerical safety, an external library/data adapter
boundary, a rank-consistent synchronisation decision, or a true lifecycle phase.
It may not compensate for late construction, ambiguous state, an optional
collaborator, or mixed responsibilities.

- **Resolve run modes once into typed state**, and have consumers read fields. No
  read-time re-derivation of the same predicate from raw config; no branching on
  an object's class identity; no reading the same config section through raw
  helpers after a typed object exists for it.
- **No ambiguous truthiness** on config values, paths, tensors, strings, aligned
  data columns, or serialised state. Normalise at the boundary and use exact
  predicates — an explicit none-check, an explicit length check, an enum state, a
  named method.
- **Optional collaborators are boundary-only.** Internal active paths receive
  required handles, no-op strategy objects, or separate implementations. A
  collaborator checked more than once should be resolved earlier into a runtime
  binding.
- **No sentinels for multi-state algorithms.** Use enums, dataclasses, route
  records, typed snapshots, or strategy objects — not correlated optional
  placeholders standing in for algorithm routes.
- **Scope stateful side channels** — temporary wrapper state, per-item metadata,
  provenance — with a context manager or an explicit context object, so set and
  clear lifetimes are visible in one place.
- **Complexity threshold.** Refactor a lifecycle, orchestration, or hot-path
  function *before* adding another branch once it exceeds shallow nesting, carries
  more than a handful of conditionals, repeatedly re-checks the same collaborator,
  mixes unrelated mode flags, or clusters validation with mutation. Reach for a
  typed plan, an enum state, a snapshot, a strategy object, a collector, a
  coordinator, a context manager, or a small boundary adapter.

---

## 17. Architectural vocabulary

Use these with consistent, load-bearing meaning; do not drift into "service,"
"component," "boundary," which mean specific other things elsewhere.

- **Module** — anything with an interface and an implementation: a function, a
  class, a package, a vertical slice. Scope-agnostic.
- **Interface** — *everything* a caller must know to use the module: types,
  invariants, error modes, ordering guarantees, config knobs. Not just the
  signature.
- **Implementation** — the code inside.
- **Depth** — leverage at the interface: significant behaviour behind a small
  surface. *Deep* (small surface, high leverage) is good; *shallow* (interface ≈
  implementation) is the extraction anti-pattern.
- **Seam** — where an interface lives; a place behaviour can be altered without
  editing in place.
- **Adapter** — a concrete thing satisfying an interface at a seam. One adapter =
  hypothetical seam; two = real seam.
- **Leverage** — what callers gain from depth: less code, fewer mistakes.
- **Locality** — what maintainers gain from depth: change, bugs, and knowledge
  concentrated in one place rather than scattered.

---

## Using this as a self-review walk

These principles double as a pre-handoff checklist. Walk every group below
against every changed artifact — source, tests, and contract-bearing documents —
*before* it is shared or committed. Depth scales with blast radius; *coverage*
never does: a one-line edit still answers every group, most in a single honest
"n/a, because…" line.

Reason each group with *named evidence* — what you read, traced, enumerated, or
derived — never a bare tick. Take the adversarial stance: actively try to
*construct* the violation (which input, which rank, which step count, which resume
point breaks this?) and report why the construction fails. Reason as the person
who owns the system's correctness and will debug it under load: for every line ask
which producer emits this input, which consumer reads this field, what this
failure looks like deep into a long run — and reject any line whose justification
needs a hypothetical instead of a producer.

Groups: evidence & precedent (§1, §5); ownership & layer (§2, §3); state & modes
(§16); branches earn their place (§16); checks are non-vacuous and their inputs
are real (§6); deletion & accretion (§7); the hacks ban (§4, §14); distributed
discipline (§8); numerical & checkpoint safety (§9); method fidelity (comments and
names match the spec's meaning; §13); tests (§10); effect analysis & propagation
(§5, §12); scope & honesty (§4, §13); one definition site (§7); comments serve a
context-free reader (below).

**Comments and messages serve a context-free reader.** They explain the technical
invariant self-containedly, for someone with no access to internal discussions,
plans, or session history. They cite the invariant, not the process that produced
it — never "the review decided…," never a finding label, never a date. References
point only to durable, tracked artifacts, never to an external library's line
numbers (they rot — state the behaviour and name the library). Deep domain
rationale lives with its owning module, not copied into every caller.

Iterate: generate → full walk → fix → full walk again, until a complete walk
returns clean. A fix re-opens every group that touches the changed element (§1,
backward direction). The walk's purpose is to find the violation you have not
imagined yet, not to complete a form. When any review catches a failure class no
group here names, amend the walk in the same pass that fixes the finding — it
grows from real failures, never from imagined hygiene.

**Closing question, every time:** would a senior engineer building this codebase
from scratch ship every line of this change — and is there a simpler, more
principled form that was actively looked for and not found?
