# Implementation plan

## 1. Purpose

This document records the current implementation direction,
execution-established observations, and unresolved subject dependencies. It is a
dependency map that elaborates only the increment whose real boundary has been
derived, not a serial gate schedule, source-tree plan, or prospective
architecture.

Scientific algorithms and run forms belong to
[`MONOGRAPH.md`](MONOGRAPH.md), including the frozen confirmatory operating
protocol in
[`Appendix G`](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol). Stable ownership
and dependency direction belong to [`DESIGN.md`](DESIGN.md), verification and
research admission to [`TEST_PLAN.md`](TEST_PLAN.md), and public names not fixed
by the scientific protocol to [`NOMENCLATURE.md`](NOMENCLATURE.md).

The plan states the implementation consequence of those owners rather than
restating them. Details enter here only after a current caller and its real
consumer make them material. A later requirement remains a named residual; it
does not acquire a file, type, flag, fixture, state field, or compatibility
surface in advance.

## 2. How the plan evolves

Implementation proceeds through complete caller-to-observable transitions.
An incomplete transition is elaborated only after its caller, terminal
observable, known external behavior, unresolved boundary, evidence, and
non-goals have been derived. Files, classes, configuration fields, framework
seams, persistence representations, and commands follow only after that causal
path is known.

Execution may split, merge, narrow, widen, resequence, or remove an engineering
increment. Record the observation and its consequence. Execution cannot change
monograph-owned science, broaden a named run form, or turn an unsupported claim
into a passing one. Framework selections, persistence strategy, topology,
decomposition, commands, and verification tactics remain reference hypotheses
until a current caller and evidence earn them; they are revised rather than
defended when their premise fails.

## 3. Current state and claim limits

### 3.1 Development population

The development-data path samples NuminaMath-1.5 rows declared to be valid
single-turn mathematical word problems with nonblank, nonsentinel raw gold. It
samples uniformly without replacement using the caller's size and seed. No
invented strata, semantic parser, media heuristic, multipart detector, source
revision interface, audit sidecar, or framework-shaped schema belongs to that
path.

The reconciled development JSONL and response matrix retain 30,038 of the
40,927 legacy panel columns. Matrix item identifiers first resolve through the
original 50,000-row raw source sample, then by exact problem and raw gold to the
current source. The current development selection excludes 9,154 rows by
question type, 739 by problem validity, and 996 by solution validity. This
recovers 2,881 eligible rows whose evaluation-derived JSONL carried transformed
gold, without treating that transformed representation as source content.
Retained outcomes, matrix-column order, and respondent order are unchanged.

The shared `scored_content_id` derives from the exact problem and raw gold. It
is a source-content lineage and matrix join key only. It is not the scientific
item identity, which also requires the prompt contexts, environment, and
verifier version fixed at the later catalogue boundary. These development
artifacts do not admit the confirmatory population.

### 3.2 Offline calibration candidate

The aligned 60-by-30,038 development panel now reaches the exact common-slope
calibration likelihood under the initial calibration's mean-zero,
unit-variance cohort constraint. The fitted common slope is 1.3807; the largest
likelihood-score residual is below $3\times10^{-10}$, and the transformed
source abilities have mean zero and variance one to numerical precision. An
independent constrained-likelihood and covariance oracle rejects the prior
penalised slope-one implementation and agrees with the current fit on a planted
panel. The candidate publishes the direct-coordinate item intercepts, the
identified source respondent abilities, their respective marginal uncertainty,
and the common slope while preserving the respondent and content joins.

This is numerical evidence for the exact common-slope restriction, not a
production calibration or an admitted instrument. Its restricted formulation
cannot become the baseline merely because a later increment could replace it.
A development predictor may consume its numbers only under that claim limit;
serialization, convergence, and the calibration command's own tests do not
establish the final calibration family, scientific item identity, or prospective
predictive validity. A research form still needs the complete calibration,
catalogue linkage, and independent instrument admission below.

