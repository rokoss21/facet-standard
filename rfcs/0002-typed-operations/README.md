# RFC 0002: Typed operations and results

The [2.2.0-alpha.1 specification](../../SPECIFICATION.md) now incorporates
the typed validation subset, with [RFC 0007](../0007-interface-constraints/README.md)
adding the source syntax. The 2.1.3 draft vectors below remain frozen.

**Status:** proposed, for review. **Profile:** `facet.tool-contract/1`.
**Scope:** Hypervisor tool dispatch, SPEC-04 / R-03. This is a proposed
versioned supplement to [FACET 2.1.3](../../archive/facet-v2.1.3.md), not an
amendment to an existing release. It does not change Core, the language
grammar, §18 request bytes, policy version 1 or Appendix F hashes.

## Why a separate descriptor?

A schema sent to a provider describes the tool. It does not grant authority,
identify its return type, or show that a particular handler implements it.
A host must bind the resolved signature to both directions of the call.
For example:

```facet
@interface Inventory
  fn reserve(sku: string, batch: struct { units: int, memo: string | null, labels: list<string> }) -> struct { id: string, eta: int | null } (effect="write")
```

A missing `memo` is not `null`. The former is a malformed call. The latter
is an explicitly supplied value. A failed handler is neither.

## Proposed supplement to §13 and Appendix D

1. Use the resolved `@interface` function, not a provider alias or a schema
   returned by a model. Require unique ASCII identifiers, a canonical
   `Interface.function` name, and a valid §16.5 effect (otherwise F456).
   Authorize exposure separately. Never register a hidden tool by scanning
   the unfiltered declarations.
2. The schema dialect for this profile is the following closed subset of
   JSON Schema 2020-12. Use Appendix D primitive, struct, list, map, union
   and fixed embedding mappings. No remote references, defaults, coercion
   or adapter rewrites. The profile identifies the dialect; do not inject
   `$schema` into an existing serialized request.
3. Treat the parameters as a **closed root object**. Set `additionalProperties`
   to false, even for zero parameters. Require all parameter and struct
   names in declaration order. A nullable member remains required.
   Map values are typed, but their string keys are data, not identifiers.
   Validate the result against its declared type, not the parameter object.
4. Reject unsupported types at any depth with F452. This includes image
   and audio until a digest, shape and format schema is defined. Do not
   substitute a string, an unconstrained schema, or a fictitious type.
   `any` maps to `{}` but still requires admissible JSON. Nonpositive
   embedding sizes and empty unions are invalid.
5. Preserve `oneOf` declaration order. For **dispatch** require disjoint
   wire kinds: null, boolean, string, number, array, object. An `any` branch
   occupies all six. An overlap is F452, even for a nested union or return
   type. In particular `int | float` overlaps on integers, lists overlap
   on the empty list and objects share a kind. This conservative check
   can reject structurally disjoint objects; use a single explicit type
   until a tagged-union profile is specified. Do not reinterpret a legacy
   §18 request or replace `oneOf` with `anyOf`.
6. For constraints, `min` and `max` are inclusive numeric bounds,
   `enum` compares typed literals without conversion, and `pattern` uses
   the §9.9 safe subset. Map to `minimum`, `maximum`, `enum` and `pattern`
   respectively. Reject conflicting bounds, empty enums, unsupported
   patterns or a constraint that cannot be enforced in **both** directions
   (F452). This proposal defines no new syntax for constraints. An
   implementation without constrained interface nodes cannot claim that
   part of the profile or silently drop the constraints.

## Identity and compatibility

The exact preimage is a JSON object with these six fields:
`profile` (`"facet.tool-contract/1"`), `facet_version` (`"2.1.3"` for these
vectors), `name`, `effect`, `input_schema` and `output_schema`.
`schema_hash = "sha256:" + lowercase_hex(SHA256(JCS(preimage)))`.
Object member order is not significant. The order of `required` and
`oneOf` arrays is significant. Exclude source locations, documentation,
provider spelling, current values and the hash itself. This identifies a
contract, not an operation, signed approval or evidence of execution.

The legacy request projection carries the name, description and historical
parameter shape. Keep the explicit root closure, return schema, effect
and hash in the host descriptor. An adapter must not infer a more
permissive runtime contract from that projection. A new public wire
shape will require an explicit version negotiation.

## Invocation boundary

Decode the full raw envelope and any embedded argument JSON **before**
building ordinary maps. Reject duplicate decoded member names at every
depth, invalid UTF-8, trailing data and non-finite or overflowing numbers.
Require a JSON object for arguments. Use bounded input, depth and collection
sizes; document host limits. The interoperable numeric range for the
recorded profile is finite binary64 with magnitude at most 9007199254740991.
Reject a nonzero significand rounded to zero during binary64 conversion
(for example, `1e-999`). A zero significand such as `0e-999` stays zero.
These checks apply to number tokens, not digits inside strings.
An FTS int requires an integer token in range. Do not convert strings,
booleans or floating tokens into integers. Respect the declared FTS type
even when a provider validator would accept a broader numeric domain.

Validate every call in a complete turn before any handler starts.
A malformed envelope or invalid argument prevents all dispatch for that
turn. Guard each valid call separately; schema validity does not imply
permission. Validate a successful return before any continuation. A bad
return does not undo a previous dispatch. A tool error must be a distinct
outcome, not a fabricated successful null. These failure labels are not
new numeric FACET diagnostics.

| Case | Expected result | Handler entries |
| --- | --- | ---: |
| Required `memo` supplied as string or explicit null | eligible for guard | 1 if allowed |
| Missing field, extra field, wrong nested element or non-object | invalid arguments | 0 |
| Duplicate key, including escaped spelling, NaN, overflow or underflow to zero | invalid JSON | 0 |
| Integer outside the interoperable range | invalid arguments | 0 |
| Unsupported input or return mapping, overlapping wire kinds | F452 before registration | 0 |
| Missing or invalid declared effect | F456 | 0 |
| Missing return field or wrong return type after success | invalid result, no continuation | 1 |

An adapter may reject a non-object argument at the envelope boundary
before schema validation. Both paths must prevent dispatch of the entire turn.

## Reproducible examples

[The golden vectors](vectors.json) contain raw JSON strings on purpose.
Parsing them as objects first would erase duplicate-key evidence.
Run `python3 rfcs/0002-typed-operations/check_vectors.py` from this repository.
The independent check uses only ASCII keys and non-floating schema literals,
so compact sorted JSON gives the same bytes as JCS for this vector. It is
not a general JCS implementation or a replacement for the compiler tests.
