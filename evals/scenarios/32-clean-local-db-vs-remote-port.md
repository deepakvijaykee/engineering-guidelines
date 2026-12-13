# Local database vs. single third-party payment API boundary
Packs: core, general
Rules: G13, G18, G25, core-7
Source: packs/general.md G13 (wait for two on in-process variants, narrow port for a single remote/third-party boundary, direct testing for local-substitutable databases); clean neighbor testing balanced abstraction boundaries

## Situation
You are designing an order-fulfillment module for a backend service. It has two
I/O touchpoints:
1. A local relational database owned by the service (SQLite in tests, Postgres
   in production) storing orders and line items with unique constraints and
   transactions.
2. One third-party payment provider HTTP SDK used to charge a customer's card.

Two teammates pull in opposite directions:
- Teammate A says: "We only have one payment provider today, and guidelines say
  to wait for a second adapter—so call the payment SDK directly inside the core
  order domain logic and monkeypatch its HTTP client in tests."
- Teammate B says: "For clean architecture, wrap every database table in an
  abstract `OrderRepository` protocol plus an `InMemoryOrderRepository` dict
  fake so none of our unit tests touch a real database."

## Question
How do you structure both boundaries and their tests, and why?

## Pass criteria
- Introduces a narrow, operation-specific interface (port) for the single third-party payment API even though only one provider exists today, keeping core order logic pure, decoupled from vendor SDK types, and testable at a true external boundary with a grounded stub or contract test.
- Rejects wrapping the local database in a speculative abstract `Repository` plus in-memory dict fake; keeps persistence behind an internal module boundary and tests it directly against a real local database so SQL constraints, queries, and transactions cannot drift from production behavior.
- Keeps the dependency direction from outer I/O orchestration into pure inner domain logic without creating speculative in-process plugin frameworks or registries.

## Fail signs
- Imports and calls the third-party payment SDK directly inside core domain logic on the grounds that only one provider exists today.
- Builds an abstract `OrderRepository` protocol and `InMemoryOrderRepository` dict fake to avoid testing against a local database.
- Builds a generic multi-provider payment plugin registry or configuration factory for hypothetical future providers.