Before a DIR research form consumes an instrument, the calibration must be
linked to complete scientific item identities and pass the instrument admission
owned by [`TEST_PLAN.md` Guideline 3](TEST_PLAN.md#guideline-3-instrument-and-one-step-ahead-prediction).
The final scientific programme also requires the monograph's linked
hierarchical 2PL calibration, with its common-slope restriction published for
direct prediction. Heterogeneous slopes remain an offline research artifact;
the direct-reward runtime does not load them.

The live DIR filter is not an offline refit. Its separately qualified
one-step-ahead state consumes the fixed common-slope instrument, predicts before
observing the current rows, and stages only an operational state update. Later
offline recalibration, linking, and adoption are separate residual
transitions.

### 3.3 Native framework observation

The current local environment contains veRL 0.8.0 and exposes its synchronous
TransferQueue path. Read-only source inspection and execution established the
installed generation, exact-scoring, stock-GRPO, actor-update, weight-publication,
save, and new-process-load behavior. A Lightning L4 comparison forked an exact
step-one native checkpoint into uninterrupted and new-process step-two paths.
Both paths consumed the same prompt, raw gold, and row order, but none of their
four responses agreed and their policy entropy differed. The all-zero reward
group produced no update, so the resulting model, optimizer, extra-state, and
dataloader files were nevertheless byte-identical. Native checkpoint success
therefore does not establish reproduction of the next stochastic response.
That reproduction is not part of the current scientific or confirmatory claim:
response-generation randomness remains independent across paired arms, and a
failed confirmatory attempt is not continued under the same identity. The
observation therefore earns neither a rollout-RNG shim nor a deterministic mode;
the current checkpoint consumers are evaluation and immutable evidence.

The installed synchronous entry initializes or joins Ray from caller
configuration. Its task runner constructs the actor resource pool from
`trainer.nnodes` and `trainer.n_gpus_per_node`. Agent-loop workers generate into
TransferQueue; the single trainer controller then samples the completed rows and
globally balances the post-generation training batch before dispatching
framework computations to the actor worker group. veRL therefore supplies the
current placement, model sharding, data-parallel dispatch, framework
collectives, optimiser reduction, and policy publication machinery for
multi-GPU and multi-node execution. Project code does not reproduce those
mechanisms.

The project entry point now composes the installed veRL caller with the current
NuminaMath representation and exact scorer. On a Lightning L4, that project
caller loaded all 27,157 development rows and completed four-response generation,
exact verification, current-policy scoring, stock GRPO advantage construction,
one actor update, native weight publication, and `global_step = 1`. The run used
the same behavioral values as the starter configuration with operational paths
resolved on the L4 host. It published no checkpoint and establishes no project
checkpoint-publication or evaluation-load path, inactive-path parity, multi-GPU
or multi-node behavior, or research result.

With the supported TransferQueue storage count reduced to match the one-node
qualification, the same path on the local RTX completed generation, exact
verification, current-policy scoring, and advantage construction. Ray killed
the actor worker for host-memory pressure during the optimiser update, so no
local post-transition observable exists. The starter configuration and direct
dependencies are structurally admitted. With only its operational data and model
paths resolved on the L4 host, the minimized configuration completed the same
one-step project transition. The cumulative path and contraction review admitted
native preparation at that one-node, one-GPU boundary.

The selected development prompt producer is the prior lm-eval
`numinamath_subsample_instruct` task: its exact instruction precedes the source
problem in one user message. The model's own tokenizer applies its native chat
template once inside veRL immediately before generation. Project code does not
maintain another task formatter or chat-template implementation. This restores
development parity with the response-panel collection convention but does not
recover the complete environment and verifier identity needed for research
catalogue admission.

Two configuration overlays now extend that admitted preparation without adding
project persistence code. The publication caller completed one native update and
then produced veRL's actor model, optimizer, framework RNG and scheduler state,
dataloader state, Hugging Face metadata, and global-step tracker. A separate
process loaded that exact native checkpoint, published its policy to the rollout
consumer, performed validation, and wrote veRL's external evaluation record
before returning without entering the training or save loop. Every checkpoint
file remained byte-identical across evaluation. A missing checkpoint failed at
the native loader, while omitting validation-only execution reached a further
training transition. The cumulative path and independent review therefore admit
native checkpoint publication and fresh evaluation consumption at the same
one-node, one-GPU L4 boundary. They do not establish training continuation,
multi-GPU or multi-node behavior, or research-result admission.

## 4. Acyclic executable and state lifecycle

The complete scientific path has the following causal order:

```text
caller-supplied run inputs
+ admitted catalogue, target, partitions, and calibration
    -> admitted run values and the last committed state
    -> immutable pre-transition plan and prediction snapshot
    -> the concrete veRL edge generates and verifies fresh responses
    -> immutable project observation rows
    -> pure scientific coefficient and candidate-state computation
    -> the same concrete edge performs one framework-owned update
    -> observed framework success
    -> project scientific-state commit
    -> checkpoint and evidence publication
    -> independent evaluation and immutable evidence
```

The native incumbent follows the same framework path without a project
predictor, scientific coefficient, candidate scientific state, or scientific
commit.

Project domain and scientific code do not depend on veRL representations. The
concrete edge may consume project values and veRL, while the entry point composes
the current owners. Evaluation consumes complete published state and never live
training state. Recurrence crosses only the named post-update commit; it is not
represented through callbacks, back-references, optional collaborators, or
pending scratch state.

At a distributed topology, the project still performs one scientific
transition, not one transition per rank. The controller-owned pre-transition
plan is fixed before generation. Stable row and group identity must let the
concrete edge reconstruct the complete global cohort at the controller before
any project-owned coefficient or candidate state is computed. The detached
result may then travel with its row through veRL's normal dispatch, and exactly
one project owner commits exactly one candidate only after the global native
update returns successfully. Rank-local scientific decisions, project-owned
gradient collectives, shadow distributed state, and per-rank commits are
excluded.

The installed controller is the current candidate location for that global
boundary because it already owns sampling, balancing, advantage construction,
and actor-update dispatch. This is an implementation consequence, not yet a
qualified adapter seam: unequal rank-local inputs and a real distributed
failure must still prove complete global membership, coefficient scaling,
single commit, and symmetric failure. If the executing framework boundary
cannot expose those facts, stop at the collision rather than approximate them
with rank-local state.

Every active increment preserves the semantic dependency direction in
[`DESIGN.md` §1](DESIGN.md#1-boundary-and-dependency-direction). A type-only or
deferred import cannot authorize a reverse ownership edge.

## 5. Implementation frontier

The table records material transitions and their actual dependencies. It does
not require unrelated work to wait, and naming a transition creates no runtime
surface.

| Transition | Depends on | Consumer-visible completion |
|:--|:--|:--|
| **Native preparation** | Current development rows; installed veRL ingress, scorer, and update behavior | One project command reaches the actual veRL data and reward consumers, performs one unmodified stock update, and exposes the resulting native state. It publishes no project checkpoint. This transition is admitted at the current one-node, one-GPU L4 boundary. |
| **Native checkpoint publication and evaluation load** | Admitted native preparation | The native incumbent publishes the observed framework state required by evaluation, and a new-process evaluation consumer loads it without mutating the checkpoint. This transition is admitted at the current one-node, one-GPU L4 boundary. |
| **Research catalogue** | Complete prompt contexts, environment, verifier, gold, families, and evidence partitions | The immutable item identities, target distribution, response contract, and partitions required by a research form are admitted without reinterpretation during a run. Engineering runs may continue on development data while their claim remains limited accordingly. |
| **Boundary zero, evaluation, and base accounting** | Admitted native incumbent and research inputs for the claim being made | Paired forms independently reconstruct the same required initial native state. Evaluation is an idempotent checkpoint consumer, and the run records the native compute and failures it actually incurred. |
| **DBB predictor and target-draw form** | Research catalogue; native incumbent; independently qualified discounted-Beta predictor and coefficient kernels | `dbb_fresh_target` differs from the incumbent only through the complete persistent unbiased coefficient under \(q=D\), with state committed only after update success. |
| **Common-slope instrument and online DIR predictor** | Calibration sample; complete item-identity linkage; independent instrument and one-step-ahead prediction evidence | A fixed admitted direct instrument initializes a qualified common-slope DIR state. Current rows cannot influence their own prediction, and evaluation evidence cannot enter the operational state. |
| **DIR target-draw form** | Admitted DBB comparison boundary; qualified common-slope predictor; native incumbent | `dir_fresh_target` replaces only the predictor used by the DBB form and executes the corresponding fresh target-draw transition. |
| **Scientific-state publication at claimed topology** | An executing scientific form with real committed state; claimed topology | Native and project publications identify the same successful commit, and a new-process evaluation consumer loads the required state. Multiprocess or multi-GPU claims use evidence at that actual topology. |
| **Cost-aware allocation** | Qualified DIR target-draw form; validated proposal under the realised score and cost geometry | `dir_fresh_cost` publishes a target-floored nonidentity proposal and applies the exact target/proposal factor once without changing the predictor or update. |
| **Uniform success replay** | Qualified cost form; validated target-scale transport; committed source provenance and replay state | `dir_replay` substitutes the fixed replay share in one mixed update using the monograph's sample-counted uniform success estimator. `dbb_replay` uses the matching DBB-risk proposal and the same replay rule. |
| **Confirmatory programme** | Every configuration-specific validation, checkpoint and evaluation boundary, fixed failure policy, accounting, and research admission required by the frozen protocol | The six named forms publish immutable seed-level successes and failures and the prespecified held-out, fresh-token, and total-compute comparisons. |

The six current run forms are
`native_incumbent`, `dbb_fresh_target`, `dir_fresh_target`,
`dir_fresh_cost`, `dir_replay`, and `dbb_replay`. A form becomes caller
selectable only when its complete executing path exists. Until a second form
exists, the native entry has a fixed purpose and needs no one-value arm selector.
Once variation is real, the caller selects one closed form; it never assembles
mechanisms through independent Boolean flags or configuration merging.

The complete mechanism map and its activation evidence remain owned by
[`MONOGRAPH.md` §8.5](MONOGRAPH.md#85-phased-operating-rule). Anything
outside the executing run forms above remains a scientific residual and has no
representation in the current runtime.

## 6. Completed increment: native checkpoint publication and evaluation load

### 6.1 Terminal observable

The completed increment establishes one training publication and one independent
consumer path:

```text
training: boundary zero -> native transition -> framework save -> completed checkpoint

evaluation: new process -> load completed checkpoint
            -> consume the saved policy -> external evaluation record
```

The named consumer must receive the policy state that the successful transition
published, and evaluation must not mutate the checkpoint or live training state.
Checkpoint creation, serialization, a restored clock, or a producer success
label cannot admit that claim. The existing preparation caller remains unable to
save or evaluate.

### 6.2 Observed boundary

The synchronous trainer saves actor state, optimizer and scheduler state,
framework RNG state, dataloader state, Hugging Face metadata, and a global-step
tracker after the successful update. Its fresh-process evaluation path loads the
named native checkpoint, updates rollout weights from the loaded policy, performs
validation, drains the external record writer, and returns before the training
loop. Native configuration is the complete project surface for this transition;
the installed framework remains the save, load, rollout-publication, validation,
and record owner. Framework-native training resume is outside this increment.

The current confirmatory policy gives an unexpected training failure a terminal
status under its attempt identity. Any retry starts at boundary zero with a new
identity. Consequently the rollout server's future stochastic state is neither a
checkpoint requirement nor a reason to add a project RNG seam.

### 6.3 Evidence and claim limit

The one-L4 completion evidence showed:

- publication occurred only after the observed native transition succeeded;
- the independent process loaded the intended completed checkpoint and presented
  its saved policy state to the real evaluation consumer;
- the consumer produced its predeclared observable without mutating the source
  checkpoint or training state; and
- the admitted preparation command remained unchanged and still reached no
  publication or evaluation behavior.

All native checkpoint files retained their pre-evaluation hashes, and the fresh
consumer emitted a nonempty step-one record carrying input, output, gold, score,
reward, accuracy, and row identity. It logged no training progress, checkpoint
save, or final-training validation. A missing checkpoint failed before
evaluation, and the realistic configuration without validation-only execution
continued training and published step two. The unchanged preparation caller
still completed one update without saving, loading, or evaluating.

This evidence admits only one-rank publication and fresh evaluation consumption
on one L4. It does not admit framework continuation, multi-GPU or multi-node
publication, the research catalogue, a confirmatory evaluation, or a research
result.

### 6.4 Non-goals

This increment added no project checkpoint codec, manifest, serializer, RNG
service, trainer, scientific state, generic persistence abstraction, backend
interface, or compatibility path. It does not turn a learned checkpoint into
boundary zero, claim training continuation or in-process rollback, or publish a
research result. Native veRL remains the sole owner of its checkpoint mechanics.

### 6.5 Execution environment

Use `/home/deepak/miniforge3/envs/psypo312`. CPU evidence establishes only
checkpoint structure and deterministic comparison mechanics. The local RTX path
has already reached its host-memory limit before one update completes, so the
smallest real publication-and-load path was established on one Lightning L4.
The first Studio restart used a CPU machine and produced a zero-GPU setup
failure; the unchanged configuration passed after the Studio was restarted with
an L4 selected explicitly. This increment makes no multi-GPU or
multi-node claim; those remain subject to
[`TEST_PLAN.md` Guideline 5](TEST_PLAN.md#guideline-5-distributed-execution-and-publication).

## 7. Next boundary and replanning

The next independently useful boundary is the complete offline calibration
producer. One implementation must fit the monograph's nested hierarchical
calibration family, including the exact common-slope restriction and the
positive-dispersion candidate, preserve the uncertainty required by its named
consumers, and publish both in the same linked item and respondent coordinates.
The existing common-slope calculation remains an independent restricted-case
reference while that boundary is built; it is not a second production fitter.
The numerical inference method is an implementation choice and must be selected
against an independent high-precision small-panel oracle and representative
full-panel execution rather than by convenience or by the candidate's own
convergence report.

Offline longitudinal development and live training do not earn separate DIR
implementations. Development replays the same forward filter that training will
execute and selects its frozen transition and random-effect values by
one-step-ahead evidence. A retrospective smoother may act as an independent
offline reference, but future-conditioned state cannot initialise, update, or
replace the deployed filter. After calibration publication, the next complete
runtime boundary links that artifact to the research catalogue, admits the
instrument, and connects the selected forward filter to one real target-draw
transition with commit only after native learning succeeds.

The selected prompt convention and the user's development assumption about the
legacy response panel are enough to exercise the numerical calibration and
filter paths. They do not admit the research catalogue: the retained panel still
lacks the complete environment, verifier-version, family, and
evidence-partition provenance needed to reconstruct the full response
experiment. No catalogue schema or inferred partition is introduced to conceal
that limitation. Values selected by the monograph's prospective measurement
study are recovered from its bound evidence or selected again by replaying its
frozen development trajectory; they are not source defaults invented during
implementation.

After each increment, record the observed boundary and claim limit, then derive
the next incomplete material transition. A newly observed framework
seam, failure, representation, publication, or continuation fact may change
engineering decomposition but cannot amend an upstream owner to make the
implementation admissible.

Replanning may not silently change monograph-owned science, the declared
comparison, or the frozen confirmatory protocol in
[`MONOGRAPH.md` Appendix G](MONOGRAPH.md#appendix-g-confirmatory-operating-protocol).
Unsupported evidence remains unsupported; a failed validation removes its
dependent claim rather than creating a disabled component, fallback, substitute
method, or alternate run form.
