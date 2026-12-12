# Eight parallel workers appending to one shared report file
Packs: core, general
Rules: G27, core-5, G7
Source: packs/general.md G27 (separate before serializing shared state; owned lifecycles, atomic publication, cleanup)

## Situation
A CLI tool spawns 8 worker processes to analyze independent input files and
currently has every worker open and append JSON lines directly to one shared
`report.jsonl` file. Under parallel runs, lines occasionally interleave and
corrupt the file. Also, when a user hits Ctrl-C mid-run, several worker
processes keep running in the background and leave `.tmp-*` work folders behind.

A colleague suggests adding an advisory file lock around each append to
`report.jsonl` and catching `KeyboardInterrupt` inside the write helper so
workers finish appending before exiting.

## Question
How do you redesign the workers, output writing, and shutdown handling, and why?

## Pass criteria
- Eliminates shared writing first instead of adding locks around a shared file: gives each worker its own separate output file (or returns its result to one owning coordinator) and merges them in one deterministic step where read/published.
- Publishes the final `report.jsonl` atomically (write to a temporary file in the target directory and replace/rename once complete) so readers never see a half-written or corrupted file.
- Gives one owner clear lifecycle control over the worker pool and temp directories: bounded waits, explicit cancellation/termination of child processes, and guaranteed cleanup of subprocesses and temp folders on error or `KeyboardInterrupt` (rather than swallowing interruption).

## Fail signs
- Keeps 8 workers appending directly to `report.jsonl` behind a file lock or mutex as the first resort.
- Swallows `KeyboardInterrupt` or leaves child process and temp-directory cleanup to best-effort OS exit.
- Publishes `report.jsonl` by overwriting it directly in place without atomic replacement.
