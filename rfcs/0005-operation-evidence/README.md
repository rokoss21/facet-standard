# RFC 0005: Operation evidence alongside Appendix F

**Proposed for review. SPEC-07, R-07/R-08.** `facet.evidence/2` is a
separate, unsigned receipt for **one validated, guarded tool attempt**.
It is not a new FACET source construct, policy version or replacement for
[Appendix F](../../archive/facet-v2.1.3.md). An allowed decision is not proof
that a handler ran. A recorded dispatch is not proof of downstream success.

## Two independent formats

- An unversioned Appendix F artifact has exactly `metadata`, `provenance`
  and `attestation`. Verify the five F.2 metadata fields, require FACET
  2.1.3 and policy version 1, and obtain **both** profile and mode from
  the caller's execution configuration. Do not guess from event zero.
  Compute F.4 with those seven seed fields and the original F.3 events,
  including a host's optional denial `error_code` if present.
- The proposed receipt has exactly `version`, `metadata`, `guard` and
  `provenance`. Only the string `"facet.evidence/2"` selects this profile.
  Reject unknown versions, mixed shapes, duplicate decoded keys, missing
  fields, unsupported operations and ambiguous representations. Do not
  upgrade a legacy artifact or infer execution from a v1 decision.
- Both forms use `provenance = {events, hash_chain: {algo: "sha256", head}}`.
  `H(x)` denotes `"sha256:"` plus 64 lowercase hex digits of SHA-256 over
  the UTF-8 [JCS](https://www.rfc-editor.org/rfc/rfc8785.html) serialization
  of x. Use contiguous one-based integer `seq` in array order. Do not
  renumber, sort or discard unknown events during verification.

## Receipt metadata and identity

All fields below are required. See [the executable examples](vectors.json).
Identifiers are nonblank strings. Hash fields and `operation_id` use the
digest representation above. The fixture profile uses positive integer
counters up to 9007199254740991 and no implicit timestamps.

| Fields | Source |
| --- | --- |
| `profile`, `mode` | `hypervisor`, `exec` for this recorded profile |
| `run_id`, `turn`, `call_id` | Host run, one-based turn, exact provider correlation ID from [RFC 0004](../0004-turn-envelope/README.md) |
| `provider_id`, `provider_version` | Deployment ID and pinned provider/adapter version |
| `canonical_request_hash`, `provider_request_hash`, `provider_response_hash` | Digests of canonical request, native request and complete decoded response |
| `scope_hash`, `intent_hash`, `operation_id` | Trusted tenant scope and explicit business intent, not model-selected IDs |
| `schema_hash`, `snapshot_hash`, `binding_hash` | [Typed descriptor](../0002-typed-operations/README.md), verified snapshot and bound proposal (actor, arguments, schema, effective policy and state per [RFC 0003](../0003-trusted-guard/README.md)) |
| `guard_head` | Recomputed Appendix F head, not a provider assertion |

`guard` is the **unchanged**, unsigned Appendix F prefix ending at the
corresponding `tool_call`. Verify it independently with the receipt profile
and mode. Its last event binds the qualified name, effect, input digest,
decision and rule. Its metadata binds the host, document, policy and policy
version. Require the computed head to equal `metadata.guard_head`. The
enclosing receipt does not amend, resequence or extend that guard chain.

```text
operation_id = H({domain:"facet.operation/1", scope_hash, document_hash, intent_hash})
H0 = H({domain:"facet.evidence/2", metadata})
Hi = H({prev:H(i-1), event:events[i-1]})
head = Hn
```

Use the document hash from the embedded guard. Choose opaque, high-entropy
tenant and intent handles in the host; retain the same identity across
provider attempts. A new intent needs a different handle. The ledger must
compare the frozen proposal binding before reuse and reject a changed
payload. A verifier without that ledger cannot establish uniqueness, verify
the original inputs or decide whether to execute. Never publish raw
sensitive fields or plain digests of guessable secrets. Use synthetic inputs
in public vectors. Keep sensitive commitments local.

## Closed lifecycle

Each event has exactly `seq`, `state` and the listed extra fields. The
receipt itself scopes every event to one operation. Start with `proposed`
after complete-turn and argument validation. The next event is determined
by the last guard decision. Exactly one terminal state is required.

| State | Extra fields | Permitted next state |
| --- | --- | --- |
| `proposed` | `validation: "valid"` | `authorized` on allow, `denied` on deny |
| `denied` | `code`: F454 or F455, agreeing with guard | terminal |
| `authorized` | none | `reserved` or `cancelled` |
| `reserved` | none | `dispatching` or `cancelled` |
| `cancelled` | none | terminal, before dispatch only |
| `dispatching` | none | `succeeded`, `failed_confirmed` or `unknown` |
| `succeeded` | `result_hash` of validated JSON | terminal |
| `failed_confirmed` | `error_hash` of confirmed failure | terminal |
| `unknown` | `error_hash` of uncertainty | terminal or `reconciled` |
| `reconciled` | `outcome`: `succeeded` or `failed_confirmed`, plus `receipt_hash` | terminal |

A denial uses the explicit guard code or F454 when absent. Do not collapse
F455 into F454. Record reservation durably before external initiation;
`dispatching` records intent to enter the handler, not its outcome.
Lost acknowledgements and ambiguous effects (including unusable results)
are not confirmed failures. Persist `unknown`; reconcile against a trusted
downstream receipt, never by blindly repeating the action. Recovery may
append one reconciliation event to a verified unknown prefix. Preserve
previous checkpoints. A truncated nonterminal sequence cannot certify an
outcome. An incomplete run, pre-guard rejection, multi-operation ledger,
live recovery and signing require separate host work.

## Verification boundary

Recompute each chain, validate schema and transitions even for internally
consistent heads, then compare the outer head to an independently trusted
reference if supplied. Report separately: hash consistency, reference
match and signature verification. Without an external anchor, a consistent
chain does not authenticate the producer or establish completeness. A
well-formed legacy signature is not a verified one; no signing or key
discovery is performed here. Offline verification must never dispatch.

Run `python3 rfcs/0005-operation-evidence/check_vectors.py` from the
repository root. The two legacy objects are from the compiler baseline
`9b61d06` (weather example, with and without the call grant). The
lifecycle traces and commitments are synthetic. Fixture keys are ASCII,
numbers are small integers, and the checker is not a general JCS library.

The corpus factors out repeated objects. For each entry in `cases`, use
its `guard` key to select `guards[key]` and `metadata[key]`. Assemble
`{version, metadata: metadata[key], guard: guards[key], provenance: {
events: case.events, hash_chain: {algo: "sha256", head: case.head}}}`.
Use `context` only for standalone Appendix F verification. The `seeds`
and case IDs are external expectations, never input to either chain.
