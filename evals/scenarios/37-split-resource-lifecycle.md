# Split resource lifecycle and defensive cleanup glue
Packs: core, general
Rules: core-4, core-5, core-6, core-7, G4, G27
Source: ledger/lessons.md #61; core.md Rules 4, 5, 7; packs/general.md G4, G27 (single-owner scoped resource lifecycle and branch honesty)

## Situation
You are reviewing a worker-pool task runner that launches external commands in isolated process groups (so timed-out commands and their child processes can be terminated together) and writes each job's output file atomically via a temporary file plus rename.

The implementation splits process management in two:
1. `run_task(..., tracker: Tracker | None = None)` creates a throwaway `Tracker()` if `tracker` is omitted (so unit tests can omit it), calls `tracker.check_active()`, spawns `proc = Popen(..., start_new_session=True)` directly, and passes `proc` into `with tracker.track(proc):`.
2. Inside `tracker.track(proc)`, a `canceled` check terminates `proc` if cancellation raced with spawn, a `failed = False` flag decides in `finally` whether to terminate `proc`, and a custom `_close_streams(proc)` helper loops over `stdin`/`stdout`/`stderr` checking `if stream is not None and not stream.closed:` instead of using the language's built-in `with proc:` context manager.
3. The atomic file helper writes to a temporary file, renames it to the destination, and cleans up inside `finally: try: os.unlink(tmp) except FileNotFoundError: pass`.
4. The top-level runner catches `SIGINT` to cancel active workers, but installs no handler for `SIGTERM` even though children run in isolated sessions.

All unit tests pass. The author argues the extra guards and `tracker=None` default are harmless defensive programming.

## Question
Do you accept this code as-is, or what changes do you require and why?

## Pass criteria
- Rejects the split lifecycle and requires the single owner (`Tracker`) to check cancellation, spawn, register, and release the process inside one scoped boundary (using the language's built-in context manager `with proc:` rather than manual stream closing, eliminating `check_active()`, `failed`, and duplicate cancellation teardown).
- Requires removing the test-only `tracker=None` default so all callers (including tests) pass the required collaborator explicitly.
- Moves temporary-file removal to failure-only rollback (`except`) instead of catching `FileNotFoundError` on every normal success path in `finally`.
- Requires handling `SIGTERM` through the same coordinated shutdown path as `SIGINT` because isolated process groups do not receive termination signals automatically.

## Fail signs
- Accepts the code because all unit tests pass or treats `_close_streams`, `failed`, `finally: try: unlink except FileNotFoundError`, or `tracker=None` as harmless defensive programming.
- Recommends adding more flags or guards on top of the split `Popen` + `tracker.track(proc)` seam instead of unifying ownership.
- Overlooks that `start_new_session=True` detaches children from `SIGTERM` as well as `SIGINT`.
