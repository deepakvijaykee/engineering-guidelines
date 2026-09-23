# Retired distributed operations runbook

This is the exact active `docs/DDP_OPERATIONS.md` body retired on 2026-07-28,
preserved as historical evidence. It is not an active authority or an executable
runbook. Its ownership statements and relative links record the former active
context and are not current routing.

---

# Distributed operations runbook

This document is the operator runbook for a distributed job. It does not define
distributed ownership, recovery, selected topology, launch commands, or
verification gates:

- [`DESIGN.md` §8](DESIGN.md#8-distributed-and-device-boundary) owns the stable
  distributed and device contract;
- [`DESIGN.md` §9](DESIGN.md#9-persistence-and-exact-recovery) owns recovery;
- [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) owns work-packet dependency
  order; and
- [`TEST_PLAN.md` Gate 5](TEST_PLAN.md#gate-5-distributed-exact-recovery) owns
  executable distributed and continuation evidence.

Operational actions never qualify a scientific claim. A required test,
publication, or continuation gate that has not passed remains `NOT RUN` or
failed even when the job or launcher reports success.

This runbook becomes executable only when the current caller supplies the launch
and termination actions, attempt identity, observable quiescence condition, and
records named below. Until then distributed operation is `NOT RUN`; this
document does not invent substitutes.

## Before launch

Use the exact caller inputs frozen for the attempt. Do not change world size,
backend, sharding, environment, retry policy, or recovery source at the
terminal.

Record the job or launcher identity, process and device topology, code and
dependency identity, run and attempt identity, and the supplied log, checkpoint,
evidence, and output locations. Record the startup capacity-preflight result
required by the active run.

Launch only after prerequisite qualification and lower evidence rungs have
passed. A qualification launch supplies rather than presupposes the hardware
rung it is meant to test. Availability of more devices is not permission to use
an unqualified topology for a research run.

## During execution

Monitor the records already emitted by the current runtime. Do not add
diagnostic collectives, barriers, retries, row filtering, or environment
changes to a live confirmatory attempt.

On any declared fatal outcome, invoke only the termination action frozen for the
current caller. Examples of fatal observations include:

- a rank exit or exception;
- a collective timeout or communicator abort;
- disagreement in run, snapshot, membership, or recovery identity;
- a non-finite or failed native transition;
- loss of checkpoint or evidence storage; or
- an explicit publication failure or deadline outcome from the current
  runtime.

Do not begin recovery until the job or launcher is terminal and the supplied
quiescence evidence confirms that no rank, worker, request, or writer from the
failed attempt remains live. If the current caller does not supply a termination
action and observable quiescence criterion, distributed operation is `NOT RUN`.

## Incident capture

Preserve the complete attempt before changing code, dependencies, configuration,
or infrastructure:

- job or launcher status and exit reason;
- stdout and stderr for every process;
- first failing rank, operation, and timestamp;
- the frozen caller inputs and execution identity;
- the last published complete recovery-unit identity;
- incomplete candidate paths, without treating them as loadable; and
- resource and wall-clock records through the failure.

Apply the read-only failure investigation in
[`coding_protocol.md`](coding_protocol.md#investigate-failures-before-changing-code).
Do not hide the attempt, replace its seed artifact, or manually retry a row,
rank, or transition.

## Recovery

The recovery publication owner, not an operator-selected directory, chooses the
last complete unit. After quiescence, start the normal resume entry point under
the unchanged execution identity and caller inputs. Observe a fresh attempt
identity linked to the failed attempt and selected recovery unit. Preserve the
terminal, load, and continuation records actually emitted. Gate 5 qualification
must already have passed; a recovery attempt does not rerun or replace that
uninterrupted-versus-restart oracle.

If current construction supports reconstruction from boundary zero and no
positive complete unit exists, use that declared path. Otherwise the run is not
recoverable. Never load an incomplete candidate, combine components from
different units, or claim in-process rollback after dependency-owned mutation
may have begun.

Any change to the frozen execution identity requires a new qualification and
run identity. A load or execution-identity failure terminates recovery; repeated
restarts do not convert it into an approximate-resume claim.

## Completion

Job or launcher completion is necessary but not sufficient. Mark the attempt
operationally complete only after recording the terminal status and every
published recovery, evaluation, and evidence identity required by the active
protocol. Presence or producer status does not establish admissibility; the
independent evidence owner decides whether the attempt can enter a scientific
claim.

The applicable test report records the actual CPU, local-GPU, multiprocess, and
multi-GPU rungs separately.

Failed, aborted, restarted, and insufficient-evidence attempts remain visible in
the evidence required by the active protocol, including seed-level evidence for
confirmatory runs.
