# RFC 0008: Typed tool outcomes and public diagnostics

**Status:** incorporated in [FACET 2.2.0-alpha.2](../../archive/facet-v2.2.0-alpha.2.md) §13.6.
TYPE-05 / TYPE-06, R-03 / R-06. This is a preview, not a release.

## Decision

A permissive return type is not an error channel. If a reservation returns
an explicit null, the caller checks the declared type. If the same handler
fails, the host cannot substitute null, even if the type would accept it.
Successful objects with an `error` member remain objects. Missing handlers
do not run. Invalid arguments stop the whole turn before the first handler.
An unknown effect after entry must not become a rollback or automatic retry.

A host can represent outcomes with a tagged union or a typed result/error
channel. The example labels below are not new FACET numeric codes. A host
may expose a redacted ordered summary alongside its report. Do not put it
into canonical messages or change Appendix F's decision chain. A validated
return does not prove the external system's business outcome. A real host
needs durable reservation and reconciliation separately (draft RFC 0005).

## Migration and fixtures

Select `2.2.0-alpha.2` only in the entry. Keep earlier editions, hashes,
evidence and caches separate. There is no change to policy version 1.
The [vectors](vectors.json) use `result` for a returned value (including
null), `handler_error` for a synthetic failure and neither for no handler.
`entries` contains only actual handler entries. These are fixture fields,
not a transport protocol. No real inventory is modified.

Run `python3 rfcs/0008-tool-outcomes/check_vectors.py`. This independent
finite oracle checks the boundary cases of the two declared signatures.
The compiler also checks multi-call stops, stable ordering and redaction.
