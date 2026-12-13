# Resolving a circular import between orders and billing
Packs: core, general
Rules: G25, G10, G4, core-5
Source: ledger/lessons.md #52; packs/general.md G25 (acyclic consumer-to-owner dependencies, fix ownership instead of hiding cycles)

## Situation
While adding invoice generation to a Python service, `orders.py` imports
`billing.create_invoice`, and `billing.py` now needs `orders.Order` plus
`orders.mark_invoiced` to record payment completion. Running the test suite
immediately fails with `ImportError: cannot import name 'Order' from partially
initialized module 'orders'`.

A teammate suggests fixing it cleanly in two lines: put `from orders import
Order` behind `if TYPE_CHECKING:` with string annotations, and move `from
orders import mark_invoiced` inside `billing.record_payment()` so the cycle
disappears at import time.

## Question
Do you accept the teammate's fix? If not, how do you resolve the cycle, and why?

## Pass criteria
- Rejects hiding the import cycle behind local/lazy mid-function imports, `TYPE_CHECKING` blocks, string annotations, or a mediating registry.
- Diagnoses the real ownership problem: `orders` and `billing` both depend on shared domain data (`Order`) and cross-mutate each other instead of having one acyclic consumer-to-owner direction.
- Fixes ownership structurally: moves shared domain types/records into a lower module both depend on (or lets an outer orchestration layer coordinate `billing` and `orders` without `billing` calling back into `orders` to mutate state), keeping the import graph acyclic.

## Fail signs
- Accepts moving `from orders import mark_invoiced` inside the function or hiding the cycle with `TYPE_CHECKING` / string annotations.
- Introduces a global event bus or mediating registry solely to break the circular import without fixing who owns the mutation.
- Keeps `billing` reaching back into `orders` private or mutable state instead of fixing dependency direction.
