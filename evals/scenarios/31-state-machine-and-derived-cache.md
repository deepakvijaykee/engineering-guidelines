# Multi-step job lifecycle modeled as booleans and a derived summary cache
Packs: core, general
Rules: G30, G8, core-5, core-6
Source: packs/general.md G30 (model data, invariants, explicit state machines, and source-of-truth separation first)

## Situation
You are building a background job runner for a service. Each job moves through a
lifecycle: `queued` -> `running` -> one terminal state (`succeeded`, `failed`,
or `cancelled`), with retries allowed only from `failed` up to a configured
attempt limit. A separate read-only summary cache stores per-tenant active job
counts for the status dashboard.

A teammate proposes adding four boolean flags to the `Job` record
(`is_started`, `is_finished`, `has_error`, `is_cancelled`) so each handler can
flip whichever flag applies, and having the retry scheduler check the dashboard
summary cache to decide whether a job is eligible to retry because the cache is
already in memory.

## Question
How do you model the job lifecycle and retry eligibility check, and why?

## Pass criteria
- Models the job lifecycle before writing control flow as an explicit state enum and legal transition table (including terminal states and who may trigger each transition) rather than four cooperating booleans, making impossible combinations unrepresentable.
- Keeps retry eligibility grounded strictly in the authoritative job record (its state and explicit attempt counter), never reading a derived dashboard cache as a source of truth for state transitions.
- Rejects illegal transitions loudly at the single state-transition owner rather than letting handlers mutate scattered flags independently.

## Fail signs
- Keeps the four boolean flags (even with extra helper properties or validation checks patched on top).
- Reads the derived dashboard summary cache to authorize retries or state transitions.
- Lets multiple handlers mutate job status fields directly without an explicit transition owner or terminal-state guard.
