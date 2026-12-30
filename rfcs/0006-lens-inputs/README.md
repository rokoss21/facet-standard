# RFC 0006: Guarded lens arguments

**Draft for review, SPEC-08 / R-02.** Hypervisor only. This proposal
does not amend [FACET 2.1.3](../../archive/facet-v2.1.3.md), its grammar,
policy version 1 or any existing chain. The unresolved case below is
not a claim of conformance for a new evidence format.

## What is missing?

Appendix B describes an argument as a value, including another pipeline.
Appendices C and F.3 bind the canonical arguments. A reference such as
`$query` is not its string value. Hashing the AST can reuse a cached
answer for another query. But computing a nested external argument in
order to log a denial violates section 16.6.1a. F.3 has no representation
for the value of a computation that was never allowed to run.

## Proposed order

1. Resolve and check the entire expression, including positional, named,
   list and map arguments. Keep the placement rules for `@input`. Resolve
   variable dependencies normally; a separate R-DAG node is not lazy.
2. For a guarded step, check mode and policy before any nested external
   computation. Policy v1 depends on the operation and computed variables,
   not the proposed arguments. A child never inherits its parent's grant.
   Keep F801 (mode), F454 (definite denial) and F455 (undecidable) distinct.
3. Only hermetic Level-0 preparation is possible before permission. If a
   denied parent has a deferred Level-1/2 argument, **do not evaluate it**
   or consult a result cache to fill in the missing value. Record the
   rejection, not a fictitious executed input. For a future evidence
   profile, distinguish a pending-expression commitment from an F.3
   materialized input explicitly (see below).
4. On permission, check each nested operation separately. Stop on child
   failure; never enter the parent handler or cache a parent result.
   Record actual child decisions before dispatching the materialized parent.
   In Pure mode, a Level-1 lookup is cache-only, including nested lookups.
5. Evaluate each argument once. Use those same values for Appendix C,
   F.3, gas and the invocation. A cached answer still costs gas. Never
   authorize an external operation from a cache entry. Isolate caches
   populated by hosts that keyed expressions rather than values.

An unresolved denial requires a **versioned** evidence alternative, not
a new meaning for accepted F.3 inputs. Proposed domain `facet.pending-lens/1`:
commit to the outer lens name/version, host profile, FACET version, actual
pipeline input and the unevaluated argument expressions, retaining reference
and call kinds but not source coordinates. This commitment cannot be used
as a cache key, an authorization or evidence of dispatch. Do not rehash
historical events. The portable expression encoding and wire discriminant
still require agreement; no verifier may infer them from a digest.

## Offline examples

```facet
@vars
  answer: "hello" |> x.test.counted($query |> trim(), tags=[{name: $query |> trim()}])
  query: @input(type="string")
@policy
  allow: [{op: "lens_call", name: "x.test.counted", effect: "network"}]
```

`x.test.counted` is a synthetic Level-1 host lens (§2.2), not a standard lens. With
`query = " alpha "`, the handler sees `["alpha"]` and
`{"tags":[{"name":"alpha"}]}`. Whitespace changes before trimming do
not affect the key; changing to `"beta"` must miss the first cache.
Replacing the expression with `"hello" |> x.fct.llm_call("inner" |> x.test.counted())`
in a host with that second Level-1 fixture registered but
without an outer grant yields F454 and zero calls to either handler.

The full registry name is part of the input. Historical `counted` vectors
remain regression fixtures only. Neither their cache entries nor entries
for `x.other.counted` can satisfy a lookup for `x.test.counted`.

Run `python3 rfcs/0006-lens-inputs/check_vectors.py` to reproduce the
materialized input digests independently. No external services are used.

## Media cache example (fct host convention, not a new wire requirement)

Appendix C already requires the semantic digest and declared constraints.
F.3 explicitly permits a distinct event input hash. The offline fixtures use
the original evaluated arguments for F.3. For the cache only, retain those
values (including the full asset) and include a map at
`named_args["x.fct.media/1"]` when a media declaration applies. This key is
not a legal argument identifier. Never supply it to a handler, gas function
or guard event. There is no extra field on a canonical message or asset.

The map keys are JSON Pointers into the call, e.g. `/named_args/picture`,
`/args/0/files/1` or `/input`. Each points to a list of distinct typed
declarations in canonical byte order. Include the kind and only declared
constraints, not source text, names of variables or unrelated declarations.
For example: `[{"kind":"image","format":"jpeg","max_dim":128}]`.
The WAV example uses `max_duration` in seconds. Digest and host profile
changes affect both hashes. Changing only a limit from 128 to 256 leaves
the evaluated arguments identical but must miss the previous cache. Do not
retry with a pre-fix key or rewrite existing evidence. The host supplies
semantic digests and versions its asset processing under §12.5; these
fixtures do not decode images or audio or certify a codec.
