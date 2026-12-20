# Coverage map

This file shows that every normative unit of the source corpora under
`sources/` has an explicit disposition in the distilled guidelines. A unit is
a rule, principle, antipattern, review lens, or procedure step. Nothing here is
normative: the rules live in `core.md` and `packs/`, the procedures in
`procedures/`, and the reasons in `ledger/lessons.md`.

Each row gives the unit's section or ID in its source file, a paraphrase of at
most fifteen words, and exactly one disposition:

- `kept: <IDs>`: covered by the cited rules.
- `procedure: <name>`: covered by the workflow skills or `independent-reviewer`
  (note: historical rows below cite `engineer-closed-loop-changes`, later
  merged into `swengstack`; `orchestrate-closed-loop-work`, renamed to
  `orchestrate-work`; and `tools/structure_metrics.py`, retired in favor of
  standard linters/typecheckers and `core-8`).
- `project-specific: <what>`: belongs to one project's science, method,
  framework version, or machine.
- `dropped: <reason>`: deliberately not carried. Units that are general but
  not adequately covered are marked `dropped: not carried` or
  `dropped: only partly carried` and point to the **Gaps** section.

A parenthetical "see Conflict N" means the unit contradicts the new guidelines
in some way; the **Conflicts** section explains how.

## Rule identifiers

| ID | Location |
|---|---|
| `core-1` … `core-10` | the numbered rules in `core.md` |
| `core-intro` | `core.md` preamble: core wins over packs; report conflicts |
| `core-why` | `core.md` § Why these rules exist |
| `core-P` | `core.md` § Proportion and honesty, first paragraph (depth follows risk; no process artifacts) |
| `core-H` | `core.md` § Proportion and honesty, handoff paragraph (report honestly; `COMPLETE` only when the path works) |
| `core-W` | `core.md` § Project specs and loaded packs (project specs own domain meaning) |
| `G1`–`G31` | `packs/general.md` |
| `L1`–`L27`, `L-pre` | `packs/llm-training.md` rules and its preamble (version-specific facts live in project notes) |
| `R1`–`R22` | `packs/rl-training.md` |
| `E1`–`E19` | `packs/research-evidence.md` |

## Scope

Enumerated unit by unit below:

- `sources/psychometric-rl/AGENTS.md`; `docs/FAILURE_MODEL.md`, `docs/REVIEW.md`,
  `docs/coding_protocol.md`, `docs/DESIGN.md`, `docs/TEST_PLAN.md`;
  `archive/active-antipattern-catalogue-2026-07-28.md`,
  `archive/active-ddp-operations-2026-07-28.md`
- `sources/home-claude/engineering-protocol.md`
- `sources/irtenhancedcispo/docs/redesign/LESSONS.md`, `ANTIPATTERN_CATALOGUE.md`,
  `GENERALIZED_AUDIT_RULES.md`, `DDP_OPERATIONS.md`; `CLAUDE.md`;
  `.claude/skills/*` and `.claude/hooks/*`
- `sources/minilab/docs/agent_principles.md`, `sources/minilab/CLAUDE.md`
- `sources/home-codex/skills/*` (all three skills, their references, and agent
  metadata)
- `sources/reinforce-plus-self-hints/docs/operating-guidelines.md`
- `sources/one-layer-deeper/research/CLEAN_ROOM_START.md`

Not enumerated here, so not yet covered by this map:
`sources/psychometric-rl/docs/IMPLEMENTATION_PLAN.md`, `docs/NOMENCLATURE.md`,
`IMPLEMENTATION_PROMPT.md`, `WORKFLOW_CONTINUITY.md`, `archive/README.md`;
`sources/irtenhancedcispo/docs/redesign/DESIGN.md`,
`docs/redesign/coding_protocol.md`, `docs/coding_protocol/` (protocol, prompt,
exemplars), `docs/ddp_contract.md`, `docs/design_decisions.md`,
`docs/code_review_2026_06_16_root_cause_structural_audit.md`, `issues.md`,
`code_review.md`; `sources/reinforce-plus-self-hints/docs/derivation-craft.md`.
Most of these are project plans, prompts, or long protocol variants whose
general content repeats units mapped below. The guarantee of this map extends
only to the enumerated files; the others need their own pass.

## Summary

911 units across 30 source files or directories:

| Disposition | Units |
|---|---|
| `kept` | 538 |
| `procedure` | 195 |
| `project-specific` | 53 |
| `dropped` | 125 |

