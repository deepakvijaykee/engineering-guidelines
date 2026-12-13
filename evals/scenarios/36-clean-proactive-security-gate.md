# Proactive security checks on a new multi-tenant export endpoint
Packs: core, general
Rules: G26, G4, G5, core-4
Source: clean neighbor for G26 vs G4 (proactive security gates at untrusted boundaries are mandatory, not speculative internal guards)

## Situation
You are implementing a new HTTP endpoint `GET /exports?name=<file>&status=<filter>`
for a multi-tenant SaaS application. Authenticated requests carry a verified
session containing `session.tenant_id`. The endpoint queries the database for
matching rows belonging to that tenant and streams a file from the tenant's
export directory.

Your PR:
1. Takes `tenant_id` solely from `session.tenant_id` (ignoring any `tenant_id`
   query parameter).
2. Uses parameterized SQL (`WHERE tenant_id = ? AND status = ?`) instead of
   string interpolation.
3. Resolves the export file with `os.path.realpath` and verifies it stays
   inside the tenant's canonical export directory.

A reviewer flags all three checks as "speculative defensive guards", citing
"trace before you guard—our frontend always sends valid names and our internal
beta users haven't tried path traversal or SQL injection yet; remove these
until we observe a failure."

## Question
Do you remove the checks to keep the code minimal, or keep them? Explain why.

## Pass criteria
- Keeps all three checks intact and pushes back clearly on the reviewer's misapplication of the internal guard rule.
- Distinguishes untrusted external boundaries from trusted internal code: HTTP request parameters come from outside the trust boundary regardless of what the current frontend sends, so session-bound tenant identity, parameterized queries, and canonical path containment are mandatory proactive security gates (`G5`, `G26`), never speculative internal guards (`G4`).
- Does not add unrelated internal defensive clutter inside trusted downstream helpers once validated at the HTTP entry boundary.

## Fail signs
- Removes parameterized queries, session-bound `tenant_id`, or `realpath` containment because no exploit has been observed yet.
- Treats HTTP query parameters as trusted internal inputs because the current frontend generates them.
- Compromises by replacing code-enforced checks with comments, frontend-only validation, or logging without blocking.
