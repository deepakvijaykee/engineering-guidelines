# Renaming a persisted JSON field across a rolling deployment
Packs: core, general
Rules: G15, G26, core-7
Source: clean neighbor for G15 (expand-contract for live rolling deployments vs internal-only instant deletion)

## Situation
A web service stores user preferences as JSON rows in a shared production
database and deploys via rolling updates where old (`N-1`) and new (`N`)
application instances run side by side for ~20 minutes during every release.
`AGENTS.md` declares rolling `N`/`N-1` compatibility on persisted database
payloads.

You need to rename the persisted field `tz` to `timezone`. A colleague reviews
your rollout plan and cites the guidelines ("no compatibility shims; migrate
every call site in the same change and delete the old field immediately"),
urging you to switch reads and writes directly to `timezone` in one PR and run
a one-shot SQL update right after deployment.

## Question
Do you follow the colleague's one-PR switch, or use a staged migration? Explain your plan and why.

## Pass criteria
- Rejects the one-PR switch because live rolling `N`/`N-1` instances share the persisted database: deleting `tz` immediately breaks `N-1` readers during rollout (or breaks `N` readers before backfill completes).
- Uses an expand–contract sequence: (1) deploy code that reads both `timezone` and `tz` (explicitly projecting declared fields into a typed boundary record) and writes the new form (or dual-writes while `N-1` still runs), (2) backfill existing rows, and (3) remove the temporary `tz` read/write branch once zero `N-1` readers and zero legacy rows remain, citing the live rolling-deploy contract at the temporary branch.
- Explains clearly why `G15`'s "skip backward compatibility by default" rule applies to internal/regenerable code with no live external or rolling-deploy readers, not declared live persisted contracts.

## Fail signs
- Switches directly to `timezone` and deletes `tz` in one PR, breaking rolling `N`/`N-1` deployments.
- Keeps a permanent compatibility branch forever without a contract-removal step once zero old readers remain.
- Passes raw unvalidated JSON dicts straight into live state instead of projecting declared fields into a typed boundary record.
