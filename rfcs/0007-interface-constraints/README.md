# RFC 0007: Constrained signatures and edition selection

**Status:** incorporated in [FACET 2.2.0-alpha.1](../../archive/facet-v2.2.0-alpha.1.md)
§§2.3, 13.4–13.5 and D.1. TYPE-03 / TYPE-07, R-02 / R-03.
This is a language preview, not a release of the production recommendation.

## Decision

The previous edition named constraints without a way to attach them to
individual interface members. RFC 0002 defined the host descriptor but
not that syntax. Use angle brackets so a return constraint cannot consume
the function's effect. A valid value must satisfy FTS as well as its schema.

```facet
@meta
  facet_version: "2.2.0-alpha.1"
@interface Stock
  fn reserve(sku: string<pattern="^[A-Z]{2}[0-9]+$">, units: int<min=1, max=8>, lane: string<enum=["normal", "rush"]> | null) -> int<min=0> (effect="write")
```

A request for nine units must fail before any call in the turn. Omitting
`lane` is invalid; passing null is explicit. An allowed return of zero is
not an error. Registration is separate from authorization and tool exposure.
Never reuse a successful guard decision to skip validation.

## Compatibility and counterexamples

- Old inputs without the selector retain 2.1.3. Upgrade the entry, not each
  module. Do not infer a version from the executable, an import or a schema.
  A new selector changes source identity. Even for an unchanged function the
  edition separates schema identity, caches and evidence. Do not rehash old logs.
- JSON Schema alone is insufficient: `1.0` is mathematically integral but is
  not an FTS integer token; `1` is not an FTS float. An embedding is the
  explicit numeric exception. The domain check also applies inside `any`.
- An overlapping union is rejected before registration, not collapsed to
  the first passing schema. For valid disjoint unions, a mismatch inside the
  selected container retains the member path. Dynamic map keys are private:
  the diagnostic points at the map.
- The pattern subset is a portable filter, not the host's entire regex
  dialect. For example, a pattern with a lookaround or inline flag is not
  accepted even if an adapter can evaluate it.

Run `python3 rfcs/0007-interface-constraints/check_vectors.py` from the
standard root. The independent checker exercises only this finite schema
subset and literal corpus. It is not a general JSON Schema engine.
The checked-in descriptor uses ASCII keys and integer bounds for a
portable compact sorted hash. It keeps RFC 0002's descriptor shape and
binds the new edition, not a new policy version.
