# RFC 0015: Trusted dispatch and minor-unit reservations

Incorporated in [FACET 2.2.0-alpha.9](../../archive/facet-v2.2.0-alpha.9.md) §13.13.
This incorporates the restrictive check from [RFC 0003](../0003-trusted-guard/README.md)
with the §13.7 operation key and the §13.8 ledger. No implicit upgrade:
select alpha.9, configure the profile in the host and rebind the contract,
actor, state and policy. Do not migrate an outstanding operation to a new key.

The host pins a validated proposal, verified snapshot, predicate and registry.
Invalidate the authority on changes to any of them, including permissions and
computed policy inputs. Serialize revocation with the final entry transition,
not just with the initial allow. No transaction needs to span the external
handler. Keep the §13.7 proposal hash separate from the private binding hash.
A v1 allow alone does not attest to this profile. Authentication, time and
revocation signals are host obligations; this is not a human approval protocol.

The fixture overlays RFC 0003's offline contract, snapshot and predicate with
the version, source, policy and scope in [vectors.json](vectors.json).
Run `python3 rfcs/0015-guarded-dispatch/check_vectors.py` from the repository
root to recompute the four commitments and 25 decisions. This oracle covers
ASCII keys and safe integers, not concurrency. For a storage test use two
distinct intents of 50000 against a shared 75000 budget. Exactly one may enter
with 25000 left. The currency is fixed by the host. No live payments.
