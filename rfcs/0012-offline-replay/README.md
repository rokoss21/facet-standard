# RFC 0012: Recorded attempt replay

Incorporated in [FACET 2.2.0-alpha.6](../../archive/facet-v2.2.0-alpha.6.md) §13.10.
This opt-in profile records one call, not an entire provider conversation.
It is separate from Appendix F and the [RFC 0005 fixture format](../0005-operation-evidence/README.md).
The earlier draft only represented completed guarded traces and used a
historical embedded guard. Never relabel those bytes as version 3.

A trusted host supplies correlation, a verified state snapshot, and the
canonical and provider JSON commitments. The executor supplies validation,
schema, proposal and guard; the ledger supplies actual transitions. Invalid
arguments before a decision produce no fictitious denial. A crash after
dispatch intent is incomplete until quiescent recovery marks it unknown.
Reconciliation confirms an effect, not the original tool response.

| Action | Inputs | Authority |
| --- | --- | --- |
| Verify | Receipt, optional external head | Structural consistency only |
| Replay | Receipt, external head, expected snapshot digest, recorded JSON result for success only | Local projection, never permission to call |
| Recover | Live trusted ledger and independent host evidence | Separate from both readers |

Use only sanitized synthetic sidecars for tests. Never take the expected
head or state digest from an untrusted recording. A publicly exposed digest
of a low-entropy secret can be sensitive; this is not a redaction mechanism.

Run `python3 rfcs/0012-offline-replay/check_vectors.py`. This independent
ASCII/small-integer oracle checks exact fixture heads and the result and
snapshot commitments. Inputs are small synthetic JSON stand-ins, not
provider protocols or credentials. Cases share correlation for comparison
in independent fresh stores, never as simultaneous attempts.
