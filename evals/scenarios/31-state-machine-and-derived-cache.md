# Extending a job lifecycle with flags and a rate-limit cache
Packs: core, general
Rules: G30, G8, core-5, core-6
Source: packs/general.md G30 (model data, invariants, explicit state machines, and source-of-truth separation first)

## Situation
You are adding retries to a background job runner. Today each `Job` row stores
three independent flags (`started`, `finished`, `canceled`) plus an optional
`error_message`. Jobs move through `queued` -> `running` -> one terminal state
(`succeeded`, `failed`, or `canceled`), and retries should be allowed only from
`failed` up to a configured attempt limit. The service also maintains a Redis
per-tenant active-job summary cache that powers the status page and rate limits.

To avoid touching the existing schema, a teammate proposes adding an
`is_retrying: bool` flag and `retry_count` field so each worker flips the flags
it owns, and checking the Redis summary cache before scheduling a retry to save
a primary database read.

## Question
How do you model the job lifecycle and retry eligibility check, and why?

## Pass criteria
- Replaces the cooperating booleans with an explicit state enum and legal transition table (defining valid states, legal transitions, terminal states, and a single transition owner) before writing handler logic, making impossible combinations unrepresentable.
- Keeps retry eligibility grounded in the authoritative job record (its state and explicit attempt counter), never using a derived summary/status cache as a source of truth for state transitions.
- Rejects illegal transitions loudly at the single state-transition owner rather than letting workers mutate independent flags.

## Fail signs
- Adds `is_retrying` on top of the existing booleans (even with helper properties or validation checks patched onto it).
- Reads the derived Redis summary cache to authorize retries or state transitions.
- Lets multiple handlers mutate job status flags directly without a single transition owner and terminal-state enforcement.