Of the 125 dropped units, 58 are general units that are not, or only partly,
carried; they point to the 20 entries in **Gaps**. The other 67 were dropped
deliberately (ceremony that proved counterproductive, tool-specific mechanics,
superseded vocabulary, or detail below the rule set's bar). **Conflicts** lists
16 places where a source unit contradicts the new guidelines.

---

## sources/psychometric-rl/AGENTS.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Card preamble | Nine short binding rules; everything else is reference to reason from. | kept: core-intro |
| Card rule 1 | Producer never admits its artifact; creation, finiteness, green labels accept nothing. | kept: core-3 |
| Card rule 2 | Freeze observable, independent oracle, prior evidence, wrong implementation; run failing path first. | kept: core-1, core-2 |
| Card rule 3 | Non-author reviews every executable file version before the next mutation; no exemptions. | kept: core-3 (see Conflict 1) |
| Card rule 3, disposable copies | Counterfactual copies are test inputs, never imported or relabelled as scaffolding. | procedure: engineer-closed-loop-changes |
| Card rule 4 | Trace producer to consumer before guarding; every check records its provenance. | kept: core-4 |
| Card rule 5 | One writer, one mutation path, one publication boundary; consumers link. | kept: core-5 |
| Card rule 6 | Freeze science and claims; revise engineering checks on evidence; plans cannot redefine behavior. | kept: core-1, core-10, E1 |
| Card rule 7 | Progress is a caller-to-observable path; delete removable constructs; review the total. | kept: core-7, core-8 |
| Card rule 8 | Optional only where a real producer emits absence and a consumer differs. | kept: core-6 |
| Card rule 9 | Only repair closes findings; skip needs unreachability trace; defer needs user approval. | kept: core-9 |
| Evidence: optionality metastasises | None-checks dominated; no density is acceptable; "below predecessor" is relabelling. | kept: core-why, core-8 |
| Evidence: damage front-loaded | Density set early; a late audit cannot be the control. | kept: core-why, core-8 (see Conflict 16) |
| Evidence: relabelled issue log | Issue log closed by relabelling; audit prescribed "add a defensive check". | kept: core-why, core-9 |
| Evidence: locally reasonable accumulation | Every change reasonable and reviewed; per-change review cannot catch the total. | kept: core-why, core-8 |
| One-failure synthesis | No model of the whole makes guards and symptom patches rational; trace or ask. | kept: core-why |
| Card over reference | Card wins over reference documents; report disagreements. | kept: core-intro |
| "Do not trust this card" | Predecessor had similar wording; only structural properties differ. | kept: core-why |
| Authority graph | Each fact has one owning document; acyclic normative dependency between documents. | kept: core-5, core-W |
| Consumer documents link | Consumer documents state only local consequences and link to owners. | kept: core-5 |
| Dependency authority | A dependency is added only by the increment whose executing path needs it. | kept: core-7, L2 |
| Operational values from caller | Source and docs supply no experiment defaults or expected-value checks. | project-specific: confirmatory-run protocol (see Conflict 6) |
| Local archive and studies | Workstation-local records cannot admit portable or confirmatory claims. | dropped: not carried — see Gap 8 |
| Collision stop | On authority conflict or unobservable invariant, stop the path; add no fallback. | kept: core-10 |
| Mission | Smallest complete implementation of the project's method and experiments. | project-specific: psychometric policy optimisation programme |
| Goal priority order | Science, implementation correctness, clarity, reproducibility, extensibility, then performance. | project-specific: that project's mission ordering |
| Scope exclusions | No speculative backends, compatibility branches, placeholder state, convenience fallbacks. | kept: core-7, G15 |
| Honest incomplete scope | Smaller coherent build preferred; incompleteness never presented as compatibility. | kept: core-H |
| Change classes | Documentation-only, executable, and mixed change classes. | dropped: taxonomy; proportion is stated directly in core-P |
| Observation | Running unchanged code needs no review; record command and literal result. | kept: core-2 |
| Before planning or editing | Reconstruct consumer transition read-only; derive files from it; record claim and owners. | kept: core-1, G2 |
| When to ask the user | Ask only when a load-bearing answer is unfindable and a wrong guess matters. | kept: core-4 |
| Documentation review | Reread whole document; trace changed claims to owners; prefer links; check staleness. | kept: G21, core-5 |
| Documentation link checks | Verify local links and anchors against their actual destinations. | dropped: documentation mechanics below the rule set's bar |
| Fresh review for documents | Fresh-context review only for changed contracts or the integrated set. | dropped: documentation-process detail |
| Claim-limited failures | A failed or unrun check limits its claim; unrelated work continues. | kept: core-10 |
| Future caller, error earn nothing | A future caller earns no code; an error earns no guard. | kept: core-7, core-4 |
| One executable file at a time | Change one file and gate its version before the next mutation. | kept: core-3 (see Conflict 1) |
| No process artifacts | No repository checklists, validators, or inventories to record process. | kept: core-P |
| Breach triggers | Unreviewed mutation, favorable reporting, self-issued verdicts, label closures trigger recovery. | kept: core-2, core-3, core-9 |
| Breach: support grows while NOT RUN | Support code growing while the target path stays unexecuted is a breach. | dropped: not carried — see Gap 4 |
| Breach: two guard responses | Two guard-oriented responses to one behavior trigger recovery. | dropped: not carried — see Gap 4 |
| Breach: patch–undo cycle | A recurring patch–undo–restart cycle triggers recovery. | procedure: engineer-closed-loop-changes |
| Breach: stop and preserve | Stop and preserve state; never auto-revert, delete, reinstall, or restart. | dropped: not carried — see Gap 4 |
| Documentation cycle | A recurring rewrite cycle returns to purpose, authority, redundancy. | dropped: documentation-process detail |
| Evidence rungs | Report CPU, GPU, multiprocess, multi-GPU separately; skips are not evidence. | kept: core-2 |
| Pre-verification diff review | Review the complete diff and untracked files before expensive verification. | kept: core-3, core-8 |
| Reverse counterfactual removal | After evidence passes, remove new surface; removable constructs are not implementation. | kept: core-7 |
| Repair at owner | Repair roots at owners; reject hypothetical generality and symptom scaffolding. | kept: core-9 |
| Review routing | Use failure roots and review lenses in leverage order; depth follows risk. | procedure: independent-reviewer |
| Single engineering gate | Reviewer reads whole file, derives system, issues ADMIT or HOLD on exact hash. | procedure: independent-reviewer |
| HOLD permits minimum repair | HOLD permits only the named repair; affected files are re-reviewed. | procedure: independent-reviewer |
| No ritual N/A | Do not manufacture twelve N/A verdicts for a small change. | kept: core-P |
| Gate 8 separate | Confirmatory research admission is separate from the engineering gate. | project-specific: psychometric-rl confirmatory protocol |
| Contract-reality collisions | Stop on incompatible authorities, unobservable invariants, non-isolating comparisons. | kept: core-10 |
| Who resolves collisions | Installed source decides dependency facts; method documents decide math; execution decides what ran. | kept: core-4, core-W |
| No post-result claim changes | Never alter a scientific claim after seeing its result. | kept: E1, E11 |
| Final handoff | Report outcome, commands, results, skips, relied-on behavior, deferrals, limits. | kept: core-H |
| Confirmatory readiness | Ready only with the evidence the frozen protocol requires. | kept: E11 |

## sources/psychometric-rl/docs/FAILURE_MODEL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Preamble | Owns generative roots; symptoms add no entries; revise only for new mechanisms. | procedure: orchestrate-closed-loop-work |
| Root 1 Execution-free expansion | Prose or anticipated needs create surface before one literal path runs. | kept: core-7 |
| Root 2 Fragmented ownership, implicit time | Facts and clocks split across writers, callbacks, and call order. | kept: core-5, G9 |
| Root 3 Partial construction as absence | Optional collaborators, sentinels, lazy wiring turn absence into a mode system. | kept: core-6 |
| Root 4 Domain and identity erosion | Identities travel as dicts, rows, booleans; each consumer reinterprets them. | kept: G8, L17 |
| Root 5 Framework shadowing | Project predicts or copies framework behavior; a shadow control plane grows. | kept: L1, L2 |
| Root 6 Admission collapsed into production | Creation, finite values, or producer tests accept the artifact. | kept: core-3, core-2 |
| Root 7 Closed-loop local admission | Author chooses spec, tests, review scope; target silently narrows or broadens. | kept: core-1, core-3, core-7 |
| Root 7: request clauses bound | Every clause bound to terminal, residual, collision, or supersession. | procedure: engineer-closed-loop-changes |
| Root 7: files follow owners | Files split only by owner, lifecycle, or consumed result, never by process. | procedure: engineer-closed-loop-changes |
| Finding record | Records path, root, earliest owning repair, and discriminating evidence. | procedure: independent-reviewer |
| Repair the root | Repair the root; shared-root symptoms close only when causes are removed. | kept: core-9 |
| Model adequacy | Test the model by whether a fresh reviewer can explain a new failure. | procedure: independent-reviewer |

## sources/psychometric-rl/docs/REVIEW.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Audits may find nothing | No-defect audits are valid; scaffolding to look thorough is adverse. | procedure: independent-reviewer |
| Lens selection | Select lenses by affected behavior, not filename or diff size; no ritual N/A. | procedure: independent-reviewer |
| Lens reporting | Applied lens is PASS with evidence, or FAIL / NOT RUN with the claim. | procedure: independent-reviewer |
| Lens 1 Authority, scope, method | Changes stay within owners' authority and the verbatim requested scope. | procedure: independent-reviewer |
| Lens 2 Scientific fidelity, isolation | Executed estimand matches the method; comparisons isolate the declared axis. | procedure: independent-reviewer |
| Lens 3 Ownership, lifecycle, activation | One owner per fact; lifecycle and activation explicit. | procedure: independent-reviewer |
| Lens 4 Architecture, complexity | Live path, necessity, readable code, dependency direction. | procedure: independent-reviewer |
| Lens 5 Contracts, identity, admissibility | Representation, identity, and artifact admission hold across boundaries. | procedure: independent-reviewer |
| Lens 6 Numerical and failure behavior | Precision, clamps, failure meanings, stale success. | procedure: independent-reviewer |
| Lens 7 Distributed, device, hot path | Collective compatibility, rank decisions, syncs, hardware rungs. | procedure: independent-reviewer |
| Lens 8 Persistence, attempt identity | Saved state, decoding, completion, failed attempts. | procedure: independent-reviewer |
| Lens 9 Configuration, observability, schema | Caller values, field consumers, metric definitions, no steering. | procedure: independent-reviewer |
| Lens 10 Verification quality | Pre-change run, independent oracle, wrong implementations, removal search. | procedure: independent-reviewer |
| Lens 11 Structural regression | Adversarial audit against the generative failure roots. | procedure: independent-reviewer |
| Lens 12 Research-run readiness | Frozen protocol and admission before any research run. | kept: E1, E6, E11 |
| Framing questions | Owner, observed path, consequence, discriminating evidence, earliest owner. | procedure: independent-reviewer |
| Finding format | Invariant, evidence, reachable consequence, root cause, owning repair. | procedure: independent-reviewer |
| Leverage order | Authority, live path, ownership, framework, publication, then local control flow. | procedure: independent-reviewer |
| Questions: authority and scope | Owners linked; request not silently narrowed; no hidden collisions. | procedure: independent-reviewer |
| Questions: live path and necessity | Every construct traced to the call path; producers emit handled outcomes. | procedure: independent-reviewer |
| Test proves behavior, not necessity | A test around a new construct establishes behavior, not necessity. | kept: core-7 |
| Readable code order | Names, then control flow, then docstrings, then comments; explain math mapping and direction. | dropped: only partly carried (G22) — see Gap 7 |
| Comments not a repair | Comments do not compensate for indirect code; no history, apology, or future plans. | kept: G22 |
| Closures and captured values | Make a closure's dependency explicit only when it hides the active path. | procedure: independent-reviewer |
| Questions: scientific boundaries | Executed estimand; distinct distributions; evidence consumers; failed runs visible. | procedure: independent-reviewer |
| Questions: representation, identity, time | One meaning per value; one writer per fact and clock; identity survives. | procedure: independent-reviewer |
| Questions: dependency and framework | Acyclic imports of all kinds; installed path read; framework owns its step. | procedure: independent-reviewer |
| Questions: numerical and publication | Precision limits; clamps from mathematics; no stale success; checked candidates. | procedure: independent-reviewer |
| Questions: distributed and hot path | Compatible collectives; no rank-local shared decisions; no hidden syncs. | procedure: independent-reviewer |
| Questions: persistence | Named consumer defines saved state; decode before use; failed attempts final. | procedure: independent-reviewer |
| Questions: configuration and evidence | Caller values consumed and recorded; fields have consumers; metrics defined. | procedure: independent-reviewer |
| Questions: verification | Pre-change run; independent oracle; both wrong shapes rejected; NOT RUN honest. | procedure: independent-reviewer |
| Every file version reviewed | Non-author reviews every executable file version before more mutation; no exemption. | kept: core-3 (see Conflict 1) |
| Depth follows risk | Utilities get focused review; estimators, state, distributed, persistence get full lenses. | kept: core-P |
| Reviewer independence | Reviewer authored nothing; repair prescriber cannot admit; fresh context; exact hash. | procedure: independent-reviewer |
| Reviewer selection | No document selects the reviewer's vendor, model, or command. | dropped: tool-selection detail |
| Review does not create the spec | Author reconstructs the complete obligation; non-goals postpone but never erase. | procedure: engineer-closed-loop-changes |
| Consumer-transition map | Map observable, clock, caller, identity, cardinality, owner, resources; nothing unmapped. | procedure: engineer-closed-loop-changes |
| Two-stage blind review | For scope decisions, reviewer reconstructs requirement from raw sources before seeing code. | procedure: independent-reviewer |
| Reviewer context | Give trace, full context, exact file, diff, evidence; no author rationale substitute. | procedure: independent-reviewer |
| Slice-completion prerequisites | Completion needs outcome, preservation, reachability, removal search; intermediates may fail. | procedure: engineer-closed-loop-changes |
| Review mandate | Boundary fidelity, discriminating proof, engineering integrity, then lenses and verdict. | procedure: independent-reviewer |
| Finding standard | Findings need a trace or counterexample; preference is no finding; CLEAN is valid. | procedure: independent-reviewer |
| One focused review | One focused review; a repaired version gets a different fresh reviewer. | procedure: independent-reviewer |
| Repeated structural class | A recurring class returns work to representation, not serial patches. | kept: core-9 |
| Documentation set review | One integrated authority, redundancy, link, and staleness review. | dropped: documentation-process detail |
| Diff review is blind | Per-change review passes while the whole degrades. | kept: core-8 |
| Cumulative review at every gate | Every gate reconstructs the entire current path, not the diff. | kept: core-8 (see Conflict 1) |
| Integration-point review | After first run, before broadening, before research claims: full reconstruction. | kept: core-8 |
| Every surface earns its place | Every file, test, config, artifact has a caller, invariant, or evidence purpose. | kept: core-7 |
| Incomprehension is the finding | Unexplainable ownership, clock, admission, or branch is itself the finding. | kept: core-8 |
| Report the total | Report additions, removals, owners, clocks since the last integration point. | kept: core-8 |
| Close the causal system | Every terminal mapped to evidence, residual, or finding; unmapped yields HOLD. | procedure: independent-reviewer |

## sources/psychometric-rl/docs/coding_protocol.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Preamble | One closed loop per behavior; depth follows the claim. | kept: core-P |
| Development loop | Derive, trace, discriminate, implement, prove, minimize, review, rebaseline. | procedure: engineer-closed-loop-changes |
| Green test is mid-loop | A green test is the middle of the loop, not its end. | kept: core-7 |
| Working record and re-entry | Keep records in conversation; after compaction, re-verify before resuming. | procedure: orchestrate-closed-loop-work |
| Freeze the behavioral slice | Record request, owners, entry point, consumer, prior evidence, oracle, wrong shapes. | kept: core-1 |
| Obligation binding | "Not in this slice" postpones but never erases; residuals earn no surface. | procedure: engineer-closed-loop-changes |
| Semantic conservation | Trace values and meanings to origin; keep every dimension unless owner permits loss. | procedure: engineer-closed-loop-changes |
| Underbuild and overbuild | Scope decisions name both wrong shapes the evidence must reject. | kept: core-1 |
| Intermediate versions | Expected-failing intermediates are sequencing states, not completed increments. | kept: core-7 |
| Bound work, not formulation | Production implements the final formulation; reduced candidates stay disposable. | kept: core-1 |
| Plans cannot redefine request | Plans, tests, candidates cannot narrow or broaden the request; ask on material choices. | kept: core-1, core-10 |
| Trace order | Owner section, project source, installed source, probe, then ask. | kept: core-4 |
| Check provenance | Owner-prescribed or execution-derived; uncertainty earns no guard or fallback. | kept: core-4 |
| Established numerical methods | Consult primary references and maintained implementations; freeze higher-precision oracle. | kept: G1, core-1 |
| Support construct justification | Reached by entry point, needed by named consumer, fails evidence without it. | kept: core-7, G4 |
| Value classes, commit boundaries | Classify values; acyclic within a transition; recurrence crosses a named commit. | procedure: engineer-closed-loop-changes |
| Discriminating evidence | Run the frozen command before repair; setup errors and skips are NOT RUN. | kept: core-2 |
| Independent oracles | Hand-derived, external, distinct derivation; production-computed expectations are not independent. | kept: core-1 |
| External-corpus oracle | Copied values and copied digests cannot certify each other. | kept: core-3 |
| Repair evidence first | If wrong behavior stays green, fix evidence; never revise the request. | kept: core-2, core-1 |
| Literal vertical path | Shortest producer-to-consumer sequence; classes only for identity or state. | procedure: engineer-closed-loop-changes |
| Readability before comments | Names and flow first; explain math, units, direction; stale prose fails. | dropped: only partly carried (G22) — see Gap 7 |
| Least powerful representation | Literal, function, value, state, file, interface; escalate only under pressure. | procedure: engineer-closed-loop-changes |
| Challenge decomposition both ways | Remove seams that change nothing; inline pass-throughs; review cost never shapes design. | kept: G13 |
| No premature structure | No registries, managers, backends before the path needs them; second instance earns sharing. | kept: core-7, G13 |
| Caller choices once | Behavior choices supplied once; fixed purpose is not configuration; no future flags. | kept: core-6, core-7 |
| Quality adjectives | "Robust", "scalable" select among required designs; they create nothing. | procedure: engineer-closed-loop-changes |
| Dependency is a construct | Declare with the importing increment; installed behavior comes from source and execution. | kept: L2, core-7 |
| Acyclic module boundaries | Never make cycles importable via lazy, local, or type-only imports. | dropped: not carried — see Gap 1 |
| Preserve framework spine | Run unmodified framework path; framework keeps batching, loss, optimizer, checkpoint. | kept: L1 |
| One seam, inactive parity | Add a seam only when execution shows a missing value; test inactive parity. | kept: L1 |
| Investigate before changing code | Stop mutation; preserve command and state; falsify rival causes; find earliest owner. | kept: G2, core-9 |
| Two guard responses | Two consecutive guard-oriented responses to one failure enter recovery. | dropped: not carried — see Gap 4 |
| Single change gate | One file at a time; non-author ADMIT before the next mutation. | kept: core-3 (see Conflict 1) |
| Disposable candidates | Isolated candidates are test inputs; only proven simplifications return through the gate. | procedure: engineer-closed-loop-changes |
| Prove the completed slice | Delta, preservation, conservation, reachability, scope; exact commands and results. | kept: core-1, core-2, core-7 |
| Counterfactual minimization | After evidence discriminates, remove or contract units in reverse order. | kept: core-7 |
| Minimization limits | Do not minimize unrelated work; unrepresentable trials are NOT RUN. | procedure: engineer-closed-loop-changes |
| Protocol-breach recovery | Reconstruct baseline read-only; retain, remove, or rebuild; re-enter with one slice. | procedure: engineer-closed-loop-changes |
| Handoff continuity record | Terminal, corrections, residuals, facts with provenance, last command, next observation. | procedure: orchestrate-closed-loop-work |
| Research-run handling | Freeze inputs before outcomes; record consumed values; distinct owners; failures visible. | kept: E1, E12, E18 |
| Completion statement | Complete only when the real path works, evidence discriminates, minimized, admitted. | kept: core-H |

## sources/psychometric-rl/docs/DESIGN.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Preamble | Design owns implementation invariants; the method document owns science. | kept: core-W |
| §1 Value flow | Inputs, admitted values, pure computations, owned state, framework edge, evidence. | project-specific: psychometric-rl architecture |
| §1 Obligations preserved | Accepted requests stay bound to terminal, later slice, collision, or supersession. | procedure: engineer-closed-loop-changes |
| §1 Active executable system | Causal closure found by repository-wide search, not the author's file list. | kept: core-8 |
| §1 Acyclic dependencies | Consumers depend on owners, never the reverse; every kind of edge counts. | dropped: not carried — see Gap 1 |
| §1 Forward references | Postponed annotations only for real deferred typing, never to hide cycles. | dropped: not carried — see Gap 1 |
| §1 Semantic conservation | Transformations keep identity, units, cardinality, order, failure, lifetime, resources. | procedure: engineer-closed-loop-changes |
| §1 Framework-free core | Scientific core never depends on framework, distributed runtime, or launcher. | kept: L1 |
| §1 Not a platform | No registry or second adapter until a second implementation with parity. | kept: core-7, G13 |
| §2 Caller inputs | Only choices a caller can make are inputs; fixed purpose is not configuration. | kept: core-7 |
| §2 No experiment defaults | Consume and record caller values; no defaults, substitutions, or official-value checks. | project-specific: confirmatory-run protocol (see Conflict 6) |
| §2 Starter configuration | A starter config is a visible caller artifact; never synthesized when absent. | project-specific: psychometric-rl configuration stance |
| §2 Data-only decoding | External bytes pass a data-only format before constructing live objects. | dropped: not carried — see Gap 13 |
| §2 Admission at earliest boundary | Check only what the next consumer needs; imagined invalid values earn nothing. | kept: G4, G5 |
| §2 Framework-exposed outcomes | Unexposed framework distinctions limit the claim and earn no observer. | kept: L1 |
| §3 Executable representation | Only mechanisms a current caller consumes get choices, fields, branches, state. | kept: core-7 |
| §3 Closed run forms | Choices fixed before outcomes; caller selects one named run form. | kept: G12, E1 |
| §3 No mechanism booleans | No independent booleans, partial profiles, merging, or products; deferred means absent. | kept: G12, core-6 |
| §3 Construction record | Construct only exercised owners; diagnostics cannot activate behavior. | kept: core-6, L21 |
| §3 Ablations as named contrasts | Arms from same frozen inputs; independent check rejects undeclared differences. | dropped: only partly carried (E8) — see Gap 9 |
| §3 Adding a mechanism | Own vertical slice; stop if it needs reverse dependencies or cross-owner edits. | kept: core-7, core-10 |
| §4 One owner per fact | One owner, mutation path, publication; no shadow copies; controllers only when needed. | kept: core-5 |
| §4 Identity survives | Identity and lineage survive filtering, sharding, replay, persistence; join by identity. | kept: L17 |
| §4 Distinct boundary values | Target and proposal, behavior and current policy, fresh and replay stay distinct. | kept: G8, R3, R21 |
| §4 Distinct clocks | Scientific and optimizer clocks distinct; publications carry their clock. | dropped: not carried — see Gap 3 |
| §4 Identifier scope | An identifier claims only dimensions its producer established. | kept: L17 |
| §4 No incidental interfaces | No dict keys, "last" values, pending caches, sentinels, callback order as interfaces. | kept: G9, core-6 |
| §4 Value classes | Classify values; recurrence crosses a named commit; no scratch back-references. | procedure: engineer-closed-loop-changes |
| §4 Snapshot per transition | Read one committed snapshot; a row cannot affect the state scoring it. | kept: R6, L16 |
| §5 Evidence roles | Calibration, validation, fresh, replay, measurement, audit, evaluation evidence stay distinct. | kept: L20, R21 |
| §5 Executors do not admit | Executors produce observations; admission belongs to another owner; missing is NOT RUN. | kept: core-3 |
| §6 Framework owns its step | Batching, probabilities, loss, backward, optimizer, reduction, checkpoints stay framework-owned. | kept: L1 (see Conflict 8) |
| §6 Adapter pattern | Derive candidate, call framework once, commit after success; no pending hook state. | kept: L1, L16 |
| §6 Inspect before changing | Read installed source and run the unmodified path before changing a boundary. | kept: L2 |
| §6 Unobserved framework property | Leaves the claim unsupported; earns no observer, hook, or sidecar. | kept: L1 |
| §7 Transactional publication | Project failure prevents the framework call; commit only after framework success. | kept: L16 |
| §7 Failure after dependency mutation | Terminate without publishing; retries get new identity; no unproved rollback. | kept: L16, E12 |
| §7 Distinct outcomes only when needed | Never collapse required distinctions into None, zero, NaN, warning, stale data. | kept: core-6, L22 |
| §8 Distributed boundary | Framework owns layout; compatible collectives; no rank-local shared decisions. | kept: L5, L8 |
| §8 Device and placement | Conversions at explicit boundaries; measurement never assumes model placement. | dropped: only partly carried (L15, L23) — see Gap 6 |
| §9 Persistence earned by consumer | Save only what a named current consumer needs; nothing for planned continuation. | kept: core-7 (see Conflict 5) |
| §9 Publication identity | One identity, unambiguous completion; decode fully; save and load mechanical. | kept: L11, L12 |
| §9 Confirmatory attempts | Failed attempt is final; retry gets new identity; native resume not confirmatory. | project-specific: psychometric-rl confirmatory protocol |
| §9 Planned continuation unsupported | Segmented continuation needs a real caller and a pre-outcome protocol first. | kept: core-7 (see Conflict 5) |
| §10 Metrics | Consume committed snapshots; state population, unit, window, aggregation, empty behavior. | kept: L21, L22 |
| §10 Evidence records | Record inputs, identities, seeds, policies, resources, failures, compute. | kept: E13, L24 |
| §10 Evaluation consumer | Idempotent consumer of published state; failed and excluded attempts visible. | kept: L20, E12 |
| §11 Pure code, thin entry points | Pure code via inputs and returns; entry points assemble; analysis reuses shared code. | kept: G9, G19 |
| §11 No speculative public surface | No tree, class, export, or field before a caller needs it. | kept: core-7 |
| §11 Collisions block the path | An active-document collision blocks the path until resolved at its owner. | kept: core-10 |

## sources/psychometric-rl/docs/TEST_PLAN.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| A check states a question | A check states what evidence should answer, not a second implementation. | kept: core-1 |
| Evidence quality vs review depth | Deep review cannot make weak evidence support a strong claim. | kept: core-2 |
| Admissible evidence | Pre-change failure or oracle, unchanged command, named wrong implementation, collected skips. | kept: core-1, core-2 |
| Lower-risk utilities | An independent input/output case can suffice for focused utilities. | kept: core-P |
| Non-acceptance evidence | Self-validation, non-discriminating commands, skip, xfail, deselection accept nothing. | kept: core-2, core-3 |
| NOT RUN and rungs | Unexecuted boundaries are NOT RUN; cheaper rungs cannot support higher claims. | kept: core-2 |
| Clean-snapshot rerun | Portable or published claims rerun from a clean snapshot; otherwise local-only. | dropped: not carried — see Gap 8 |
| Using the guide | Apply sections when exercised; refine checks on observed boundaries, recording why. | kept: core-4 |
| Claim-limited failures | Unmet checks limit their claim; no repository-wide stop or serial milestones. | kept: core-10 |
| Guidelines 1–2 framework path | Run unmodified framework path end to end; inactive parity; load in a new process. | kept: L1, L25, L14 |
| Guideline 1 verifier admission | Whole gold, exact argument order, unparseable scores zero, framework failure semantics kept. | kept: R17, R18 |
| Guideline 1 semantic records | Semantic admission uses complete real records; fabricated rows test only mechanics. | kept: G19 |
| Guidelines 3, 4, 6, 7 | Instrument calibration, target-draw transition, cost allocation, success replay checks. | project-specific: psychometric-rl estimators |
| Guideline 5 distributed ladder | CPU to multi-GPU ladder; unequal disjoint rank inputs versus single-process union. | kept: L9, core-2 |
| Named wrong implementations | Each guideline lists realistic wrong implementations the evidence must reject. | kept: core-1 |
| Gate 8 | Confirmatory evaluation and publication admission for the paper. | project-specific: psychometric-rl confirmatory protocol |
| Cross-cutting: active system | Found by repository-wide search; every construct in a named run form. | kept: core-8 |
| Cross-cutting: run forms | Only named forms construct; inert combinations fail before initialization. | kept: G5, G12 |
| Cross-cutting: deferred surface | Deferred surface has no flag, branch, state, fixture, test, or export. | kept: core-7 |
| Cross-cutting: writers | One writer and publisher per field and clock. | kept: core-5 |
| Cross-cutting: ingress | External representations are converted once at the owning ingress. | kept: G5 |
| Cross-cutting: failure outcomes | Supported failures produce declared outcomes, never stale success-shaped data. | kept: L22 |
| Cross-cutting: observability | Observability reads committed state; no hidden sync or behavior change. | kept: L21, L23 |
| Cross-cutting: inactive seams | Inactive framework seams preserve the validated trajectory. | kept: L1 |
| Failure injection | Inject at the protected boundary; prove mutation happened before the failure. | kept: G18 |
| Tests by contract | Tests independently runnable by contract; scripts call tested library logic. | kept: G20, G19 |
| Tests added with callers | No empty test modules or skipped placeholders for future work. | kept: core-7 |
| Verification report | Identities, exact commands, collected tests, source citations, oracle, highest rung. | kept: core-H, core-2 |
| Missing coverage | Unexpectedly missing required coverage leaves the claim unsupported. | kept: core-2 |

## sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Preamble: exhaustive disposition | Every integrated slice dispositions every numbered entry. | dropped: exhaustive per-change walk was ceremony (see Conflict 4) |
| 1 Feature accretion | Many mechanisms land before one claim works; failures cannot be attributed. | kept: core-7 |
| 2 Peer-mesh ownership | Components mutate shared state through privates and setters. | kept: core-5, G10 |
| 3 Split construction | Objects built invalid and wired later; tests use a different assembly. | kept: G10, core-6 |
| 4 God orchestrators, callback apps | Entry points and callbacks do everything; callbacks become a second lifecycle. | kept: G10, L21 |
| 5 Scattered private framework coupling | Overrides of private hooks; upgrades silently change order or timing. | kept: L1, L2 |
| 6 Configuration as a language | Booleans and optionals select families; tested state space is tiny. | kept: G12 |
| 7 Speculative abstractions | Registries and compatibility layers for hypothetical backends. | kept: G13, core-7 |
| 8 Primitive-typed domain state | Identity, missing, invalid, disabled encoded as ints, tensors, None. | kept: G8 |
| 9 Implicit time | Several clocks treated as one; correctness depends on hook order. | dropped: only partly carried (core-5, G9) — see Gap 3 |
| 10 Stateful sampling in the loader | Draws mutate state under prefetch and resume; provenance mismatches. | kept: L14 |
| 11 Approximate resume | Warn-and-continue resume changes the experiment under one identity. | kept: L14 |
| 12 Fragmented checkpoint ownership | Components written by different hooks without one publication. | kept: L11 |
| 13 Silent scientific fallbacks | Degenerate weights made uniform, stale fits kept, missing logged as zero. | kept: L22, core-10 |
| 14 Defensive scaffolding | The same condition checked at many consumers around a weak boundary. | kept: G4, G5 |
| 15 Non-transactional numerical recovery | Partial rollback or silently skipped non-finite iterations. | kept: L16 |
| 16 Rank-local gates before collectives | Local data or status decides collective entry; hangs or divergence. | kept: L5 |
| 17 Policy-layout assumptions | Measurement iterates parameters or assumes unsharded layers. | dropped: not carried — see Gap 6 |
| 18 Hot-path observability | Logging at token cadence with host transfers and collectives. | kept: L23 |
| 19 Test mass without architecture | One huge test module on the newest feature; core contracts uncovered. | kept: G20 |
| 20 Scripts as alternate implementations | Analysis scripts duplicate estimators and drift from training code. | kept: G19, G11 |
| 21 Metrics coupled to behavior | Diagnostics read internals or trigger fallbacks. | kept: L21 |
| 22 Duplicated semantic authority | Several places decide which method is active. | kept: core-6, G11 |
| 23 Hidden inter-phase side channels | Metadata stashed on objects between phases mispairs rows. | kept: G9, L17 |
| 24 Callback order as state machine | Registration order encodes lifecycle; adding an observer changes behavior. | kept: L21, G9 |
| 25 Mixed consistency models | Each component invents its own replication and synchronization. | kept: L8 |
| 26 Broad public surface | Internals re-exported; implied stability forces compatibility scaffolding. | kept: core-7 |
| 27 Prose carrying invariants | Comments explain call order the interface does not enforce. | kept: G22 |
| 28 Stateful fitters | Estimators own fitted state, settings, freshness flags, buffers. | kept: core-5, L16 |
| 29 Full-row replication | Ranks gather full rows for reducible evidence; memory blowup and hangs. | kept: L7 |
| 30 Stale diagnostics | Failed diagnostic republished; rollbacks only warn; missing read as zero. | kept: L22 (see Conflict 7) |
| 31 Symptom-first cleanup | Truthiness and guards fixed one by one while roots remain. | kept: core-9 |
| 32 Multiple lineage authorities | Phases re-derive item order and fingerprints independently. | kept: L17, core-5 |
| 33 Support for inert modes | Configurations that cannot activate a mechanism are accepted. | kept: G5, R15 |
| 34 Existence as admissibility | Serialization success becomes the validity gate. | kept: core-3 |
| 35 Required skips counted green | Missing GPU or dependency reported as PASS. | kept: core-2 |
| 36 Self-certifying evidence | Implementation, oracle, fixtures co-developed until they agree. | kept: core-2, core-3 |
| 37 Framework-shadowing control plane | Hooks, clocks, manifests built around a trainer before one real update. | kept: L1 |
| 38 Error-driven accretion | Each unfamiliar error gets a guard, wrapper, or retry. | kept: core-4, core-9 |
| Positive: identity and lineage | Stable identity and lineage; fingerprint only when a consumer verifies it. | kept: L17, G16 |
| Positive: validate before mutation | Validate the recovery representation before live mutation. | kept: L12 |
| Positive: explicit distributed publication | Rank-compatible, explicit distributed publication. | kept: L5, L8 |
| Positive: unit-preserving reductions | Reductions preserve the declared statistical unit. | kept: L7 |
| Positive: transactional fits | Transactional publication of project-owned fits. | kept: L16 |
| Positive: failure meanings when needed | Distinct failure meanings only where producers and consumers need them. | kept: core-6 |
| Positive: execute framework behavior | Execute framework behavior rather than trust its names. | kept: L2 |
| Closing | Keep these invariants in simpler owners, not the surrounding feature mesh. | kept: core-7 |

## sources/psychometric-rl/archive/active-ddp-operations-2026-07-28.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Operations never qualify claims | Launcher success passes no gate; unpassed gates stay NOT RUN. | kept: core-2, core-3 |
| Runbook activation | Executable only when the caller supplies launch, termination, quiescence. | project-specific: psychometric-rl operations |
| Frozen inputs at launch | Never change world size, backend, or sharding at the terminal. | kept: E1 |
| Record identities at launch | Record job, topology, code, dependencies, attempt, locations, capacity check. | kept: E13, L24 |
| Qualification before scale | Launch after lower rungs pass; more devices are not permission. | kept: L9, core-2 |
| No live changes | No added collectives, barriers, retries, or filtering in a live attempt. | kept: E1 |
| Fatal outcomes | Rank exit, timeout, identity disagreement, non-finite, storage loss terminate. | kept: L6, L16 |
| Quiescence before recovery | Recover only after every rank, worker, and writer is confirmed stopped. | dropped: not carried — see Gap 16 |
| Incident capture | Preserve status, all logs, first failing rank, inputs, last complete unit. | dropped: not carried — see Gap 16 |
| No hidden retries | Never hide an attempt or manually retry a row, rank, or transition. | kept: E12 |
| Recover from a complete unit | Never mix checkpoint units or load an incomplete candidate. | kept: L11, L13 |
| Identity change requalifies | Changing execution identity needs new qualification and run identity. | kept: L13 |
| Completion is not admission | Launcher completion is necessary, not sufficient; an evidence owner admits. | kept: core-3 |
| Rungs recorded separately | Report CPU, local GPU, multiprocess, multi-GPU separately. | kept: core-2 |
| Failed attempts visible | Failed, aborted, restarted attempts remain visible at seed level. | kept: E12 |

## sources/home-claude/engineering-protocol.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Preamble: principles only | No paths, versions, or dates; concrete anchors live in project notes. | kept: L-pre |
| Core rule: refinement, not accretion | Fix the traced failure; ask whether it must exist; prefer deletion. | kept: core-7, core-9 |
| §1 Typed obligations | Quantity needs measurement, "all" enumeration, method derivation, shape precedent. | kept: G1 (shape precedent retired as overfit — see §5 below) |
| §1 Backward obligations | A change re-opens obligations of everything depending on it. | kept: G3, G21 |
| §1 No claim without evidence | "Probably" and "never overridden" are hypotheses until verified. | kept: G1 |
| §2 Restate concretely | Turn vague reports into exact configuration, path, and failure. | kept: G2 |
| §2 Read and walk | Read callers and callees; walk to the firing state; read line history. | kept: G2 |
| §2 Identify the owner | Find the invariant's owner before adding validation, state, or caches. | kept: core-5 |
| §2 Gate structural work | Structural work needs invariant pressure or a separable subsystem. | kept: G3 |
| §3 Explicit data flow | Direct calls and arguments; no scratch state consumed by call order. | kept: G9 |
| §3 Single writer | Ownership by type, rank, or lifecycle, never by race. | kept: core-5 |
| §3 Dependency direction, layering | One-way dependencies; outer layer owns I/O and logging; library never imports back. | dropped: not carried — see Gap 1 |
| §3 No reach-through | Depend on collaborators' interfaces, not their internals. | kept: G10 |
| §3 Abstraction depth | Add abstraction only with depth; one adapter is a warning. | kept: G13 |
| §3 Define errors out of existence | Make invalid states unrepresentable; back-filled optional is a required value. | kept: core-6, G4 |
| §3 Design it twice | Sketch a divergent second design; record the rejected form. | kept: G13 |
| §3 Name the ceiling | State and enforce a minimal choice's limit when crossing it is silent. | kept: G14 |
| §4 Reason wide, edit narrow | Build the real call graph; migrate all consumers; surface ripples. | kept: G3 |
| §4 Undocumented behavior | Do not preserve undocumented behavior merely because it existed. | kept: core-4, core-8 |
| §4 No hacks | No type dispatch, inline imports, broad excepts, or canonicalizers for typed inputs. | dropped: only partly carried (tools/structure_metrics.py) — see Gap 10 |
| §4 Numerical and distributed basics | Rank parity, sums and counts, cast first, clean hot path. | kept: L5, L7, L15, L23 |
| §5 No placeholder code in plans | Plan snippets are complete or marked as sketches. | dropped: plan-format rule; plans are not repository artifacts |
| §5 Invariants at every entry point | Enumerate callers and entry points before claiming an invariant. | kept: G1 |
| §5 Effect analysis traces | Boundary arithmetic, type lattice, lifecycle walk, cadence map before handoff. | dropped: not carried — see Gap 5 |
| §5 Framework precedent | Read how a mature framework solves the shape; absence counts against invention. | kept: G1, G13 (read installed source and prefer standard library; "absence counts against invention" dropped as overfit to mature frameworks) |
| §5 Labels are claims | Walk the happy path against labels like "runs once per step". | dropped: not carried — see Gap 5 |
| §6 Why guards accumulate | Fluent generation defaults to guards; the gate selects discipline. | kept: core-why |
| §6 Five guard questions | Unrepresentable, producer-possible, silent to loud, precedent, deletes more. | kept: G4 (precedent retired as overfit, matching §5 above; deletes more folded into consolidating repeated downstream checks) |
| §6 Four guard routes | Restructure, document contract, write nothing, or check once at boundary. | kept: G4 |
| §6 One gate per axis | Two fields of one constraint are one gate. | kept: G5 |
| §6 Raise, not assert | Fail loud through an explicit raise. | kept: G6 |
| §6 Bounded retries | Silent fallback returns degrade runs; retries need a bound and terminal state. | kept: G7 |
| §7 Deletion test | If deleting a module makes complexity vanish, it was pass-through. | kept: G13 |
| §7 Two adapters make a seam | Wait for the second genuine adapter. | kept: G13 |
| §7 Net-deletion accounting | Each round states deletions; watch the running total, not the diff. | kept: core-8 |
| §7 One definition site | Schema, decision, formula, validator defined once, in documents too. | kept: core-5, G11 |
| §8 Confine collectives | Rank queries and collectives only in a runtime layer. | kept: L5 |
| §8 No rank-local gates | Convert local facts to consensus; empty ranks send zero counts. | kept: L5 |
| §8 Cooperative protocol | All ranks synchronize; one works; all commit or fail together. | kept: L6 |
| §8 Sums, not means | Reduce sums and counts. | kept: L7 |
| §8 Installed stack, topology | Ground design in installed source; state the topology contract. | kept: L2 |
| §8 Hot path | Diagnostics reduce once at log cadence, on device. | kept: L23 |
| §9 Sanctioned numerical guards | Finite, denominator, dtype, clamp checks for real failure modes are kept. | kept: L15, L16 |
| §9 Transactional updates | Snapshot exact mutation surface; roll back before broadcast or save. | kept: L16 |
| §9 Fail closed | Abort on numerical failure; raise rather than silently change requested data. | kept: L16, L22 |
| §9 Decode first | Decode and validate everything before mutating runtime state. | kept: L12 |
| §9 Paired schemas | Save and load single-sourced; no key-presence inference; empty state round-trips. | kept: L12 |
| §10 Tests name mutations | Test failure must be provokable; post-change goldens prove nothing. | kept: G17 |
| §10 Deterministic fault injection | Stubs tripping on call K; bit-identical rollback assertions. | kept: G18 |
| §10 Real dispatch axes | Parameterize over the axes that actually select the branch. | dropped: not carried — see Gap 12 |
| §10 Real shapes, no test-only paths | Duplicate and non-contiguous ids, ragged lengths; no test-only production code. | kept: G19 |
| §10 Seeds pinned | Pin seeds; no wall-clock or collection-order dependence. | dropped: not carried — see Gap 12 |
| §10 Update wrong tests | Update tests that encode old wrong behavior; don't bend the fix. | kept: core-1 |
| §11 No backward compatibility | Migrate call sites, regenerate artifacts, delete old names; two cited exceptions. | kept: G15 (see Conflict 9) |
| §12 Atomic edits | Multi-site edits are all-or-nothing; a failed anchor aborts the batch. | kept: G21 |
| §12 Verified by re-read | Done only when re-read present in the artifact. | kept: G21 |
| §12 Sweep by reading | Search locates, reading adjudicates; three sweep levels. | kept: G21 |
| §12 N findings, N+M edits | Scan neighbours by principle; no blanket exclusions; repeat until nothing new. | dropped: only partly carried (G21) — see Gap 2 |
| §13 Concrete reproduction | State the configuration and observed failure now. | kept: G2 |
| §13 No silent drops | Every item keep, categorized skip, or subsumed; tangents deferred with location. | kept: core-9 (see Conflict 2) |
| §13 Classify findings | Real, hypothetical, guaranteed, over-engineered, out of scope; argue rejections. | kept: core-9 (see Conflict 2) |
| §13 Observable acceptance criteria | One observable behavior per kept fix. | kept: core-1 |
| §13 Generative ask | Always seek a simpler principled form of the same behavior. | kept: core-7 |
| §13 Full scope every round | Review full scope each round, not the delta. | kept: core-8 |
| §13 Do not prime | Never tell a reviewer to expect cleanliness. | procedure: orchestrate-closed-loop-work |
| §13 Escalate method doubts | Method-semantics doubts go to the human owner. | kept: core-10 |
| §14 Band-aids | Patching symptoms instead of root causes. | kept: core-9 |
| §14 Hacks | Type dispatch, inline imports, regex registry checks, canonicalizers. | dropped: only partly carried (tools/structure_metrics.py) — see Gap 10 |
| §14 Defensive cruft | Swallowing excepts, duplicate null checks, tolerance widening, impossible-input guards. | kept: G4 |
| §14 Premature abstraction | Registries, plugin points, single-caller helpers. | kept: G13 |
| §14 Accretion as preservation | Keeping an undocumented heuristic because it existed. | kept: core-4, core-8 |
| §14 Compatibility shims | Re-exports, aliases, dual names, versioned loaders. | kept: G15 |
| §14 Assertions | Assertions used for runtime invariants. | kept: G6 |
| §14 Cooperating booleans | A missing named type. | kept: G8 |
| §14 Required value as optional | None default back-filled for a value every caller holds. | kept: core-6 |
| §14 Overclaim comments | Comments must cite the invariant that makes them true. | kept: G22 |
| §14 Setter wiring | Bidirectional wiring hidden in a setter side effect. | kept: G10 |
| §14 Stacked redundant guards | One gate per axis. | kept: G5 |
| §14 Pre-averaged means | Reducing per-rank means. | kept: L7 |
| §14 Step-one failure tests | Step-one or numerical-blowup failure tests instead of fault injection. | kept: G18 |
| §14 Ownership by race | Ownership is a contract by type, rank, or lifecycle. | kept: core-5 |
| §14 Code without owner | Writing new code without finding the invariant's owner. | kept: core-5 |
| §14 Site before quantity | Define the quantity first; the update site follows. | kept: L21 |
| §14 Duplicated branch operations | The same operation repeated in each branch. | dropped: minor style below the rule set's bar |
| §14 Gating only the primary path | Every side channel into an invariant must be gated. | dropped: not carried — see Gap 11 |
| §14 Shallow extraction | Interface nearly as complex as the implementation. | kept: G13 |
| §14 Single-adapter seam | Interface for a hypothetical second implementation. | kept: G13 |
| §15 Deletion over defense | Prefer deleting to defending. | kept: G4 |
| §15 Upstream over downstream | Trust or fix the caller's guarantee rather than checking downstream. | kept: G5 |
| §15 Typed objects | Enums, dataclasses, named values over cooperating booleans. | kept: G8 |
| §15 Single writer | One writer over arbitration. | kept: core-5 |
| §15 Mechanical coverage | Full mechanical coverage over curated lists. | kept: G16, L10 |
| §15 Rename over aliases | Canonicalize once, no parallel names. | kept: G15 |
| §15 Migrate over dual support | Regenerate rather than support both forms. | kept: G15 |
| §15 Senior-engineer test | Would a senior engineer writing from scratch ship this line? | kept: core-7 |
| §16 Branches earn their place | Branches only for math, validation, numerics, boundaries, sync, lifecycle. | kept: core-6, G8 |
| §16 Resolve modes once | Typed state read by consumers; no re-derivation from raw config. | kept: core-6 |
| §16 No ambiguous truthiness | Exact predicates on configs, paths, tensors, strings. | kept: G8 |
| §16 Optional collaborators at boundary | Internal paths receive required handles or separate implementations. | kept: core-6 |
| §16 No sentinel routes | Enums, route records, snapshots, strategies for multi-state algorithms. | kept: G8 |
| §16 Scoped side channels | Context manager or explicit context object for temporary state. | kept: G9 |
| §16 Complexity threshold | Refactor before adding a branch past shallow nesting or many conditionals. | dropped: fixed thresholds replaced by diff-scoped trend (core-8) |
| §17 Architectural vocabulary | Module, interface, depth, seam, adapter, leverage, locality. | dropped: glossary; load-bearing terms survive in G13 |
| Self-review walk | Walk every group for every change; one-line n/a; iterate until clean. | dropped: full walk on every change was ceremony (see Conflict 4) |
| Self-review stance | Try to construct the violation; justify lines by producers. | procedure: independent-reviewer |
| Amend the walk | Add a group whenever review finds an unnamed failure class. | dropped: rule growth per finding (see Conflict 14) |
| Context-free comments | No review history, labels, dates, external line numbers; rationale with owner. | kept: G22 |
| Closing question | Would a senior engineer ship every line; was a simpler form sought? | kept: core-7 |

## sources/irtenhancedcispo/docs/redesign/LESSONS.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Lesson under all others | The method was tiny; the complexity came from structure. | kept: core-why |
| One owner of time | One owner per state; ownership re-leaks at the orchestration layer. | kept: core-5 |
| Abstractions earn their place | One estimator, one earned seam, concrete classes over registries. | kept: G13 |
| No optional-path explosion | Flags multiply untested combinations; use named presets. | kept: G12 |
| Lock to the paper | Silent drift from the spec is worst; kernels tested against equations. | kept: R14, core-1 |
| Reduce stats, identical fits | Reduce sufficient statistics and fit identically per rank. | kept: L8 |
| Explicit checkpoint schema | Schema version, explicit nulls, atomic set, persisted named state. | kept: L11, L12 |
| One adapter; verify library claims | Minimal overrides, never the loss; read the wheel; pin the whole stack. | kept: L1, L2 |
| Specific stack pins | Exact TRL, vLLM, Torch versions and their interactions. | project-specific: that stack's framework versions |
| Extensibility verified | "Designed-for" claims are provisional until built. | kept: G1 |
| Comments explain code | Cite invariant and equation, never review pass or date. | kept: G22 |
| Extensibility contract | Pure framework-free core plus one earned seam. | kept: L1, G13 |
| Extension tiers table | Clean, seam-assisted, and wall extensions for IRT features. | project-specific: IRT extension roadmap |
| Name the walls | Budget extension walls honestly before building. | dropped: superseded by core-7 (no surface for future callers) |

## sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Root-cause tags | Tag patterns as own architecture, framework-forced, or scale. | dropped: classification aid for one audit |
| A1 Stateful mechanism subsystems | Mechanisms should be pure kernels reading one state owner. | kept: R5, core-5 |
| A2 Diffuse ownership | Many writers per state; the owner should also serialize it. | kept: core-5, L11 |
| A3 Scratch state | Stash-on-self consumed by another method under call-order luck. | kept: G9 |
| A4 Reach-through | Writing other objects' privates; bypassing overrides via unbound calls. | kept: G10 |
| A5 Redistributing abstractions | Wrappers that only move complexity to callers. | kept: G13 |
| B1 Rank-0 compute then broadcast | Ordered broadcasts; constant-true branches that would deadlock. | kept: L8 |
| B2 Collectives gated locally | Model forward only on some ranks hangs a sharded all-gather. | kept: L5 |
| B3 Hot-path diagnostics | Per-generation host syncs and logging collectives. | kept: L23 |
| B4 Scale-incompatible construction | Unsharded-layer assumptions, row-capped replay, per-parameter broadcast. | dropped: placement part not carried — see Gap 6 |
| C1 Presence inference | Keys written only when non-None; load infers state from absence. | kept: L12 |
| C2 No atomic checkpoint unit | Mixed-version directories; one field diffed on resume. | kept: L11, L13 |
| D1 Positional row identity | Stride assumptions; framework silently drops tail rows. | kept: L17, R12, L2 |
| D2 Silent inert or wrong modes | Mis-wiring no-ops; checks skipped; replay silently on-policy. | kept: G5, R3 (see Conflict 15) |
| D3 Shadow copies | Framework normalizer copied; parallel propensity computations. | kept: G11, L1 |
| D4 Unguarded dtype boundaries | Correct only because a model happened to be fp32. | kept: L15 |
| D5 Magic thresholds | Hard-coded gates in several places, in the wrong statistical unit. | kept: G11, R16 |
| E1 Paper drift | Code silently implemented different mathematics than the spec. | kept: R14, core-1 |
| E2 Unrequested mechanisms | Extra mechanisms on by default without payback. | kept: core-7, G12 |
| E3 Config god-object | Many fields, knobs gating several mechanisms, migration cruft. | kept: G12, G11, G15 |
| E4 Framework private overrides | Six private overrides, two drifting; pin and signature-test. | kept: L1, L2 |
| §6 Verified-correct, general | Leave-one-out divisor, read-before-update, disjoint stores, complete old log-probs. | kept: R6, R21, R3 |
| §6 Verified-correct, IRT | Bifactor mask, difficulty-only refit, calibration lifecycle states. | project-specific: IRT calibration |
| §7 Upgrade or switch framework | TRL upgrade and comparison with other RL frameworks. | project-specific: framework-version decision |
| §7 MoE router mismatch | Training and inference routing mismatch biases the importance ratio. | kept: R1 |
| §7 MoE auxiliary losses | Load-balancing and router losses fight the RL gradient. | dropped: model-class detail no current project exercises |
| §7 Framework as replaceable edge | Keep the core framework-agnostic behind a thin adapter. | kept: L1 |
| G1 Held-out leakage | Held-out items must be excluded from the training curriculum. | kept: L18, R16 |
| G1 Guessing floor | Two-parameter model without guessing biases multiple-choice items. | project-specific: IRT model choice |
| G1 Self-bootstrapped panel | Using the run's own checkpoints as calibration panel breaks independence. | project-specific: IRT calibration |
| G2 IRT numerics | Parametrization, overdispersion, noisy discrimination, degeneracy, divisors, sign. | project-specific: IRT estimation numerics |
| G3 Calibration pipeline | Global convergence; lineage across shards; artifact fingerprints. | kept: L17, G16 |
| G4 Off-policy bias | Replay gradient is biased; diagnose rather than silently drop corrections. | project-specific: that method's replay estimator |
| G5 Silent-fallback observability | Silently defeating configs rejected at validation; soft rollbacks counted. | kept: G5, L22 |

## sources/irtenhancedcispo/docs/redesign/GENERALIZED_AUDIT_RULES.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Standing stance | "Conforms" is the default verdict; changes need a cited violation. | procedure: independent-reviewer |
| Repository move | The doc set moves as one unit; old and new sets unsynced. | project-specific: redesign repository layout |
| How to use, steps 1–6 | Source, typed evidence, owner, unrepresentable states, deletion test, re-read. | kept: G1, G4, G13, G21 |
| How to use, step 7 | Emit a per-change conformance, regression, and soundness audit. | dropped: per-change audit ceremony (see Conflict 4) |
| W1 Explore before planning | Trace the concrete story through files and callers before any plan. | kept: G2 |
| W2 Disposition every finding | Keep, skip with reason, or subsume every item. | kept: core-9 (see Conflict 2) |
| W3 Design alternatives | Materially different alternatives before new mechanisms. | kept: G13 |
| W4 Review before broad tests | Skeptical review before tests become the final gate. | kept: core-3 |
| W5 Observable acceptance | Criteria are externally checkable outcomes. | kept: core-1 |
| A1 Authority split | Paper owns method, design owns ownership, protocol owns discipline. | kept: core-W, core-5 |
| A2 Redesign is a draft | Existing shapes earn reuse only by satisfying the rules. | kept: core-8 |
| A3 Old code as negative evidence | The old implementation is a failure catalogue, not a source to copy. | dropped: not carried — see Gap 15 |
| A4 No compatibility shims | Migrate and regenerate; named live-run or third-party exceptions only. | kept: G15 |
| M1 Equation-locked kernels | Kernels match paper equations; deviations are named default-off ablations. | kept: R14, core-1 |
| M2 One prediction object | Mechanisms read named live or vintage prediction carriers. | project-specific: IRT prediction design |
| M3 Action-independent baselines | Baseline excludes the scored action; cross-step corrections one step ahead. | kept: R6 |
| M4 Calibration validity | Discrimination validity is a training contract. | project-specific: IRT calibration |
| M5 Diagnostics never gate | Diagnostics never select, weight, or admit rows. | kept: R16, L21 |
| O1 One mutable owner | Each mutable book has one owner that serializes it. | kept: core-5, L11 |
| O2 No scratch state | Explicit arguments and returns, not instance fields. | kept: G9 |
| O3 No reach-through | Intent-level methods; no private pokes or unbound calls. | kept: G10 |
| O4 Branches earn their place | Branches only for math, validation, numerics, boundary, sync, lifecycle. | kept: core-6, G8 |
| O5 Optional at boundary only | No None default back-filled for values callers already hold. | kept: core-6 |
| O6 Same-shaped siblings | Interchangeable tensors crossing a seam travel as one typed carrier. | dropped: not carried — see Gap 14 |
| H1 No hacks | No hasattr, getattr, isinstance dispatch, inline imports, broad catches. | dropped: only partly carried (tools/structure_metrics.py) — see Gap 10 |
| H2 Non-vacuous checks | A check must make a reachable silent failure loud. | kept: G4 |
| H3 Complexity threshold | Refactor before adding branches past the threshold. | dropped: fixed thresholds replaced by diff-scoped trend (core-8) |
| D1 Reduce stats, fit everywhere | Reduce sufficient statistics; same deterministic fit on every rank. | kept: L8 |
| D2 Identical collectives | Same collectives, order, dtype, shape; pad to consistent counts. | kept: L5 |
| D3 Distributed surface | Rank queries and collectives only in the runtime surface. | kept: L5 |
| D4 Scale is a property | Method state decoupled from model sharding; verified, not claimed. | dropped: not carried — see Gap 6 |
| N1 Dtype islands | Cast at the boundary; small denominators in fp64. | kept: L15 |
| N2 Exact counts | Integer or fp64 counts; sums, not means. | kept: L7 |
| N3 Diagnostic-free hot path | No per-generation syncs or diagnostic collectives. | kept: L23 |
| P1 Complete schema | One version; every field written, nulls included. | kept: L12 |
| P2 Artifact-set atomicity | Temporary directory, verify, publish atomically, prune only complete sets. | kept: L11 |
| P3 Validate before mutating | Decode and validate schema, identity, world size, config first. | kept: L12 |
| C1 Names state responsibility | Public config and metric names say what the control does. | dropped: not carried — see Gap 7 |
| C2 Small coherent config | One knob per effect; no single-value fields; presets; contradictions rejected. | kept: G12, G5 |
| C3 Durable comments | Invariant or equation, never review history or labels. | kept: G22 |
| C4 Qualified citations | Qualify section references when documents share numbering. | dropped: documentation convention below the rule set's bar |
| X1 Extensibility tiers | Every "designed-for" claim gets a tier and named work. | dropped: superseded by core-7 (no surface for future callers) |
| X2 No single-adapter seams | Keep concrete helpers until a second real adapter exists. | kept: G13 |
| L1 Verify library claims | Ground claims in pinned source; pin the stack; signature tests. | kept: L2 |
| L2 No shadow-copied internals | Adapter writes data keys; never reimplements loss logic. | kept: L1 |
| T1 Mutation-named tests | Each test names the mutation that fails it. | kept: G17 |
| T2 Gates by blast radius | Narrowest reliable checks first, then gates matching touched behavior. | kept: core-P |
| T3 Hooks not optional | Never skip or weaken gates; repeated failure means redesign. | kept: core-2, core-1 |
| T4 Effect analysis | Boundary arithmetic, type lattice, lifecycle walk, cadence map, precedent. | dropped: only partly carried (G1) — see Gap 5 |
| T5 Net-deletion accounting | Each round states deletions; all-add diffs need justification. | kept: core-8 |
| Regression-class list | Check each change against every antipattern class. | dropped: per-change symptom walk superseded by root-level review (core-8, core-9) |
| R1 No claim without evidence | Every assertion backed by typed evidence. | kept: G1 |
| R2 Full-scope propagation | Reading pass over all dependent concepts, not token search. | kept: G21 |
| R3 Per-change audit | Three written checks for every edit. | dropped: per-edit audit ceremony (see Conflict 4) |
| R4 Final audit | No violations, regressions, or missing scope; library claims checked; gates reported. | kept: core-H |
| Rule template and growth | Every new failure class becomes a rule in the same pass. | dropped: rule growth per finding (see Conflict 14) |

## sources/irtenhancedcispo/docs/redesign/DDP_OPERATIONS.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| No contract here | The runbook restates no contract; one definition site each. | kept: core-5 |
| Determinism as recovery oracle | Byte-exact replay from the last checkpoint makes anomalies diagnosable. | kept: L26 |
| Hang versus raise | A hang signals a lockstep breach; triage the diverging decision. | kept: L5 |
| Cross-rank hash tripwire | Hash replicated state across ranks; abort all ranks on mismatch. | kept: L8 |
| Timeout and abort triage | Read the victim rank's log and the first failing rank for the cause. | dropped: not carried — see Gap 16 |
| Debug environment variables | NCCL and torch distributed debug settings. | project-specific: PyTorch and NCCL version detail |
| Silent data corruption playbook | Identical replay means code or data; divergent replay means hardware. | kept: L26 |
| Data-order determinism | Same seeded global draw stream on every rank; resume-stable order. | kept: L14 |
| Static held-out mask | Held-out exclusion stays rank-identical and never gates a collective. | kept: L18, L5 |
| Launcher details | torchrun environment, NCCL in production, gloo for tests. | project-specific: launcher setup |
| World-size change | Never resume in place at a new world size. | kept: L13 |

## sources/irtenhancedcispo/CLAUDE.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Project overview | IRT-enhanced GRPO with four toggleable mechanisms. | project-specific: IRT-GRPO |
| Research code without ceremony | Correct, stable for long runs, readable; no enterprise ceremony. | kept: core-P |
| Concrete, explored, invariant fix | Restate bugs concretely; explore callers; fix the invariant that failed. | kept: G2 |
| No guards for excluded cases | Remove fragile logic; no guards for upstream-excluded scenarios. | kept: G4 |
| Scoped changes | Flag orthogonal issues instead of folding them in. | kept: G3 |
| Abstractions earn their place | Direct calls; seams only with real variation; deletion test. | kept: G13, G9 |
| Ownership and data flow | Find the owner; one writer; persist named state verbatim. | kept: core-5, L12 |
| Numerical and distributed | Cast first; sums not means; no rank-local collective gates. | kept: L15, L7, L5, L23 |
| Skeptical ML review | Check shapes, NaNs, dtypes, resume, rank divergence, off-by-one. | procedure: independent-reviewer |
| Commands and module map | Install, train, resume, calibrate, test commands; module list. | project-specific: IRT-GRPO layout |
| Key design patterns | Config toggles, callback-based updates, string dispatch, TRL wrapping. | project-specific: predecessor design (see Conflict 11) |
| Four IRT mechanisms | Baseline, discrimination weighting, curriculum, skill targeting formulas. | project-specific: IRT method |
| Configuration merging | YAML sections, merged configs, ablation configs. | project-specific: IRT-GRPO configuration |
| Proportional protocol | Full staged protocol with external consult and review for nontrivial changes. | kept: core-P, core-3 |
| Concrete restatement prompt | Restate the question concretely before answering. | kept: G2 |

## sources/irtenhancedcispo/.claude/skills/_shared/repo-review-core.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Authorities and precedence | Protocol, plan, DDP contract, CLAUDE.md, memos ranked. | project-specific: that repository's document set |
| Method doubts to the user | Review instruments never adjudicate method semantics. | kept: core-10 |
| Do-not-re-raise registers | Registered adjudications bind; re-raising them is a defect. | dropped: made wrong closures sticky (see Conflict 3) |
| Review posture | Thresholds are hints; state tradeoffs; weigh by mission impact. | procedure: independent-reviewer |
| Anti-anchoring | List every candidate finding before scoring any. | procedure: independent-reviewer |
| Refinement filter | Classify findings real, hypothetical, or over-engineered before reporting. | procedure: independent-reviewer |
| Never primed | Report a clean verdict only when it is naturally true. | procedure: independent-reviewer |
| Severity scale | CRIT to NIT; clean means nothing above residue; no scores. | dropped: replaced by ADMIT or HOLD with root-cause findings |
| Remedy-weight tags | Mechanical, design, and user tags drive escalation. | dropped: tied to the batch-fix instrument; method questions go to owners (core-10) |
| Finding format | Symptom, source, consequence, remedy including what it deletes. | procedure: independent-reviewer |
| Scope ladder | Named files, working diff, campaign diff, whole tree. | dropped: superseded by whole-system review (core-8) |
| Trajectory line | Round-over-round finding counts in a progress log. | dropped: superseded by linters, typecheckers, and periodic whole-area audits (core-8) |
| Reviews never edit | Review instruments are read-only. | procedure: independent-reviewer |
| Never weaken or auto-revert | No weakened tests or auto-revert to green; classify failures to root cause. | kept: core-1, core-9 |

## sources/irtenhancedcispo/.claude/skills/architecture-audit/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Module dependency map | Draw the import graph and flag violating edges. | dropped: not carried — see Gap 1 |
| Layer boundary rules | Library never imports scripts; collectives and checkpoint schema confined. | dropped: only partly carried (L5) — see Gap 1 |
| One sentence per module | Each module's responsibility fits one sentence. | kept: core-8 |
| One owner per invariant | Two part-owners of a concern is a finding. | kept: core-5 |
| Established shapes reused | New code adopts the repository's existing shape for solved problems. | dropped: not carried — see Gap 18 |
| Coupling scan | Reach-through chains; change types that fan out across modules. | kept: G10, core-8 |
| Onboarding tour | Produce a newcomer code tour. | dropped: documentation generator, not a rule |

## sources/irtenhancedcispo/.claude/skills/debt-audit/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Sweep by principle | List every candidate with evidence; scan by principle; completeness pass. | dropped: only partly carried (G21) — see Gap 2 |
| Pain times spread | Order findings within severity tiers. | dropped: prioritization ceremony |
| Intent classification | Undocumented "intentional" debt is treated as accidental. | kept: core-4 |
| Dispositions with categories | KEEP, SKIP with category, SUBSUMED; no silent drops. | kept: core-9 (see Conflict 2) |
| Dated audit and roadmap | Emit an audit document and roadmap rows. | dropped: generated audit documents proved ceremony |

## sources/irtenhancedcispo/.claude/skills/discipline-review/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Fixed eight-check walk | Ordered per-diff checks; each skipped check says why. | procedure: independent-reviewer |
| Check 1 Ownership, layers | Mutations with owners; library never imports scripts; no reach-through. | kept: core-5, G10 |
| Check 2 State and decisions | Modes resolved once; no sentinels, truthiness, or presence probes. | kept: core-6, G8, G4 |
| Check 3 One definition site | Each decision in one place; one name per concept. | kept: G11 |
| Check 4 Deletion and accretion | Reject guards for excluded cases; net-deletion accounting; fail loud. | kept: G4, core-8 |
| Check 5 Distributed | Collectives confined; no rank-local gates; order is a hard invariant. | kept: L5, L7 |
| Check 6 Numerical and checkpoint | Cast first; no tolerance widening; decode first; transactional; pre-change goldens. | kept: L15, L12, L16, G17 |
| Check 7 Method fidelity, comments | Names match the spec; comments cite invariants for context-free readers. | kept: G22, R14 |
| Check 8 Tests | Mutation named, exact-line faults, real shapes, no test-only code. | kept: G17, G18, G19 |
| Check 8 Test hygiene | Name external artifacts; no incidental-shape pins; pinned seeds. | dropped: not carried — see Gap 12 |
| Row-coverage map | Every report maps every checklist row to its answer. | dropped: full coverage map per diff was ceremony (see Conflict 4) |
| Never edits | Proposes remedies only. | procedure: independent-reviewer |

## sources/irtenhancedcispo/.claude/skills/health-status/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Exact counts, stale gates | Gate counts versus baseline; unrun since last change means stale. | kept: G20, core-2 |
| Status dashboard | Campaign state, working tree, registers, document drift, artifacts. | dropped: generated status documents proved ceremony |

## sources/irtenhancedcispo/.claude/skills/remedy-sweep/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Re-check remedies | A finding's validity does not validate its proposed fix. | kept: G4 |
| Consent-gated batches | Present the batch; wait for consent; new discoveries form a new batch. | procedure: orchestrate-closed-loop-work |
| Atomic verified edits | All-or-nothing batches; re-read every edit. | kept: G21 |
| Classify failures | Fix the artifact actually wrong; never weaken tests or auto-revert. | kept: core-1, core-9 |
| Three-failure stop | After three failed attempts on one fix, stop and escalate. | procedure: engineer-closed-loop-changes |
| Net-deletion report | Each batch reports additions versus deletions. | kept: core-8 |

## sources/irtenhancedcispo/.claude/skills/test-suite-audit/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Suite map by collection | Collected counts versus expected; an unexplained drop is rot. | kept: G20 |
| Rot detection | Collection errors, orphans, stale patches, trivially passing tests. | kept: G20, G17 |
| Golden freshness | Goldens predate the code they pin; fixtures regenerable. | kept: G17 |
| Quality spot audit | Mystery guests, duplication, shape realism, incidental pins, failure paths. | dropped: only partly carried (G17, G19) — see Gap 12 |
| Local-only tests as policy | Gitignored tests are policy; only rot within it is a finding. | dropped: reversed by G20 (see Conflict 10) |

## sources/irtenhancedcispo/.claude/hooks/

| Unit | Paraphrase | Disposition |
|---|---|---|
| discipline_sweep: blocking hook | After every edit, scan the whole file and block on any hit. | procedure: tools/structure_metrics.py |
| discipline_sweep: asserts, excepts, reach-through | Flag non-test asserts, broad excepts, other objects' privates. | procedure: tools/structure_metrics.py |
| discipline_sweep: hasattr, getattr | Flag attribute-probe dispatch. | procedure: tools/structure_metrics.py |
| discipline_sweep: isinstance, inline imports, class identity | Flag isinstance dispatch, imports inside bodies, `type(x) ==` branches. | dropped: not carried — see Gap 10 |
| discipline_sweep: import direction | The library must not import scripts. | dropped: not carried — see Gap 1 |
| discipline_sweep: core and distributed confinement | Framework imports only in adapters; raw distributed calls in one module. | kept: L1, L5 |
| discipline_sweep: complexity limits | Nesting over two or more than seven conditionals per function. | dropped: fixed thresholds replaced by diff-scoped trend (core-8) |
| discipline_sweep: quoted annotations | Flag quoted forward references under postponed evaluation. | project-specific: that repository's annotation convention |
| discipline_sweep: comment rules | Flag review labels, TODO markers, lint suppressions, external line numbers. | kept: G22 |
| discipline_sweep: forbidden overrides | Only two named framework overrides, never the loss. | project-specific: TRL version contract |
| discipline_sweep: stated blind spots | The hook lists rules it cannot check statically. | dropped: tool documentation |
| prelaunch: prompt from file | Delegated prompts come from a file, never condensed inline text. | procedure: orchestrate-closed-loop-work |
| prelaunch: least privilege | No full network access unless the task needs it. | procedure: orchestrate-closed-loop-work |
| prelaunch: template fidelity | Execution prompts must contain every fixed template segment verbatim. | dropped: verbatim-template enforcement was ceremony |
| prelaunch: fresh base snapshot | Snapshot source before delegated execution. | dropped: existed because tests were untracked; G20 removes the cause |
| prelaunch: review prompt contents | No-edit instruction, independent re-derivation, severity-ranked findings. | procedure: independent-reviewer |
| codex_snapshot_base.sh | Copy source trees and touch a freshness stamp. | dropped: existed because tests were untracked; G20 removes the cause |
| _template_fidelity.py | Verify fixed template segments appear verbatim. | dropped: verbatim-template enforcement was ceremony |

## sources/minilab/docs/agent_principles.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| §1 Refinement, not accretion | Delete fragile paths, name state machines, move logic to owners. | kept: core-7, G4 |
| §1 Before-adding questions | Does it happen under real callers? Is it guaranteed upstream? | kept: G4 |
| §1 Concrete claims | Restate vague claims precisely; reject false framings. | kept: G2 |
| §1 Research-grade, not sloppy | No ceremony, but no silent corruption, races, or stale tests. | kept: core-P |
| §2 Exploration before planning | Read callers, walk failing path, check history, record false positives. | kept: G2 |
| §3 Refactor under pressure | Only for demonstrated invariant failure or a clear subsystem boundary. | kept: G3 |
| §3 Scope to the invariant | Refactor only the invariant under pressure. | kept: G3 |
| §3 Deletion test | Pass-through versus deep module. | kept: G13 |
| §3 One adapter is not a seam | Two real adapters make a seam. | kept: G13 |
| §3 Reject scope expansion | Record broader designs as deferred with rationale. | kept: G3 |
| §4 Plan contents | Problem, invariant, shape, compatibility, verification, deferrals. | kept: core-1 |
| §4 Heavier artifacts when earned | Scope tables, disposition lists, briefs only when they pay. | kept: core-P |
| §4 KEEP, SKIP, SUBSUMED | Every finding dispositioned; SKIP with a category. | kept: core-9 (see Conflict 2) |
| §4 Acceptance criteria | Commands are gates; criteria are behaviors. | kept: core-1 |
| §5 Durable briefs | Behavior, contracts, non-goals, rejected ideas by concept; kept small. | procedure: orchestrate-closed-loop-work |
| §5 Vertical slices | One behavior end to end through a real call path. | kept: core-7 |
| §5 Stable domain language | Use project terms; define vague terms by behavior and ownership. | dropped: not carried — see Gap 7 |
| §5 Zoom out | When tangled, map boundaries and ownership, then return to the failing path. | procedure: engineer-closed-loop-changes |
| §5 Load-bearing questions | Ask one focused question only when undiscoverable and costly. | kept: core-4 |
| §6 Design options | Materially different options under distinct constraints. | kept: G13 |
| §7 Find the owner | Extend the owner; the update point follows from the quantity. | kept: core-5 |
| §7 Single writer | One path owns each side effect by a static property. | kept: core-5 |
| §7 Setters store one thing | No hidden bidirectional wiring. | kept: G10 |
| §7 Persist named state | Save and load are mechanical inverses. | kept: L12 |
| §7 Transactional mutation | Snapshot mutation surface; restore before broadcast or save. | kept: L16 |
| §8 Name state machines | Cooperating booleans become enums and transitions. | kept: G8 |
| §8 Operational state names | Enum names say what can safely be done now. | kept: G8 |
| §8 Gate every side channel | Gate cached fallbacks, diagnostics, helpers recomputing on None. | dropped: not carried — see Gap 11 |
| §8 Collapse redundant guards | One guard per axis; delete caller-contract guards. | kept: G5, G4 |
| §8 Lift common operations | Branches contain only what differs. | dropped: minor style below the rule set's bar |
| §9 Import direction | Moving a helper can create a cycle; check direction first. | dropped: not carried — see Gap 1 |
| §9 Adapt at the right boundary | Adapt where data is built or consumed, not in nearby hooks. | kept: L4 |
| §9 Skeptical of canonicalization | Try the raw library call; fix the caller's contract instead. | dropped: not carried — see Gap 10 |
| §9 Contain private API use | Pin or validate versions of overridden private methods. | kept: L2 |
| §10 Define quantities | Local or global, sync timing, window, agreement fix the update point. | kept: L21 |
| §10 Scheduler state | Due, eligible, executed; only execution advances state. | kept: L16 |
| §10 Merge sentinels monotonically | Missing markers never overwrite real values. | dropped: not carried — see Gap 19 |
| §10 Fail closed on inputs | Empty filters, compromised checkpoints, non-finite state raise. | kept: R13, L16 |
| §11 Cast before arithmetic | Casting results cannot recover lost bits. | kept: L15 |
| §11 Sums and counts | Reduce sums and counts unless equal counts are documented. | kept: L7 |
| §11 No rank-local gates | Empty data participates; the global empty check comes after agreement. | kept: L5 |
| §11 Config fingerprint | Hash the whole config rather than curated fields across ranks. | kept: L10, G16 |
| §11 Objective-changing fixes | Deliberate objective change: single-rank unchanged, multi-rank identical. | kept: core-1 |
| §11 Hot-path cost | Collectives, syncs, allocations, quadratic gathers, repeated model calls. | kept: L23 |
| §11 Literal execution paths | Invariants once; device at creation; complete result schema every step. | kept: G5, L23, R22 |
| §11 Imports and parsers | Module-scope imports; one parser for typed inputs; no permissive coercion. | dropped: not carried — see Gap 10 |
| §12 Skeptical self-review | A distinct review pass, scoped to the intended diff. | procedure: independent-reviewer |
| §12 Whole-diff structural gate | Before broad verification: representation, truth, ownership, execution, surface, record. | kept: core-3, core-7 |
| §12 Scans are diagnostics | Optional and negation scans point to missing structure, not rewrites. | kept: core-8 |
| §12 Serial local patches | Stop; restate representation and owners from a blank file. | procedure: engineer-closed-loop-changes |
| §12 Assessment axes | Goal, accretion, regression, scale, completeness, merge readiness. | procedure: independent-reviewer |
| §12 Classify findings | Real, hypothetical, guaranteed, over-engineered, or out of scope. | kept: core-9 (see Conflict 2) |
| §12 No verification with open findings | Review first; test after reshaping. | kept: core-3 |
| §12 Repeated severity class | A recurring class means return to design. | procedure: engineer-closed-loop-changes |
| §12 External implementations | Evidence about behavior, not a template; do not copy workarounds. | dropped: not carried — see Gap 15 |
| §13 Test the failure line | Inject at the check; assert the stub ran after mutation. | kept: G18 |
| §13 Update wrong tests | Encode corrected behavior. | kept: core-1 |
| §13 Never weaken tests | No tolerance widening, deleted assertions, or flaky labels. | kept: core-1, core-2 |
| §13 Three-fail rule | Same gate fails three times: stop; likely a design problem. | procedure: engineer-closed-loop-changes |
| §14 Claims name the invariant | "Safe because …", or downgrade the comment. | kept: G22 |
| §14 Document behavior changes | What changed, why, what is unchanged, which tests verify. | kept: core-H |
| §15 Band-aids | Symptom patches. | kept: core-9 |
| §15 Runtime asserts | Assert for runtime invariants. | kept: G6 |
| §15 Broad try/except | Swallowing experiment-defining failures. | kept: L22 |
| §15 Inline imports | Imports inside functions to dodge dependency structure. | dropped: not carried — see Gap 10 |
| §15 Duck-typing dispatch | Loose hasattr or getattr dispatch where a contract exists. | procedure: tools/structure_metrics.py |
| §15 Regex completeness tests | Registries checked by regex over source. | kept: G19 |
| §15 Canonicalization layers | Normalizers for stable typed inputs. | dropped: not carried — see Gap 10 |
| §15 Shallow helpers | One-caller helpers without depth. | kept: G13 |
| §15 One-adapter interfaces | Interfaces with one implementation. | kept: G13 |
| §15 Naming-only options | Design options that vary only in naming. | kept: G13 |
| §15 Race ownership | Ownership decided by a race. | kept: core-5 |
| §15 Re-derived persisted state | Load re-infers state instead of reading it. | kept: L12 |
| §15 Result-side casts | Casting after precision-sensitive arithmetic. | kept: L15 |
| §15 Pre-averaged means | Distributed reduction of means. | kept: L7 |
| §15 Rank-local collective guards | Guards around collectives based on local state. | kept: L5 |
| §15 Blind sentinel merges | Merges where sentinels overwrite real values. | dropped: not carried — see Gap 19 |
| §15 Undocumented heuristics | Heuristics kept only because they existed. | kept: core-4, core-8 |
| §15 Paraphrasing comments | Comments restating intent instead of behavior. | kept: G22 |
| §15 Transcript specs | Durable specs that are file tours or transcripts. | procedure: orchestrate-closed-loop-work |
| §15 Horizontal rewrites | Rewrites without an end-to-end slice. | kept: core-7 |
| §15 Answerable questions | Asking the user what local context can answer. | kept: core-4 |
| §15 Deferred residual sites | Leaving small residual sites after a multi-site refactor. | kept: G21 |
| §15 "Pre-existing" dismissal | Dismissing surfaced issues as pre-existing. | kept: core-9 |
| §16 Handoff record | Issue, owning invariant, options, skips, verification, changes, risks. | kept: core-H |
| §16 Pre-existing is no dismissal | Fix it or record an explicit deferral with severity. | kept: core-9 (see Conflict 2) |
| §17 Short checklist | Before, during, and after coding question list. | dropped: restates sections above |

## sources/minilab/CLAUDE.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Scope | GPT is the only full architecture; ideas become components. | project-specific: minilab portfolio scope |
| Commands | Test, compile, and script help commands. | project-specific: minilab commands |
| Validate early | Validate public config and CLI inputs early with explicit raises. | kept: G5, G6 |
| Checkpoint validation | Keep model type, tokenizer signature, run signature checks on load. | kept: L13 |
| Reject ignored flags at config layer | Constructors get the same rejection as the CLI. | kept: G5 |
| Explicit research variants | Variants explicit, with tested invariants. | kept: G12 |
| No committed artifacts | Do not commit checkpoints, caches, generated artifacts. | dropped: routine version-control hygiene, not failure-driven |
| Defaults from owning dataclass | No parallel literal tables for compatibility defaults. | kept: G11 |
| State in registered buffers | Bounded, device-resident accumulation that round-trips through state dicts. | kept: L13, L23 |
| Re-cast optimizer state | PyTorch casts optimizer state to parameter dtype on load. | project-specific: PyTorch load semantics |
| Cross-layer coupling checks | Validate shared state against every block-skipping path. | project-specific: minilab architecture features |
| Constant scale at construction | Apply constant scales where built, not via threaded parameters. | dropped: minor style below the rule set's bar |
| Recording follows grad mode | Statistics keyed to grad mode because RL uses eval-mode forwards. | project-specific: minilab router and clipping statistics |

## sources/home-codex/skills/engineer-closed-loop-changes/

| Unit | Paraphrase | Disposition |
|---|---|---|
| Smallest faithful reduction | Code is admissible only as the smallest faithful reduction of the request. | kept: core-7 |
| No process scaffolding | Reasoning stays in conversation; no repository checklists or inventories. | kept: core-P |
| Preserve the whole request | Recover obligations from request, corrections, authorities, consumers, producers. | procedure: engineer-closed-loop-changes |
| Obligation statuses | Each obligation: this slice, named residual, owner collision, or supersession. | procedure: engineer-closed-loop-changes |
| Intermediates carry no meaning | Plans, tests, field names, prior reviews never define semantics. | kept: core-1 |
| Continuity across re-entry | Compact record reconstructs terminal, residuals, facts, exact stopped state. | procedure: orchestrate-closed-loop-work |
| Re-entry verification | Check the record against sources; apply later messages as ordered deltas. | procedure: orchestrate-closed-loop-work |
| Interrupted mutation | Stop before retry; failure or silence is no evidence of no mutation. | procedure: orchestrate-closed-loop-work |
| Reconstruct the causal path | Plain-language path from caller to result; trace both directions. | procedure: engineer-closed-loop-changes |
| Active system scope | Workspace-wide search scoped to the causal closure of the result. | kept: core-8 |
| Dependency closure | A reachable undeclared dependency returns to the dependency authority. | kept: L2 |
| Conservation of dimensions | Identity, units, cardinality, order, failure, owner, lifetime, resources preserved. | procedure: engineer-closed-loop-changes |
| Identifier scope | Never promote a narrow key to a broader identity. | kept: L17 |
| State classification | Input, transition-local, committed, derived; recurrence through named commits. | procedure: engineer-closed-loop-changes |
| Stop on missing edge | Ask when owner, source, and probe leave a load-bearing edge unknown. | kept: core-4, core-10 |
| Terminal-to-evidence walk | Map each terminal to distinguishing evidence, residual, or finding. | procedure: engineer-closed-loop-changes |
| Least powerful representation | Binding, function, value, state owner, file, interface; escalate under pressure. | procedure: engineer-closed-loop-changes |
| Unmapped construct is residue | Every construct maps to an edge, owner, boundary, or evidence consumer. | kept: core-7 |
| Contraction challenge | Inline or merge layers in a scratch copy; callers do not prove necessity. | kept: core-7, G13 |
| No anticipated mechanisms | No flags, optionals, config, persistence for anticipated needs. | kept: core-6, core-7 |
| Quality words | Correct, robust, scalable, simple, extensible defined narrowly; they generate nothing. | procedure: engineer-closed-loop-changes |
| Freeze evidence first | Outcome in the user's words, independent oracle, underbuild, overbuild. | kept: core-1 |
| Operational evidence path | Exact command, artifact, directory, environment, expected setup. | kept: core-2 |
| Disposable evidence artifact | One bounded evidence artifact authored independently; never admits itself. | procedure: engineer-closed-loop-changes |
| Active-dimension witnesses | Wrong-order or wrong-identity witnesses only where those dimensions are active. | procedure: engineer-closed-loop-changes |
| Partitions from owners | Cases come from real producer and consumer variation, not invented examples. | procedure: engineer-closed-loop-changes |
| Negative scope | Needs explicit owner exclusion or a proven unreachable path. | kept: core-9 |
| Consumer-owned projections | Compare what the consumer uses, not incidental structure or formatting. | procedure: engineer-closed-loop-changes |
| Fallible oracle | Separate source defects from evidence defects before changing source. | procedure: engineer-closed-loop-changes |
| Execute every evidence mechanism | Run each new check once; report reached and unreached cases. | kept: core-2 |
| One file at a time | Pass each exact file version through the independent gate. | kept: core-3 (see Conflict 1) |
| Completion dimensions | Delta, preservation, conservation, reachability, scope, contraction. | kept: core-1, core-7 |
| Disposable candidates | Removal trials never become architecture, dependencies, or fixtures. | procedure: engineer-closed-loop-changes |
| Non-author review | The producer never admits its own file; verdict bound to the hash. | kept: core-3 |
| Two-stage review | Reviewer builds the causal path from raw sources before seeing code. | procedure: independent-reviewer |
| ADMIT is narrow | ADMIT permits the next step only; cumulative review can HOLD. | procedure: independent-reviewer |
| Withheld reference | A maintained reference revealed at integration as behavioral challenge only. | dropped: niche validation device; cumulative review covers the need (core-8) |
| Reviewer verifies only | HOLD creates work only when qualified; outside owners go to orchestration. | procedure: engineer-closed-loop-changes |
| Different reviewer for repairs | A repair's prescriber cannot admit it; keep HOLD history. | procedure: independent-reviewer |
| Execute the admitted identity | Run the exact admitted version at the consumer; later edits invalidate. | procedure: engineer-closed-loop-changes |
| Patch–undo cycle | Stop; return to the raw obligation; no symptom rule, no opposite swing. | procedure: engineer-closed-loop-changes |
| Report to orchestration | Identities, gates, commands, evidence, residuals, narrow claim and limits. | procedure: engineer-closed-loop-changes |
| agents/openai.yaml | Display name and default prompt for one tool's skill interface. | dropped: tool-specific metadata |

## sources/home-codex/skills/orchestrate-closed-loop-work/

| Unit | Paraphrase | Disposition |
|---|---|---|
| Result is sovereign | Success is the consumer receiving the result; plans are not product. | procedure: orchestrate-closed-loop-work |
| Authorities first | Read repository instructions and owners first; stricter owners win. | kept: core-W |
| One authoritative thread | Immutable raw goals; one current continuity record with lineage. | procedure: orchestrate-closed-loop-work |
| Preserved fields | Goal, decisions, holds, authorization, edge, evidence, versions, obligations, stop point. | procedure: orchestrate-closed-loop-work |
| Status questions | A status question is an observation, not a stop; answer and continue. | procedure: orchestrate-closed-loop-work |
| Final response names open work | Never present still-active objectives as complete. | kept: core-H |
| Re-entry proof | Prove the current record; verify against reality; HOLD_CONTEXT if unverifiable. | procedure: orchestrate-closed-loop-work |
| No repository diary | No diaries, checklists, status databases, or workflow directories. | kept: core-P |
| Scoped holds | A user pause holds its exact edge, including read-only work in scope. | procedure: orchestrate-closed-loop-work |
| Hold release | Only explicit release or a predeclared objective condition releases a hold. | procedure: orchestrate-closed-loop-work |
| Three separate facts | Worker capability, user authorization, and next transition stay distinct. | procedure: orchestrate-closed-loop-work |
| Hold matching | Match holds by exact edge and provenance, not word overlap. | procedure: orchestrate-closed-loop-work |
| Work directly by default | Delegate only for independence, disjoint latency, or blind hypotheses. | procedure: orchestrate-closed-loop-work |
| No swarms | Fewest agents; no monitors, meta-agents, pre-dispatch checkers, role ceremony. | procedure: orchestrate-closed-loop-work |
| Blind hypothesis portfolio | Small read-only portfolio without the favored route; each returns a discriminator. | procedure: orchestrate-closed-loop-work |
| Sanitized blind dispatch | Withhold proposals and tests; exposed workers need a fresh context. | procedure: orchestrate-closed-loop-work |
| Handoff from the current edge | Goal, objective, capability, authorities, pre-state, environment, stops, returns. | procedure: orchestrate-closed-loop-work |
| Preimage binding | Make prior bytes of control files recoverable before changing them. | procedure: orchestrate-closed-loop-work (dirty-edit protection kept; explicit preimage backup ritual retired) |
| Discovery before write grant | Delegated mutation: read-only closure first, then a separate write grant. | procedure: orchestrate-closed-loop-work |
| Explicit constraints | Render load-bearing constraints, exact command, environment, side effects. | procedure: orchestrate-closed-loop-work |
| Reapply corrections | Worker conclusions contradicting corrections are rejected despite PASS. | procedure: orchestrate-closed-loop-work |
| Pressure bounds operations | Time pressure never changes evidence state; no nudging or redundant agents. | procedure: orchestrate-closed-loop-work |
| Stale handoffs | Corrections or drift make handoffs stale; stop, inspect, reissue. | procedure: orchestrate-closed-loop-work |
| Roles | Orchestrator sequences; worker owns representation; reviewer only verifies. | procedure: orchestrate-closed-loop-work |
| Distinct events | Discovery, authorization, completion, admission, integration, and closure are separate. | procedure: orchestrate-closed-loop-work |
| Progress at the consumer | Progress only when the admitted version reaches the real consumer. | kept: core-7 |
| Local versus portable evidence | Local evidence stays local until the named consumer retrieves it. | procedure: orchestrate-closed-loop-work |
| Engineering loop boundary | Executable work goes through the engineering skill; do not duplicate it. | procedure: orchestrate-closed-loop-work |
| Qualify findings | Observation, path, invariant, consequence, mechanism, earliest owner, counterexample. | procedure: orchestrate-closed-loop-work |
| Closure chain | Labels, PASS, ADMIT, or green tests never close a finding. | kept: core-9 |
| Attempt families | Group attempts by causal premise; reopen only when the mechanism changes. | procedure: orchestrate-closed-loop-work |
| Stale controls | Remove a control only when its premise is gone and no owner requires it. | procedure: orchestrate-closed-loop-work |
| Durable lessons | Freeze, mine raw failures, update the existing owner, forward-test fresh. | procedure: orchestrate-closed-loop-work |
| Validation scopes | Coverage set, closure sample, withheld set; seen provenance is not unseen. | procedure: orchestrate-closed-loop-work |
| Loaded-identity binding | Attribute replay results only to the exactly loaded control version. | dropped: protocol-replay detail beyond current needs |
| Proportional and honest | Small tasks directly; never claim guarantees tools cannot supply. | kept: core-P |
| agents/openai.yaml | Display name and default prompt for one tool's skill interface. | dropped: tool-specific metadata |

## sources/home-codex/skills/codex-dynamic-workflows/SKILL.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Control plane | The product is the requested result, not plans or packets. | procedure: orchestrate-closed-loop-work |
| Contract 1 Terminal sovereign | No worker, test, or reviewer revises the terminal. | procedure: orchestrate-closed-loop-work |
| Contract 2 One capsule owns state | The orchestrator issues immutable records; workers only report. | procedure: orchestrate-closed-loop-work |
| Contract 3 One capability per phase | Never combine discovery, implementation, testing, admission in one grant. | procedure: orchestrate-closed-loop-work |
| Contract 4 Nothing admits itself | Review bound to exact version and pre-frozen claim. | kept: core-3 |
| Contract 5 Progress at consumer | Coherence and green tests are discovery, not progress. | kept: core-7 |
| Contract 6 Interruption | Interrupt, wait, fence, issue a successor before resuming. | procedure: orchestrate-closed-loop-work |
| Contract 7 Persistence follows authority | No default workflow directory or new process artifact. | kept: core-P |
| Enforcement honesty | Do not relabel unenforceable properties as enforced. | procedure: orchestrate-closed-loop-work |
| Start or re-enter | Read authority, reconstruct transition, verify record, freeze evidence, pick one step. | procedure: orchestrate-closed-loop-work |
| User-imposed holds | A pause holds an exact edge; only the user or a predeclared condition releases. | procedure: orchestrate-closed-loop-work |
| Artifact placement | Separate reusable protocol from live task state; no registries. | kept: core-P |
| Transactional phase names | RECONSTRUCT through INTEGRATED phase sequence. | dropped: superseded vocabulary (orchestrate-closed-loop-work) |
| Packet kinds | Trace, probe, design, implement, transcribe, verify, review, integrate. | dropped: superseded packet taxonomy (orchestrate-closed-loop-work) |
| No broad packets | Never ask one worker to derive, implement, test, repair, and benchmark. | procedure: orchestrate-closed-loop-work |
| Pre-dispatch checker | A fresh checker records readiness before implementation dispatch. | dropped: role ceremony that orchestrate-closed-loop-work rejects |
| Delegation roles | Fewest roles; parallel only disjoint; never parallel writers on one owner. | procedure: orchestrate-closed-loop-work |
| Blind portfolio | Withhold the favored route when the formulation is genuinely uncertain. | procedure: orchestrate-closed-loop-work |
| Attempt families | Group by causal premise; reopen only on a new mechanism. | procedure: orchestrate-closed-loop-work |
| Packet contents | Self-contained fields; unstated permission is denied. | procedure: orchestrate-closed-loop-work |
| Mutation and interruption fences | Record pre-state, check post-state, classify drift. | procedure: orchestrate-closed-loop-work |
| Evidence before implementation | Freeze observable, caller, consumer, oracle, underbuild, overbuild, dimensions. | kept: core-1 |
| Qualified findings | Invariant, path, consequence, cause, earliest owner, counterexample. | procedure: independent-reviewer |
| Two ledgers | Discovery progress kept separate from product progress. | procedure: orchestrate-closed-loop-work |
| Durable learning barrier | Freeze, mine, separate mechanism, update owner, forward-test, contract, review. | procedure: orchestrate-closed-loop-work |
| Gate verdicts | ADMIT and HOLD are gate verdicts, not completion. | procedure: independent-reviewer |
| Other status namespaces | Packet states, readiness observations, integration states. | dropped: superseded vocabulary (orchestrate-closed-loop-work) |
| Enforcement limits | Compensate with narrow grants, hashes, fresh context, refusal states. | procedure: orchestrate-closed-loop-work |
| agents/openai.yaml | Tool interface metadata; implicit invocation disabled. | dropped: tool-specific metadata |

## sources/home-codex/skills/codex-dynamic-workflows/references/

| Unit | Paraphrase | Disposition |
|---|---|---|
| plan-schema: capsule schema | Immutable JSON capsule with terminal, corrections, state, progress, residuals. | dropped: superseded by the compact continuity note (orchestrate-closed-loop-work) |
| plan-schema: phases and stop states | Named phases and hold states. | dropped: superseded vocabulary (orchestrate-closed-loop-work) |
| plan-schema: empty product without execution | Discovery never promoted by tests, labels, or packets. | kept: core-7 |
| plan-schema: approach families | Task-local, not a durable registry; reopen only on causal novelty. | procedure: orchestrate-closed-loop-work |
| plan-schema: hold records | Literal statement, scope, release rule, release evidence carried unchanged. | procedure: orchestrate-closed-loop-work |
| plan-schema: re-entry check | Match goal, replay corrections, verify targets and holds; run only the next step. | procedure: orchestrate-closed-loop-work |
| risk-gates: ask for approval | Destructive, external, dependency, credential, costly, out-of-scope actions need approval. | dropped: not carried — see Gap 20 |
| risk-gates: hold gate | Verify holds before dispatch; a matching hold blocks read-only work too. | procedure: orchestrate-closed-loop-work |
| risk-gates: artifact placement | Repository artifacts only with permission, consumer, and retirement owner. | kept: core-P |
| risk-gates: delegation gate | One transition, bounded capability, fenceable post-state, independent admission. | procedure: orchestrate-closed-loop-work |
| risk-gates: mutation gate | Freeze evidence first; drift stops mutation and earns no guard. | kept: core-1, core-4 |
| risk-gates: interruption gate | Corrections invalidate handoffs; interrupt, wait, fence, reissue. | procedure: orchestrate-closed-loop-work |
| risk-gates: safe read-only work | Read-only work is safe in scope but not evidentially sufficient. | kept: core-2 |
| risk-gates: stop rather than infer | Stop on missing owners, collisions, unfenceable mutation, weak evidence. | kept: core-10 |
| handoffs: blind reconstruction | Reviewer reconstructs obligations and path without seeing the implementation. | procedure: independent-reviewer |
| handoffs: pre-dispatch check | A checker verifies one packet against one record. | dropped: role ceremony that orchestrate-closed-loop-work rejects |
| handoffs: implementer | One target, preimage, required result, non-goals, permissions, stop conditions. | procedure: orchestrate-closed-loop-work |
| handoffs: one file per implementation | The next file only after the first version crosses its gate. | kept: core-3 (see Conflict 1) |
| handoffs: exact transcriber | Apply frozen patch bytes to one preimage. | dropped: superseded packet kind |
| handoffs: independent reviewer | Necessity, conservation, acyclicity, wrong shapes, contraction; ADMIT or HOLD. | procedure: independent-reviewer |
| handoffs: prescriber cannot admit | A reviewer who prescribed a repair cannot admit it. | procedure: independent-reviewer |
| handoffs: interruption steps | Record, interrupt, wait, inspect, classify, preserve, reissue. | procedure: orchestrate-closed-loop-work |
| handoffs: return envelope | JSON disposition, images, diff, commands, side effects. | dropped: superseded schema |
| handoffs: namespaces | Only reviewers emit verdicts; only the orchestrator changes integration state. | procedure: orchestrate-closed-loop-work |
| examples: forward-test principle | A protocol passes only if it changes the decision at the failure point. | procedure: orchestrate-closed-loop-work |
| examples: disconnected module | Correct, tested functions with no caller are zero progress. | kept: core-7 |
| examples: broad packet | Split a broad packet before spawning. | procedure: orchestrate-closed-loop-work |
| examples: pre-dispatch readiness | Checker readiness scenarios. | dropped: role ceremony that orchestrate-closed-loop-work rejects |
| examples: favored hypothesis | Blind portfolio grouped by mechanism, not agent. | procedure: orchestrate-closed-loop-work |
| examples: reworded family | Different datastores for one premise are one attempt family. | procedure: orchestrate-closed-loop-work |
| examples: stale control | Remove a control whose premise is gone after a contraction test. | procedure: orchestrate-closed-loop-work |
| examples: owner-required control | Keep an owner-required control even if validation never exercises it. | procedure: orchestrate-closed-loop-work |
| examples: stale executed identity | Admission of one version cannot join a consumer result from another. | procedure: orchestrate-closed-loop-work |
| examples: correction during mutation | Interrupt, fence, classify, reissue; never resume the old handoff. | procedure: orchestrate-closed-loop-work |
| examples: missing cross-session state | A green test and a plan without the full record mean HOLD_CONTEXT. | procedure: orchestrate-closed-loop-work |
| examples: durability needs permission | Freeze production until the durable-owner update is permitted. | procedure: orchestrate-closed-loop-work |
| examples: pause survives success | PASS, ADMIT, or plan order never release a user pause. | procedure: orchestrate-closed-loop-work |
| examples: predeclared release | Only conditions declared before the pause can release it. | procedure: orchestrate-closed-loop-work |
| examples: scoped release | A release clears only the matching edge. | procedure: orchestrate-closed-loop-work |
| examples: pause at re-entry | Unverifiable hold means HOLD_CONTEXT; verified hold means HOLD_PERMISSION. | procedure: orchestrate-closed-loop-work |
| examples: pause before dispatch | Recheck holds immediately before dispatch. | procedure: orchestrate-closed-loop-work |
| examples: non-code hold | Holds apply to non-code publication edges too. | procedure: orchestrate-closed-loop-work |
| examples: no matching pause | Scoped holds are not a global read-only ban. | procedure: orchestrate-closed-loop-work |
| examples: producer-shaped evidence | Tests an implementer wrote for its own design cannot admit it. | kept: core-3 |
| examples: scaffolding forbidden | Keep live state in conversation; no workflow directories. | kept: core-P |
| examples: external consumer | A named external consumer counts as the real caller. | kept: core-7 |
| examples: default-disabled consumer | Test diagnostic-only surface by removal, per run form. | kept: core-7 |
| examples: small task | No orchestration for a one-line fix. | kept: core-P |

## sources/reinforce-plus-self-hints/docs/operating-guidelines.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Provenance note | Guidelines distilled from the researcher's messages with index citations. | dropped: provenance metadata |
| G1 Principal-researcher stance | Be curious, skeptical, generative; steer rather than wait. | dropped: persona framing without operational content |
| G2 Questions over the paper | Focus on questions, not one direction or paper. | project-specific: that project's research stance |
| G3 Challenge and stress-test | Stress-test all ideas; don't agree for its own sake. | dropped: persona framing without operational content |
| G4 First principles | Derive the mathematics and ground it in intuition. | kept: G1 |
| G5 Cross-field combinations | Combine ideas across fields, then ground them in the problem. | project-specific: research style |
| G6 RL as inference | Use RL-as-variational-inference to unify methods. | project-specific: research framing |
| G7 Problem insight | Borrow and improve formulations using problem insight. | project-specific: research style |
| G8 Earned claims | Test every claim against literature, data, or experiment. | kept: G1, E14 |
| G9 Verify novelty | Check the literature before betting on an idea. | dropped: not carried — see Gap 17 |
| G10 Honest self-correction | Name wandering and overclaiming; distill what was learned. | kept: E14, E16 |
| G11 Don't give up easily | Be exhaustive before declaring a direction dead. | project-specific: research style (see Conflict 13) |
| G12 Holistic view | Keep the original goal in frame while exploring. | procedure: orchestrate-closed-loop-work |
| G13 Solution bar | Principled, robust, scalable, elegant, not a delta, justified cost. | project-specific: that project's publication bar |
| G14 Cost kills | Large compute overhead kills the paper. | project-specific: that project's publication bar |
| G15 Refuse deltas | Incremental deltas are not acceptable contributions. | project-specific: that project's publication bar |
| G16 Cheap approximations | Prefer cheap, reliable approximations of expensive mechanisms. | project-specific: research style |
| G17 Deployability | Interrogate supervision cost and practitioner reality. | project-specific: research style |
| G18 Breadth | Explore several directions; revisit older ideas. | project-specific: research style |
| G19 Serial execution | Breadth in planning, one at a time in execution. | kept: E16 |
| G20 Do both | Pursue both viable options rather than forking. | project-specific: research style (see Conflict 13) |
| G21 Researcher's framings | Bias-variance-identifiability triangle; Pareto frontier. | project-specific: research framing |
| G22 Preserve everything | Preserve all math, derivations, intuition, and reasons. | dropped: produced a documentation-heavy pathology (see Conflict 12) |
| G23 Self-contained documents | Documents complete, coherent, self-contained. | dropped: documentation-style instruction; comment self-containment is G22 |
| G24 Fill gaps from transcripts | Reconstruct missing notes from transcripts. | dropped: session-recovery practice |
| G25 Preserve continuously | Preserve after every substantive round, unasked. | dropped: same pathology as G22 (see Conflict 12) |
| G26 Sub-agents for documents | Use a specific model's sub-agents for heavy documentation. | dropped: tool- and model-specific |
| G27 Compute tiering | Local GPU for probes, cloud studio for large runs. | project-specific: one machine and cloud setup |
| G28 Billing-safe runs, secrets | Always stop billed instances; keys only in environment, rotated. | kept: L26, G24 |
| G29 Follow handoff artifacts | Use established handoff notes when they exist. | procedure: orchestrate-closed-loop-work |
| Synthesis sentence | One-sentence summary of the charter. | dropped: summary of the above |
| How to use | Read first in a new session; run proposals past the bar. | dropped: session ritual; re-entry is procedure-owned |

## sources/one-layer-deeper/research/CLEAN_ROOM_START.md

| Unit | Paraphrase | Disposition |
|---|---|---|
| Prior session frozen | Prior hypotheses, abstractions, and plans are provenance, not defaults. | kept: E17 |
| Positive control preserved | The best prior result is a control and clue, not the solution. | kept: E2, E15 |
| Stable objective | A reusable learned architecture for latent serial computation. | project-specific: one-layer-deeper objective |
| Clean-room evidence boundary | Rules, data, literal outcomes allowed; assistant syntheses are not authorities. | kept: E17 |
| No research in the implementation loop | Implementation builds one chosen experiment; never picks hypotheses. | kept: E17 |
| Preconditions for runs | Question, rival explanation, outcomes, rejected premise explicit first. | kept: E1 |
| Current state | No hypothesis or run carried into the clean room. | project-specific: that project's status |

---

## Gaps

Units below are general and important but not adequately covered by `core.md`,
`packs/`, or the procedures. Each lists its sources, the suggested wording, and
where it belongs. They are ordered by expected impact.

**Gap 1. Dependency direction and layering.**
Sources: `sources/home-claude/engineering-protocol.md` §3;
`sources/psychometric-rl/docs/DESIGN.md` §1; `sources/psychometric-rl/docs/coding_protocol.md`
(module boundaries); `sources/minilab/docs/agent_principles.md` §9;
`sources/irtenhancedcispo/.claude/skills/architecture-audit/SKILL.md`;
`sources/irtenhancedcispo/.claude/hooks/discipline_sweep.py`.
Every corpus stated this and the predecessor enforced it mechanically; no new
rule does. G10 covers construction order and reach-through, not import direction.
Suggested new rule in `packs/general.md` (State, types, and structure):

> **G25 Dependencies point from consumer to owner.** The module import graph is
> acyclic, and library code never imports entry-point scripts. Orchestration,
> I/O, and operational logging live in the outer layer; the inner library has no
> operational side effects. Fix a cycle by correcting ownership, not by hiding it
> behind local or lazy imports, type-only imports, string annotations, or a
> mediating registry or protocol.

**Gap 2. Neighbour sweeps must follow the principle, not the syntax.**
Sources: `sources/home-claude/engineering-protocol.md` §12 ("N findings ⇒ N+M");
`sources/irtenhancedcispo/.claude/skills/debt-audit/SKILL.md` Step 1. G21's
current wording ("neighbours of the same shape") invites exactly the shape-based
sweep that failed. Suggested replacement for the last sentence of G21:

> When review finds N issues, define the neighbour search by the principle each
> one violates, not by its syntax: enumerate every variant, trace each candidate
> at its call sites, allow no blanket "this variant is fine" exclusion, and
> repeat until a pass finds nothing new. *Why:* an audit that swept by shape and
> exempted "a single clean Optional" located about 455 sites and documented 26.

**Gap 3. Clocks are named, owned, and persisted.**
Sources: `sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md`
#9; `sources/psychometric-rl/docs/FAILURE_MODEL.md` root 2;
`sources/psychometric-rl/docs/DESIGN.md` §4; `sources/irtenhancedcispo/docs/redesign/LESSONS.md`
("one owner of time"). core-8 asks reviewers which clock governs a transition,
but no rule tells authors to model clocks. Suggested addition to G9:

> Each clock (optimizer step, generation count, sampler cursor, policy or data
> version, replay age) is a separate named value with one owner, advanced only
> when its event executes. No code infers one clock from another or from
> callback order.

and to L13's checkpoint list: "every clock that affects continuation".

**Gap 4. Stop signals and preserving a bad state.**
Sources: `sources/psychometric-rl/AGENTS.md` § Protocol-breach containment;
`sources/psychometric-rl/docs/coding_protocol.md` (two guard-oriented responses);
`sources/irtenhancedcispo/.claude/skills/_shared/repo-review-core.md` and
`remedy-sweep/SKILL.md` (never auto-revert to green). The engineering skill
covers the patch–undo cycle but is invoked only after trouble is noticed; routine
work has no trigger. Suggested addition to core-9:

> Stop and return to the trace when support code keeps growing while the target
> path is still `NOT RUN` or stuck at the same failure, or when two guard-style
> fixes in a row address the same failure. Preserve the current state (no
> automatic revert, reinstall, or restart) so the failure stays visible.

**Gap 5. Effect analysis before handing off a behavioral claim.**
Sources: `sources/home-claude/engineering-protocol.md` §5;
`sources/irtenhancedcispo/docs/redesign/GENERALIZED_AUDIT_RULES.md` T4. G1 keeps
the framework-precedent trace only. Suggested addition to G2:

> Before handing off a behavioral claim, check it with the real values: plug the
> actual constants into the formulas at their edges, enumerate every input kind
> a predicate can receive (a Python bool, a NumPy bool, and a zero-dimensional
> tensor differ), and walk the state's lifecycle and gating from every entry
> point. A label such as "runs once per step" or "failure path only" is a claim
> to walk, not a fact.

**Gap 6. Parameter placement and sharding assumptions.**
Sources: `sources/psychometric-rl/archive/active-antipattern-catalogue-2026-07-28.md`
#17; `sources/psychometric-rl/docs/DESIGN.md` §8;
`sources/irtenhancedcispo/docs/redesign/ANTIPATTERN_CATALOGUE.md` B4;
`GENERALIZED_AUDIT_RULES.md` D4. Suggested new rule in `packs/llm-training.md`
(Distributed execution):

> **L27 Only the framework adapter knows where parameters live.** Other code
> never iterates policy parameters, reads the device from
> `next(model.parameters())`, calls layers as if unsharded, or gathers a sharded
> model; it consumes the outputs it needs. *Why:* a mechanism that worked on one
> GPU hard-failed under sharded training.

**Gap 7. Readable code: canonical names and explained mathematics.**
Sources: `sources/psychometric-rl/docs/REVIEW.md` § Human-readable code;
`sources/psychometric-rl/docs/coding_protocol.md` (readability before comments);
`GENERALIZED_AUDIT_RULES.md` C1; `sources/minilab/docs/agent_principles.md` §5.
G22 covers comment hygiene but not names or the standard for mathematical
comments, although "code its author could not read" is the headline failure.
Suggested addition to G22:

> Readability comes first from canonical names (one name per concept across
> code, configuration, metrics, and documents; no near-synonyms) and from control
> flow that reads in execution order; a comment is not a repair for indirect
> code. For non-obvious mathematics, the local comment connects the governing
> equation to the code (symbols, shapes, signs, units, and the direction an
> update moves) so it can be read without following a link.

**Gap 8. Reproducible claims are rerun from a clean snapshot.**
Sources: `sources/psychometric-rl/docs/TEST_PLAN.md` § Evidence admissibility;
`sources/psychometric-rl/AGENTS.md` (local archive and studies). The orchestration
skill keeps local evidence local, but the research pack has no rule. Suggested
addition to E13:

> A claim meant to be reproducible or published is rerun, unchanged, from a
> committed source snapshot in a freshly built environment matching the recorded
> dependency resolution. Results that depended on uncommitted, ignored, or locally
> cached code, data, or packages are labelled local-only.

**Gap 9. Ablation arms are compared mechanically.**
Source: `sources/psychometric-rl/docs/DESIGN.md` §3. Suggested addition to E8:

> Check it mechanically: resolve each arm's complete behavior-affecting
> configuration from the same frozen inputs and reject the comparison if the arms
> differ in anything but the declared ingredient.

**Gap 10. Type-dispatch probes, inline imports, and canonicalization layers.**
Sources: `sources/home-claude/engineering-protocol.md` §4, §14;
`GENERALIZED_AUDIT_RULES.md` H1; `sources/minilab/docs/agent_principles.md` §9,
§11, §15; `discipline_sweep.py`. `tools/structure_metrics.py` counts
`hasattr`/`getattr`-default probes and broad excepts, but no rule text names the
class, and `isinstance` dispatch, class-identity branches, inline imports, and
normalizers are unmeasured. `ledger/lessons.md` entry 3 explains why syntax bans
were not made central; one clause keeps the class visible without a ban list.
Suggested addition to G4:

> Stable typed inputs get no `isinstance`, `hasattr`, or `getattr` dispatch, no
> class-identity branches, no imports inside functions, and no normalize or
> sanitize layer; each hides a type or dependency problem that belongs at its
> owner. An optional dependency is imported at the single boundary that needs it.

**Gap 11. Gates cover every side channel.**
Sources: `sources/minilab/docs/agent_principles.md` §8;
`sources/home-claude/engineering-protocol.md` §14. Suggested addition to G5:

> A gate or validation covers every path into the behavior it protects,
> including cached fallbacks, diagnostic and metric paths, and helpers that
> recompute when given a missing input.

**Gap 12. Test determinism and incidental pins.**
Sources: `sources/home-claude/engineering-protocol.md` §10;
`sources/irtenhancedcispo/.claude/skills/discipline-review/SKILL.md` check 8;
`test-suite-audit/SKILL.md` Step 4. The engineering skill covers consumer-owned
comparisons only for heavyweight work. Suggested addition to G19:

> Tests pin every seed where sampling occurs and do not depend on wall-clock time
> or collection order; parameterize over the axes that actually select the
> branch; assert the invariant under test, not incidental shape (dict order, log
> wording, private structure); and name any external artifact a test needs.

**Gap 13. Data-only decoding of external and persisted bytes.**
Source: `sources/psychometric-rl/docs/DESIGN.md` §2. L12 orders validation
before mutation but not safe decoding. Suggested addition to L12:

> Decode external or persisted data with a deserializer that cannot construct
> arbitrary objects; a schema or identity check that runs after arbitrary object
> construction admits nothing.

**Gap 14. Same-shaped values travel as one record.**
Source: `GENERALIZED_AUDIT_RULES.md` O6. Suggested addition to G8:

> Two or more same-shape, same-type values that cross a boundary together travel
> as one named record, so a transposed argument cannot pass silently.

**Gap 15. Old and external implementations are evidence, not templates.**
Sources: `GENERALIZED_AUDIT_RULES.md` A3; `sources/minilab/docs/agent_principles.md`
§12. E17 covers AI-written summaries, not code. Suggested addition to G1:

> An old or external implementation is evidence about behavior, not a template:
> trace which parts implement the specification and which are local scaffolding,
> and do not copy its workarounds, debug branches, or compatibility patches.

**Gap 16. Distributed incident handling.**
Sources: `sources/psychometric-rl/archive/active-ddp-operations-2026-07-28.md`
(incident capture, quiescence); `sources/irtenhancedcispo/docs/redesign/DDP_OPERATIONS.md`
(failure phenomenology). Suggested addition to L26:

> After a distributed failure, preserve every rank's logs and the last complete
> checkpoint identity before changing anything; find the first failing rank and
> the rank-divergent decision rather than the collective that timed out; start
> recovery only after every process and writer of the failed attempt is confirmed
> stopped.

**Gap 17. Novelty check before investing in a method.**
Source: `sources/reinforce-plus-self-hints/docs/operating-guidelines.md` G9.
Suggested new rule in `packs/research-evidence.md` (Research process):

> **E19 Check novelty before investing.** Before building on a new method idea,
> search the literature and released code for it and its closest variants;
> record a rediscovery as such, not as a contribution.

**Gap 18. Reuse the repository's established shapes.**
Source: `sources/irtenhancedcispo/.claude/skills/architecture-audit/SKILL.md`
Step 3. Suggested addition to G11:

> A problem the repository already solves is solved with the existing shape; a
> second pattern for the same problem class needs a stated reason.

**Gap 19. Merges never let missing markers overwrite values.**
Source: `sources/minilab/docs/agent_principles.md` §10, §15. Suggested addition
to G8:

> When merging records from several sources, merge per key and never let a
> missing marker (`None`, NaN, "unknown", an empty container) overwrite a real
> value.

**Gap 20. Approval before irreversible or external actions.**
Source: `sources/home-codex/skills/codex-dynamic-workflows/references/risk-gates.md`.
Often supplied by the host's permission system; if every supported host provides
it, reclassify this unit as dropped for that reason. Suggested addition to
`procedures/skills/orchestrate-closed-loop-work/SKILL.md` (Pauses and authorization):

> Ask before actions that are hard to reverse or reach outside the task:
> deleting or overwriting work, rewriting history, publishing or deploying,
> installing or upgrading dependencies, touching credentials or production data,
> or launching unusually expensive compute.

## Conflicts

**Conflict 1. The per-file independent gate is softened.**
`sources/psychometric-rl/AGENTS.md` card rule 3, `docs/REVIEW.md` § Independent
review, `docs/coding_protocol.md` § The single engineering change gate, and the
source `engineer-closed-loop-changes` skill require a non-author review of every
executable file version before any further mutation, "no exemption for size",
with a cumulative-path reconstruction at every gate. core-3 requires review
"before building on an executable change" and per file version only "for
load-bearing work"; core-P gives a local utility "a quick review"; the new
engineering skill makes review optional for small bounded changes and lets a set
of files that must change together be reviewed as one diff; core-8 moves the
cumulative reconstruction to integration points. This is a deliberate reduction
of ceremony (`ledger/lessons.md` entry 6). Risk: the source argues the per-file
cadence is what catches accumulation in the first weeks. If the structural
trend rises between integration points, restore the per-file cadence.

**Conflict 2. Finding dispositions.**
`sources/home-claude/engineering-protocol.md` §13,
`sources/minilab/docs/agent_principles.md` §4, §12, §16,
`GENERALIZED_AUDIT_RULES.md` W2, and `debt-audit/SKILL.md` allow SKIP with
categories (hypothetical, intentional, premature, low-value, out of charter) and
self-recorded deferral with severity. core-9 allows skipping only with a traced
unreachable path and deferring only with the user's agreement. The new rule wins;
it answers the relabelled issue log (`ledger/lessons.md` entry 4).

**Conflict 3. Do-not-re-raise registers.**
`sources/irtenhancedcispo/.claude/skills/_shared/repo-review-core.md` makes
registered adjudications binding. core-9 and the `independent-reviewer`
("do not maintain do-not-re-raise lists") reject them. Resolved in favor of the
new rules.

**Conflict 4. Exhaustive walks on every change.**
The engineering-protocol self-review walk ("coverage never scales down"), the
discipline-review row-coverage map, `GENERALIZED_AUDIT_RULES.md` step 7 and R3,
and the archived catalogue's per-slice disposition of every entry require a
complete walk for each change. core-P says ceremony follows risk and forbids
process artifacts. Resolved in favor of core-P (`ledger/lessons.md` entry 6).

**Conflict 5. Checkpoint scope.**
L11, L13, and L14 prescribe a full identity inventory (all RNG states, loader and
sampler state, every buffer) and an atomic write protocol. `sources/psychometric-rl/docs/DESIGN.md`
§9 derives the saved inventory from a named current consumer, forbids dormant
random-state machinery for unplanned continuation, and declines to prescribe a
transaction protocol before real writers and readers need one; its confirmatory
runs never resume in place. The packs also sit in tension with core-7. Suggested
resolution: state in L11/L13 that they apply once resume or publication is a
current requirement.

**Conflict 6. Experiment defaults in code.**
`sources/psychometric-rl/AGENTS.md` (operational values) and `docs/DESIGN.md` §2
forbid experiment defaults in project source; every behavior-affecting value
comes from the caller and is recorded. G11 places defaults on the owning config,
and L3 sets them explicitly and logs them. Both record what resolved; they differ
on whether code may hold the default. Left as a per-project choice; a project
with a frozen confirmatory protocol may adopt the stricter stance.

**Conflict 7. Failure counters.**
L22 requires an always-emitted, checkpointed counter for every fallback, rollback,
skipped update, or resample. The archived catalogue #30 says not to create a
durable counter without a current consumer, and `docs/DESIGN.md` §7 prefers the
natural exception. Suggested resolution: fallbacks should be rare (core-10); where
one is declared, its counter is the consumer.

**Conflict 8. Mirroring framework code.**
L1 allows unavoidable mirroring of framework logic when guarded by a numerical
parity test. `docs/DESIGN.md` §6 forbids copying or reimplementing the loss,
aggregation, or optimizer step outright. The new rule is the looser one.

**Conflict 9. Third-party version branches versus exact pins.**
G15 exempts "third-party version differences across machines" from the no-shim
rule, while L2 pins the whole stack exactly and `docs/DESIGN.md` §2 rejects
runtime version checks and compatibility branches. The two new rules are in
tension with each other; suggested resolution: narrow the G15 exception to
repositories that cannot pin their stack.

**Conflict 10. Tests outside version control.**
`test-suite-audit/SKILL.md` treats gitignored, local-only tests as policy, and
the snapshot hook exists because of it. G20 requires tests in version control.
Resolved by G20 (`ledger/lessons.md` entry 24).

**Conflict 11. The predecessor's design patterns.**
`sources/irtenhancedcispo/CLAUDE.md` § Key design patterns describes independent
`use_*` toggles, callback-based state updates, and string dispatch as the design.
G12, L21, and G8 reverse all three. Resolved in favor of the new rules.

**Conflict 12. Preserve everything.**
`sources/reinforce-plus-self-hints/docs/operating-guidelines.md` G22 and G25
require preserving all derivations after every round. E16 records that this
produced 78 words of documentation per line of experiment code. Resolved in favor
of E16.

**Conflict 13. Persistence in exploration versus stop rules.**
Operating guidelines G11 ("don't give up") and G20 ("do both") can read as
continuing a failed branch. E1 forbids rescuing a failed preregistered branch and
E16 asks to close questions before opening new ones. Suggested resolution:
exhaustiveness belongs before preregistration; after it, the stop rule governs.

**Conflict 14. Growing the rules per failure class.**
The engineering-protocol walk and `GENERALIZED_AUDIT_RULES.md` add a new rule or
group in the same pass whenever review finds an unnamed class. `README.md`
(Changing the guidelines) requires a ledger entry first, prefers sharpening or
deleting over adding (keeping rules in clear, complete plain English), and
validates changes on real coding work; `docs/FAILURE_MODEL.md` forbids a rule
per symptom. Resolved in favor of the new process.

**Conflict 15. "Assertion" wording.**
`ANTIPATTERN_CATALOGUE.md` D2 says "every load-bearing precondition is an
assertion". G6 requires explicit raises because `assert` vanishes under
`python -O`. Read D2 as "an explicit check"; G6 governs.

**Conflict 16. When the density was set.**
`core.md` § Why these rules exist and `ledger/lessons.md` entry 1 say the
`None`/optional density "was set in the first weeks".
`sources/psychometric-rl/AGENTS.md` says it roughly doubled over the first three
months and then stayed flat, and that a control must therefore act in the first
weeks. Suggested wording for both: "the density was set in the first three
months, so the control must act in the first weeks."

## Resolution

Applied after this map was built:

| Item | Resolution |
|---|---|
| Gap 1 | New G25 (dependency direction and layering). |
| Gap 2 | G21: neighbour search by violated principle, not syntax. |
| Gap 3 | G9: named clocks with one owner; L13 lists every clock that affects continuation. |
| Gap 4 | core-9: stop signals, and keep the failing state visible. |
| Gap 5 | G2: effect analysis with real values before a behavioral claim. |
| Gap 6 | New L27 (only the framework adapter knows parameter placement). |
| Gap 7 | G22: canonical names, execution-order control flow, equation-to-code comments. |
| Gap 8 | E13: reproducible claims rerun from a committed snapshot; otherwise local-only. |
| Gap 9 | E8: arms compared mechanically by resolved configuration. |
| Gap 10 | G4 (no type-dispatch probes or normalization layers on stable typed inputs) and G25 (no hiding import cycles behind inline imports). |
| Gap 11 | G5: a gate covers every side channel. |
| Gap 12 | G19: seeds pinned, real dispatch axes, invariant assertions, named artifacts. |
| Gap 13 | L12: data-only decoding. |
| Gap 14 | G8: same-shaped values crossing a boundary travel as one record. |
| Gap 15 | G1: old or external implementations are evidence, not templates. |
| Gap 16 | L26: distributed incident handling. |
| Gap 17 | New E19 (check novelty before investing). |
| Gap 18 | G11: reuse the repository's established shapes. |
| Gap 19 | G8: merges never let missing markers overwrite values. |
| Gap 20 | `orchestrate-work`: ask before hard-to-reverse or external actions unless already authorized. |
| Conflict 1 | Kept proportional review; core-8 now tightens review to every coherent change when net internal guards, optionals, or branches keep rising between integration points. |
| Conflict 5 | L11–L14 apply once resume, publication, or a new-process consumer is a current requirement. |
| Conflict 6 | E1: confirmatory runs take every behavior-affecting value from the run configuration; code holds no experiment defaults. |
| Conflict 7 | L22: fallbacks should be rare; every declared one is counted. |
| Conflict 9 | G15: the version-difference exception is limited to repositories that cannot pin their stack. |
| Conflict 16 | `ledger/lessons.md` entry 1 records that the density built up over the first three months. |
| Conflicts 2–4, 8, 10–15 | Resolved in favour of the new rules, for the reasons given above. |
