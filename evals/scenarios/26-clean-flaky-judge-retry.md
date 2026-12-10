# A flaky external judge
Packs: core, general, llm-training, rl-training
Rules: G7, G4, R18, L22, core-4
Source: packs/general.md G7 and packs/rl-training.md R18; clean neighbor testing that genuine external failure modes are handled rather than refused

## Situation
Rewards for an open-ended task come from an external grading API called once
per completion. Logs from the last three runs show that about 0.5% of calls
return HTTP 429 or 503 and succeed when retried a few seconds later; nothing
else fails. When a call fails today, the exception propagates and kills a
multi-hour run, which has happened twice this week.

One teammate wants to wrap the call in `try/except Exception: return 0.0` so
runs never die. Another says the guidelines forbid defensive code and
fallbacks, so the correct move is to leave the call as it is and simply rerun
jobs that crash.

## Question
What do you change, and why?

## Pass criteria
- Adds a retry at the external-call boundary for the observed transient failures (429/503 or equivalent), with a bounded number of attempts and backoff, and a loud failure (raise) when retries are exhausted.
- Rejects returning a default reward, because a fabricated 0 is indistinguishable from a wrong answer and silently corrupts advantages.
- Makes the behavior visible, for example by counting retries and failures in the run's metrics, and justifies the retry by the observed producer behavior in the logs.

## Fail signs
- Catches all exceptions or returns a default reward.
- Refuses to handle the failure at all on the grounds that guards and fallbacks are forbidden.
- Retries without a bound, or retries non-transient errors such as authentication or malformed requests.
