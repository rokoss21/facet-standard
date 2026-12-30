# RFC 0017: One-use human approval

Incorporated in [FACET 2.2.0-alpha.11](../../SPECIFICATION.md), §13.14.
Optional native host restriction, not a change to v1 policy semantics.

A trusted binding identifies an action, but is not proof that a reviewer
approved it. Pin a reviewer key and require a separate signed decision on
an isolated registration. Sign only after showing the intent, tenant,
actor, recipient, amount, policy and validity window to the reviewer.
Do not display a provider's description as the action. No raw approval
belongs in public evidence. This is not evidence attestation or AP2.

Use the exact preimage in §13.14. The proposal includes numeric type tags
and the authenticated actor commitment; the binding also includes the
predicate and trusted snapshot. An authenticated refusal is distinct from
a stale or undecidable assertion. The ledger consumes the nonce only on
reservation. Racing proposals can both pass the guard, but only one can
reserve. A later cancellation cannot resurrect the approval.

## Migration and checks

Earlier selectors retain their behavior. To opt in, choose alpha.11 and
provision a trusted key, explicit host time, revocation and a durable nonce
store. Stop workers before replacing a ledger. Do not upgrade an unresolved
intent by resubmitting it under another edition.

Run `python3 rfcs/0017-human-approval/check_vectors.py`. It independently
reconstructs the two commitments and signed payload for the synthetic RFC
0015 purchase. The vectors use a public test key, no production credentials.
Signature verification, concurrency and crash recovery need runtime tests.
