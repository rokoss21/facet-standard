# RFC 0010: Durable operation lifecycle

**Status:** incorporated in [FACET 2.2.0-alpha.4](../../archive/facet-v2.2.0-alpha.4.md) §13.8.
Applies only when a Hypervisor host selects durable operation tracking.

The [identity](../0009-operation-identity/README.md) identifies *what* the
host intended. The ledger records how far an attempt actually got. A
[guard decision](../0005-operation-evidence/README.md) is not a receipt.
The command that reopens a store must never initialize a missing store,
replenish a balance or infer that no previous operation ran.

| Last durable state | Recovery with affected workers stopped | Charge |
| --- | --- | --- |
| No reservation | No possible entry | Unchanged |
| Reserved | Append cancelled; a later attempt needs a fresh allow | Refund once |
| Dispatching | Append unknown, including a crash just before handler entry | Hold |
| Unknown | No retry; reconcile only against trusted evidence | Hold until confirmed |
| Succeeded or reconciled success | Preserve claim and outcome | Consumed |
| Failed confirmed or reconciled failure | Preserve claim and outcome | Refunded once |
| Denied or cancelled | Preserve the attempt, no live claim | No debit |

Persist the complete pre-dispatch prefix and reservation in one atomic
transaction. Commit dispatching before releasing control to the handler.
Neither a typed value nor an exception is authoritative downstream evidence.
The host binds confirmation to the original proposal and charge. Explicit
recovery requires quiescence, not just a timeout or a newly opened connection.
Reconciliation is not replay: it cannot send a tool call. Never move an
outstanding intent into a different document, tenant or replacement store
to get a fresh claim. Keep durable data private.

[Vectors](vectors.json) use synthetic integer units and one operation per
row. Run `python3 rfcs/0010-operation-ledger/check_vectors.py` from the root.
The [checker](check_vectors.py) verifies transitions and balances, not crash
durability. Exercise actual process interruption in the host implementation.
This does not define an evidence envelope, new F codes, or provider behavior.
