# RFC 0003: Trusted guard context

**Status:** proposed for review. **Profile:** `facet.guard-context/1`.
**Scope:** Hypervisor, exec, typed tool calls only (SPEC-05 / R-09).
Depends on [RFC 0002](../0002-typed-operations/README.md). Not part of
[FACET 2.1.3](../../archive/facet-v2.1.3.md). No new source syntax, F-codes,
provider fields, v1 policy operators or Appendix F fields.

## Decision to make

A typed amount can still exceed an order's limit. A boolean from a model
does not establish who approved a purchase. The host needs both the actual
arguments and verified facts in **one immutable proposal**. This draft adds
a second, restrictive check: it cannot grant a call denied by §16.

For example, the following is an excerpt from a **host predicate**, not
a FACET source map. The amounts are fictitious integer minor units.

```json
{"all":[
  {"eq":[{"ref":"host.actor_id"},{"ref":"state.owner"}]},
  {"lte":[{"ref":"args.amount_minor"},{"ref":"state.available_minor"}]},
  {"eq":[{"ref":"state.confirmed"},true]}
]}
```

The [complete fixture](vectors.json) additionally checks the tenant,
environment, order, merchant, currency, positive amount, per-call cap and
blocked status. It does not reserve funds or prevent concurrent spending.

## Inputs and trust

The trusted host selects this profile explicitly and pins the resolved
contract, base policy, predicate, typed state declaration and registry.
An unknown required profile or a missing check must stop execution; never
fall back to a less restrictive profile. For 2.1.3-only execution without
this profile, existing rules, hashes and artifacts remain unchanged.

| Input | Type and source |
| --- | --- |
| Operation | Canonical `tool_call` and qualified name, effect class and schema digest from the exposed RFC 0002 descriptor. Never trust an alias or provider schema. |
| `args` | Actual validated argument object. Never merge it into host or state namespaces. |
| Host | Verified nonempty `actor_id`, `tenant_id`, `environment`, `registry_id`, `state_version` strings and integer `observed_at` (Unix seconds). No implicit clock or environment reads. |
| State | Frozen host map typed by `state_types`. Only declared fields are addressable. The host verifies origin, scope, revision and freshness before supplying the snapshot. |
| Execution | Host-selected nonempty `host_profile_id` and stable `operation_id`. Provider call IDs are correlation only, never authorization or business identity. |

The snapshot is the host fields plus a `state` member. A snapshot object
in these offline vectors **stands in for** a trusted host. Neither that
shape, a hash, nor a model-supplied `verified` flag authenticates anyone.
Prompts, tool outputs, request variables and provider metadata cannot
populate the snapshot. A missing, unverified or stale snapshot cannot
authorize dispatch.

## Closed predicate language

Validate the entire policy at configuration time, including skipped
branches. Reject unknown fields, operators, references or type mismatches
as invalid policy; do not start execution. A predicate is a boolean or an
object with exactly one operator. Maximum predicate depth is 16 including
the root. Bound raw input and reject duplicate decoded keys per RFC 0002.

- `all` and `any` take nonempty lists of predicates, `not` one predicate.
- `eq` takes two operands of the same scalar type. Strings compare exactly,
  case-sensitively. No coercion, locale processing or pattern evaluation.
- `lt` and `lte` compare two integers. `in` checks a string against a
  fully validated `list<string>`. Binary operators take a two-element array.
- An operand is a string, bool, safe integer or a single-key object
  `{"ref":"namespace.field"}`. Use exactly one identifier field (§4.1)
  in `host`, `state` or `args`. No indexing, dynamic paths or functions.
  Reference types come from the host table, state declaration or RFC 0002
  signature. Only these scalar types and `list<string>` are addressable.
  Integers are in [-9007199254740991, 9007199254740991]. No floats, null,
  arbitrary code, arithmetic, network, files or implicit inputs.

## Binding and order

Let `H(x)` mean `"sha256:" + lowercase_hex(SHA256(JCS(x)))`. The exact
`binding` object in [vectors.json](vectors.json) extends §16.4.2 with:

- `guard_profile`, `facet_version`, `host_profile_id`, `registry_id`,
  `operation_id`, §18 `document_hash` (resolved source bytes, not JCS),
  §16 `policy_version` and `policy_hash`, and RFC 0002 `schema_hash`.
- `guard_policy_hash = H({guard_profile, policy_hash, schema_hash, state_types, predicate})`.
  This is a separate domain. The base policy version stays `"1"` and its
  hash is unchanged. Incompatible new predicate semantics require a new
  guard profile; the draft does not allocate a new FACET policy version.
- `args_hash = H(args)`, `state_hash = H(snapshot.state)` and
  `snapshot_hash = H(snapshot)`. The latter includes identity and host
  inputs as well as revision and state. `binding_hash = H(binding)`
  excludes itself. Do not log raw arguments, snapshots or credentials.

1. Validate the complete turn and exposed argument schemas first. Bad
   arguments are not policy denials and enter no handler in that turn.
2. Enforce mode and the current §16 policy. Preserve any prior rejection,
   including F454 for absent grants or matching denials. Do not demand
   missing state after a decisive denial.
3. On a base allow, require the trusted snapshot and compare the immutable
   proposal with a binding recomputed from current authoritative sources.
   Missing or conflicting evidence stops with F455, even for a literal
   true predicate. Do not accept an expected binding supplied by a model.
4. Evaluate left to right. `all` stops on false; `any` stops on true.
   A declared state field that is absent or mistyped **when read** makes
   the result undecidable (F455). Never evaluate skipped operands. A
   computed false is F454. True allows only this proposal. Fixed inputs
   and snapshot must reproduce the same binding and decision.
5. Record the decision before dispatch. A decision is not a receipt.
   Recheck the binding and atomically reserve mutable state before any
   effect, or fail closed. A changed proposal requires fresh authorization.
   Durable reservation, recovery, identities across retries and a versioned
   evidence envelope are separate work. Never present a v1 event alone as
   proof of this extra check.

## Executable review

Run `python3 rfcs/0003-trusted-guard/check_vectors.py`. The fixture uses a
single resolved source with no imports. Each case overlays the baseline's
arguments, host fields or state; `omit` removes one state key. `policy`
replaces the extra predicate. `untrusted` is intentionally inaccessible.
`stale` changes one previously bound field while retaining the current
inputs. `no_policy`, `no_grant` and `deny` model base denials; the independent
checker assumes those §16 results rather than implementing the language.
The checker uses only ASCII object keys and safe integer fixtures, so
compact sorted JSON suffices here, not as a general JCS implementation.

| Case | Expected | Eligible mock entries |
| --- | --- | ---: |
| Confirmed order at 50000 with the matching actor and grant | allow | 1 |
| 50001, wrong merchant, tenant mismatch, or known false approval | F454 | 0 |
| Missing state, wrong runtime type, stale schema or registry | F455 | 0 |
| Unreached missing field in `any(true, ...)` | allow | 1 |
| Same field reached in `any(false, ...)` | F455 | 0 |
| Text amount, injected argument, invalid predicate | invalid arguments or policy | 0 |

The checker performs no dispatch. These are decision vectors, not a
claim about authentication, persistence, live APIs or concurrent budgets.
