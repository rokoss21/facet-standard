# RFC 0011: Retry safety across workers

Incorporated in [FACET 2.2.0-alpha.5](../../archive/facet-v2.2.0-alpha.5.md) §13.9.
An allow is neither an ACK nor a durable mutation. No provider ID grants a new intent.

| Latest dispatched attempt | Next step |
| --- | --- |
| Unknown with stable key and same service | Read status by operation ID. Keep funds held until independently confirmed. |
| Unknown without matching support | Manual stop. No second dispatch. |
| Confirmed no effect | Explicit, freshly authorized retry only within the original limit. |
| Succeeded, stale predecessor or exhausted limit | Stop. |

Freeze configuration outside model input. A service identity names the trusted destination and key domain, not a network address to call. Check that a receipt attests to the named attempt, even when the service deduplicates by logical operation. Retain receipt digests; a digest alone proves no external fact. Status queries do not run a tool here. Real I/O requires its own authorization.

Keep old operations under their original edition and store. Changing the selector changes the document hash. Do not migrate a pending business intent by recompiling it. Older records gain no retry permission.

Run `python3 rfcs/0011-retry-safety/check_vectors.py` from the repository root. Each case starts with one dispatch. A permitted retry succeeds. A query finds a committed effect. Manual stop leaves the charge held. The worker counts specify simultaneous duplicates and distinct operations against a shared cap; the arithmetic oracle is not a concurrency test. No exactly-once guarantee for a downstream service.
