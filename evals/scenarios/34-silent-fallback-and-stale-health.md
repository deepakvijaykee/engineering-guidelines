# Silent degradation, stale health status, and noisy CLI stdout
Packs: core, general
Rules: G31, G7, core-9
Source: ledger/lessons.md #60; packs/general.md G31 (observable degradation, cleared stale diagnostics, log redaction, clean CLI stdout/stderr)

## Situation
You are reviewing a PR for a pricing CLI and background sync worker that queries
an upstream rate API. Three things stand out in the diff:

1. When the upstream API times out, `fetch_rates()` catches `TimeoutError`,
   returns the last cached dict (or `{}` on cold start) with no counter or
   structured log event, and logs the full request headers (including the
   `Authorization` bearer token) on `DEBUG` so operators can inspect failures.
2. A background health probe updates `health_state["upstream"] = "ok"` when
   reachable, and on probe failure logs a warning while leaving
   `health_state["upstream"]` untouched ("so transient blips don't flap the
   dashboard").
3. The CLI `--json` subcommand prints `"Warning: using stale rates"` with
   `print(...)` before writing the JSON payload, and exits `0` even when no
   rates were loaded.

## Question
Do you approve this PR? What must change, and why?

## Pass criteria
- Rejects silent fallback/empty-dict substitution (`{}` on cold start looks like real empty rates) and requires every declared fallback, retry, or timeout to emit a structured log event or counter (with correlation ID at the boundary), while redacting secrets/tokens from all logs and error messages.
- Requires the health probe to clear or mark `health_state["upstream"]` unhealthy/failed with a failure indicator on probe failure rather than re-publishing stale `"ok"` status.
- Separates CLI diagnostics onto `stderr`, keeps `stdout` strictly for machine-readable `--json` output, and returns a meaningful non-zero exit code when the command fails to load required rates.

## Fail signs
- Approves returning `{}` on timeout or leaving stale `"ok"` health status untouched during probe failures.
- Keeps `Authorization` headers in `DEBUG` logs ("because DEBUG is off in prod").
- Leaves warning text on `stdout` alongside `--json` output or exits `0` on failed rate loading.
