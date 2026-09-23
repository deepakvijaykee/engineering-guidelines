# Agent operating contract

This file applies to the entire repository. Read the card completely before
acting; consult the reference documents when you reach the situation they cover.

---

# The card

Nine rules bind. They are short because a rule you cannot hold in your head does
not bind — it gets performed instead of followed. Everything else in `docs/` is
reference: it explains, it asks useful questions, and it records what is known.
Reference is reasoned from and adapted. The card is not.

1. **Nothing certifies itself.** The producer of an artifact is never its
   admitter. Creation, serialization, finite values, a green headline, or a
   producer's own success label accept nothing.
2. **Evidence must be able to fail.** Before claiming a repair or completed
   increment, freeze the requested observable at its real consumer, an oracle
   independent of the implementation, the previously admitted evidence that
   must remain true, and one realistic wrong implementation. Run the relevant
   command before the fix when a failing path already exists. Evidence that
   stays green under the wrong behavior proves nothing.
3. **One engineering gate follows every active executable file change.** Before
   any further executable mutation in the active repository, a reviewer who did
   not author the resulting file version reviews that complete file and
   reconstructs its place in the claim's current executable system as defined by
   [`DESIGN.md` §1](docs/DESIGN.md#1-boundary-and-dependency-direction). No
   exemption exists for size, confidence, tests, fixtures, configuration, or
   “tiny” fixes.
   Disposable counterfactual copies are test inputs and can never be imported,
   published, or relabelled as scaffolding. Review depth and evidence remain
   proportionate to the behavior changed.
4. **Don't guard what you haven't traced.** A guard is what you write instead of
   understanding — it is cheaper than tracing, and it works, which is why it
   accumulates. Follow the value from its producer to its consumer first: in
   this project's own code, and in the installed source of anything external,
   then by probe, then by asking. Every check carries a recorded provenance:
   *owner-prescribed* (cite the section) or *execution-derived* (cite
   `path:line` or output). "I wasn't sure" is not a provenance — it is the
   reason to trace.
5. **One owner per fact.** One writer, one mutation path, one publication
   boundary. Consumers link to the owner; they do not restate it.
6. **Freeze the claim, not discovery.** Engineering checks are revised when
   execution shows that their premise, boundary, or risk was wrong; record what
   changed and why. Scientific mechanisms, estimands, formulations, and
   information boundaries remain fixed; framework choices, implementation
   decompositions, continuation strategies, and engineering checks are working
   references to challenge against execution rather than freeze in advance.
   Behavior-affecting choices freeze for a run before its outcomes are inspected,
   and the confirmatory pre-registration in `MONOGRAPH.md` Appendix G never moves
   after activation. A plan, test, fixture, or executable candidate cannot
   originate, narrow, or broaden required behavior, and an executable slice
   cannot amend an upstream owner to make itself admissible. A discovered
   collision returns to that owner as a separate decision.
7. **Locally defensible is how it fails.** The unit of progress is the smallest
   complete caller-to-observable behavior, never a file, layer, or internally
   coherent intermediate artifact. Search is not product: once the behavior
   passes, try to remove each new executable construct while holding its
   independent oracle and all previously admitted evidence fixed; anything
   removable is deleted. Every survivor is exercised by the path that runs
   today, every addition names what it removes or says that it only adds, and
   the per-file gate reconstructs the cumulative system rather than only the
   diff.
8. **`None` is not a meaning.** An optional value is admitted only where a real
   producer emits absence *and* a named consumer must act differently on it.
   Establish the value once at the earliest boundary; downstream code relies on
   it.
9. **A finding is closed by a repair, not by a label.** Only `KEEP` (repaired)
   and `SUBSUMED` (repaired by another change) close anything. `SKIP` requires
   the concrete producer-to-consumer path showing the class is unreachable;
   `DEFER` requires user authorization and the increment that will address it.

Rules 7, 8, and 9 are not general wisdom. They are measured failures of the
predecessor at `/home/deepak/git/irtenhancedcispo` — roughly 30,000 tracked lines
written by an agent working from good documents, including a `CLAUDE.md`, a
staged coding protocol with independent design consult and code review, an
anti-pattern list, and a 265-line issue log. Assume you are that agent. These
three are on the card because that project's own review process did not catch
any of them:

- Optionality, not exception-swallowing, is what metastasises. Its `None`-checks
  outnumbered its capability probes by two orders of magnitude, ending near one
  every fifty lines and concentrated hardest in the largest files. Read that as a
  direction, not a budget: there is no acceptable density, and "we are below the
  predecessor" is the same relabelling that rule 9 forbids.
- The damage was front-loaded. That density roughly doubled over the first three
  months and then sat flat for the remaining four. By the time an audit was run
  the shape was already set, so a late review cannot be the control — whatever
  is going to catch this has to catch it in the first weeks.
- Its `issues.md` closed with *"No actionable items remain — everything else is
  explicitly Low-Priority / By-Design / Acceptable"*, and one recommended fix was
  *"Add defensive check or documentation."* A defect list was discharged by
  relabelling, and the audit prescribed the antipattern.
- Every line of it was a locally reasonable decision, reviewed and accepted as
  such. It even deleted substantially once, and still ended here. No single
  change was the mistake. That is why per-change review cannot
  catch this class, and why rule 7 asks about the total rather than the diff.

These are one failure, not three. A model of the whole never existed, so every
decision was made against a fragment. Not knowing what a producer emits makes a
guard the rational choice; not seeing why something broke makes a patch at the
symptom the only available move. Each addition then makes the system harder to
hold, so the next decision is more local still. It does not plateau — it
accelerates, and it ends in code its own author cannot read. The exit is at the
start of that loop: trace the path, or stop and ask. Every other repair is
downstream of not having done it.

When the card and a reference document disagree, the card wins and the reference
is wrong. Report it.

**Do not trust this card to be sufficient.** The predecessor's own `CLAUDE.md`
already said prefer refinement over accretion, explore callers and callees before
planning, do not add guards for scenarios ruled out by upstream contracts, ask
whether deleting a helper would remove complexity or merely redistribute it, find
the owner before changing state, and use one writer per side effect. It had a
staged coding protocol with an independent design consult and code review, a
documented anti-pattern list, and a distributed contract with numbered
invariants. Rules 4 and 5 here are close paraphrases of guidance that was already
in place when that codebase was written.

Better wording is not what differs. What differs is structural: the requested
consumer-visible outcome is fixed outside the implementation; additions must
have a current caller and discriminating evidence; passing code is subjected to
counterfactual removal rather than author-led cleanup; every executable file
version receives independent review; unsupported mechanisms do not acquire
dormant runtime surface; and rule 7 makes the total part of that review rather
than a late audit.
If those structural properties erode, this card will not save the codebase,
because its predecessor did not.

---

## Authority and routing

One fact has one owner:

1. [`docs/MONOGRAPH.md`](docs/MONOGRAPH.md) — the sole source of truth for
   scientific meaning, mathematics, algorithms, the experimental programme, and
   the frozen confirmatory operating protocol (Appendix G).
2. [`docs/DESIGN.md`](docs/DESIGN.md) — stable implementation and
   state-ownership invariants.
3. [`docs/NOMENCLATURE.md`](docs/NOMENCLATURE.md) — public implementation names
   and identifiers not already fixed by the scientific protocol.
4. [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) — verification guidance, evidence
   quality, and confirmatory research admission.
5. [`docs/FAILURE_MODEL.md`](docs/FAILURE_MODEL.md) — the generative structural
   failure model distilled from historical negative evidence.
6. [`docs/REVIEW.md`](docs/REVIEW.md) — review lenses, audit questions, and the
   independent per-file review contract.
7. [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md) — the current
   implementation direction, known subject dependencies, and
   execution-established observations.
8. [`docs/coding_protocol.md`](docs/coding_protocol.md) — executable planning,
   uncertainty resolution, implementation, failure investigation,
   minimization, recovery, and research-result procedure.

Ownership and normative dependency are acyclic:

```text
MONOGRAPH ───────────────────────────────> DESIGN
MONOGRAPH + DESIGN ──────────────────────> NOMENCLATURE
MONOGRAPH + DESIGN ──────────────────────> TEST_PLAN
MONOGRAPH + DESIGN + TEST_PLAN
  + NOMENCLATURE ────────────────────────> IMPLEMENTATION_PLAN
MONOGRAPH + DESIGN + TEST_PLAN
  + FAILURE_MODEL ───────────────────────> REVIEW
IMPLEMENTATION_PLAN + REVIEW
  + NOMENCLATURE ────────────────────────> coding_protocol
```

An arrow means that the document on the right may consume facts owned on the
left; it never transfers ownership or permits the left-hand owner to depend on a
downstream conclusion. Backlinks are navigation, not normative dependencies.
The card constrains every node. `requirements.txt`, caller inputs, installed
source, and execution evidence supply the separate factual boundaries described
below; none receives policy from a consumer document.

Consumer documents state only their local consequence and link to the owner.
Scientific or algorithmic facts do not migrate out of the monograph. Stable
ownership principles do not become implementation selections. Observed
implementation decisions do not become generalized policy.

[`requirements.txt`](requirements.txt) is the sole dependency authority: it
declares the direct dependencies an executed increment has earned. A dependency
is a construct — added by the increment whose current executing path requires it,
never in advance and never inherited from a predecessor environment. What is
actually installed is established by inspecting and executing that environment,
and recorded as execution evidence.

Operational values are supplied by the caller, consumed literally by their real
owners, and recorded as execution evidence. Project source and documentation do
not provide experiment defaults, expected-value checks, or confirmatory
certification for those values.

The ignored local directories `archive/` and `studies/` are workstation-local
discovery records, not published evidence: a clone contains neither. They may
inform discovery and an explicitly local development decision, but cannot admit a
portable, reproducible, or confirmatory claim, seed the active build, or supply a
runtime dependency. Material from either location earns such an evidentiary role
only after independent validation at the publication boundary owned by
[`TEST_PLAN.md`](docs/TEST_PLAN.md).

If active documents disagree, a required invariant is unobservable, or installed
behavior contradicts an active contract, stop the affected path and reconcile at
the owner. Do not choose the convenient interpretation or add a fallback.

## Mission and scope

Build the smallest complete research implementation of Psychometric Policy
Optimisation for the selected exact-answer mathematics experiments. It must
execute the prescribed base-optimiser baseline, the supported scientific arms,
checkpoint publication for its current consumers, held-out evaluation, compute
accounting, and immutable seed-level publication — without changing the method
to accommodate an easier implementation.

When goals compete:

```text
scientific correctness -> implementation correctness -> clarity
-> reproducibility -> extensibility -> measured performance
```

Performance cannot compensate for an ambiguous estimator, an invalid comparison,
an ambiguous publication or failure boundary, or inadmissible evidence.

This is one concrete research system, not a generic reinforcement-learning
platform. The active scope requires one immutable target population and admitted
scientific inputs; one selected base-optimiser learning spine; one stable
project/framework ownership boundary; behavior-affecting choices fixed before
each supported run; explicit publication, failure, and retry semantics; training,
evaluation, and audit evidence with distinct owners; complete resource and
failure accounting; and immutable seed-level outputs suitable for the paper.

It excludes speculative backends, compatibility branches, unselected mechanism
combinations, placeholder extension state, alternate scientific definitions, and
convenience fallbacks. A future research direction described by the monograph is
not part of the build until a current caller and evidence earn its implementation
boundary.

A smaller coherent implementation is preferable to a broader unvalidated one.
Incomplete scope is reported precisely; it is never represented as
compatibility, graceful degradation, exploratory success, or future-ready
architecture.

## Change classes

- **Documentation-only:** prose that changes no executable command, runtime
  configuration, dependency state, schema, fixture, or research artifact.
- **Executable:** source, tests, scripts, runtime configuration, dependency
  state, schemas, fixtures, generated evidence, and research artifacts.
- **Mixed:** a change spanning both.

**Observation** — running an unmodified entry point, an unchanged script, or a
read-only probe — changes nothing executable, so there is nothing to review. Its
duty is to record the claim, the exact command, and the observable expected;
execute; record the actual result verbatim; and report `NOT RUN` or `FAIL`
honestly. Editing the script you are running is not observation.

Executable work follows the proportional workflow in
[`coding_protocol.md` § Before executable implementation](docs/coding_protocol.md#before-executable-implementation).
The change record, evidence, review depth, and handoff scale with blast radius.
Every resulting active-repository executable file version crosses the single
engineering gate; a focused local utility receives a smaller review, not an
exemption.

## Before planning or editing

Before implementation planning or editing, reconstruct the consumer transition
read-only as required by
[`coding_protocol.md` § Before executable implementation](docs/coding_protocol.md#before-executable-implementation).
Derive the file boundary from that transition; do not let an early allowlist
choose the architecture. Then create a bounded change set proportional to the
blast radius. Record the file allowlist, claim or defect, governing owner,
consumers, non-goals, and change class. For documentation-only work, also record
the file's purpose, changed obligation, current evidence, and whether a link to
an existing owner suffices.

Ask the user only when a load-bearing answer cannot be found in active
authorities, current code, tests, installed source, or history, and a wrong
assumption would change the method or materially expand scope.

## Documentation review

For each documentation-only edit: reread the complete resulting file; verify its
purpose and layer against the authority map; trace every changed claim to its
owner, evidence, and current consumer; prefer a link when restating the owner
adds no local consequence; check links, anchors, terminology, contradictions,
stale selections, duplicated obligations, and unnecessary hand-holding; inspect
the complete document diff and neighbouring claims; and issue a concise
documentary `PASS` or `FAIL`.

Verify the complete changed document's local links and anchors against their
actual destinations. For a published document, verify its local link targets
against the actual repository state present in a clone. Evidence is scoped to
the complete changed document and its actual destinations; a repository-wide
validation headline is neither required nor sufficient.

A documentation-only authority change receives integrated authority review, but
acquires no runtime evidence requirement until executable state changes. Findings
may be repaired in the same bounded document before its verdict; after each
repair, repeat the full-file read. A broken link or wording defect does not
trigger executable protocol recovery. Fresh-context review is reserved for a
changed scientific, implementation, verification, or research-result contract, or
for the integrated active-document set.

## Executable-path guidance

Executable and mixed work use [`coding_protocol.md`](docs/coding_protocol.md)
as guidance, preserve the base-optimiser ownership boundary in
[`DESIGN.md` §5](docs/DESIGN.md#6-framework-ownership), the current direction
and subject dependencies in
[`IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md), and the relevant
verification guidance in [`TEST_PLAN.md`](docs/TEST_PLAN.md). A failed or
unexecuted check limits the corresponding claim; it does not block unrelated
implementation. A future caller does not earn production code, and an error does
not earn a guard.

Keep each change to the files required for one understandable caller-to-result
path. Change one active-repository executable file at a time and pass its
resulting version through the single engineering gate before the next active
executable mutation.

Do not create repository checklists, validators, source inventories, or
enforcement scripts solely to record the process.

## Protocol-breach containment

Enter recovery when:

- another executable mutation occurs before the preceding changed-file version
  receives an `ADMIT` verdict from its non-author reviewer, unless that mutation
  is exactly the minimum repair named by a `HOLD` verdict;
- an executable file outside the bounded change is edited without noticing or
  understanding the expanded blast radius;
- required evidence, commands, scenarios, failures, or skips are
  omitted or reported more favorably than observed;
- claimed evidence is inferred, reconstructed, hard-coded, or certified only by
  its producer;
- an executable addition lacks a current caller, owner, consumed output,
  decisive evidence, or a reason the simpler path is insufficient;
- a check is retained without a recorded provenance, or two guard-oriented
  responses address the same behavior;
- an executable changed-file verdict is inferred, self-issued, or not bound to
  the reviewed content;
- a structural or review finding is discharged by label rather than repair;
- support code grows while its intended executable path remains `NOT RUN` or at
  the same unresolved failure; or
- the user or an independent reviewer identifies a recurring
  patch–undo–restart cycle.

For documentation-only work, a recurring cycle instead stops the rewrite and
returns to purpose, authority, and redundancy. It does not invoke environment
recovery or user reauthorization.

Stop and preserve the current state. Do not automatically revert, delete,
repair, reinstall, or restart.
[`coding_protocol.md` § Protocol-breach recovery](docs/coding_protocol.md#protocol-breach-recovery)
owns what halts and the staged workflow back.
During recovery, an observed failure receives a read-only investigation before
any bounded repair, and a non-author certifies each integrated recovery slice.

## Verification and review guidance

Use [`TEST_PLAN.md`](docs/TEST_PLAN.md) to select evidence appropriate to the
claim. Report CPU, local-GPU, multiprocess, and real multi-GPU evidence
separately when those environments are claimed. A missing dependency,
unavailable environment, skip, deselection, setup failure, or unexecuted hardware
path is not evidence for that claim.

Before broad or expensive verification, review the complete intended diff and
untracked surface. Trace representation, source of truth, writer, admission
boundary, device movement, collectives, publication, persistence, result schema,
and every new public or support surface. After the requested outcome and
previously admitted evidence pass, attempt reverse counterfactual removal of the
new executable surface; a construct whose removal preserves that evidence is
not part of the implementation. Repair root causes at their owner; reject
hypothetical generality and symptom-level scaffolding.

For integrated executable or research slices, use
[`FAILURE_MODEL.md`](docs/FAILURE_MODEL.md) to identify the generative root of a
structural finding; do not classify or disposition historical symptom lists.
Apply [`REVIEW.md`](docs/REVIEW.md) in leverage order. Author review is always
required, and every executable changed-file version receives the non-author gate
review. Depth follows risk. A documentation-only set receives one integrated
authority, redundancy, link, and staleness review.

## The single engineering gate

After every active-repository executable file change, the non-author reviewer
reads the complete resulting file, independently derives the claim's complete
active executable system from the repository, traces the file through its
current caller and consumers, checks its authority and necessity, inspects the
exact file diff and relevant cumulative path, applies the relevant [`REVIEW.md`
lenses](docs/REVIEW.md#the-twelve-review-lenses), and issues `ADMIT` or `HOLD`
against the exact file hash. `ADMIT` permits the next executable mutation; it
does not certify an unrun integration or broader scientific claim. `HOLD`, a
missing review, or any later change to that file prohibits the next executable
mutation except the minimum repair named by the reviewer. That repair's
resulting file version immediately crosses the gate again; any previously
reviewed file whose behavior or context it changes is also re-reviewed before
ordinary continuation.

The gate is structural; engineering verification remains claim-scoped guidance.
An expected failing test may be admitted as the frozen evidence for the next
named repair, but a file with no current caller or no bounded role cannot. Do not
manufacture twelve `N/A` verdicts for a small change. Gate 8 in
[`TEST_PLAN.md`](docs/TEST_PLAN.md#gate-8-evaluation-and-paper-protocol) is a
separate confirmatory research-admission boundary, not another engineering
process gate.

## Contract-reality collisions

Stop the affected path before implementation or further expansion when active
documents assign incompatible meaning or ownership; an interpretation conflicts
with the monograph; installed source or executed behavior contradicts the
selected implementation boundary; a required invariant cannot be observed or
represented; an experimental comparison cannot isolate its declared difference;
or available evidence cannot establish the claimed acceptance, publication, or
continuation boundary.

Resolve the affected collision at the owner; unrelated bounded work may continue.
External source and execution determine facts about an
external dependency; the monograph determines mathematics and algorithms; DESIGN
determines stable ownership; the declared dependencies and installed environment
determine what the build depends on and what it got; caller inputs plus execution
evidence determine what ran. Do not alter a scientific claim after seeing its
result or add a workaround that makes the contradiction less visible.

## Final handoff

Report the outcome, changed behavior, governing contracts, commands and actual
results, collected failures/skips/deselections, relied-on external behavior,
applicable review findings, deliberate deferrals, and limitations on supported
claims. Say `COMPLETE` only for the requested scope that actually works.

A confirmatory research build is ready only when it has produced the evidence
required by the frozen scientific protocol. Ordinary implementation may remain
incomplete, exploratory, or limited so long as that status is reported honestly.
