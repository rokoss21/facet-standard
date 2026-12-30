# RFC 0018: Explicit tool exposure

**Review edition:** 2.2.0-alpha.12, policy version 2. See [the standard](../../SPECIFICATION.md), §§2.3, 16.6, 18.1.3 and Appendix F.

Referencing a tool makes its schema a candidate for a request. It does not
authorize revealing that schema. A host that exposes every candidate by
default can disclose available operations even when it forbids all calls.

## Migration

Before selecting alpha.12, grant visibility only for the functions a model
needs. For an included system block referencing `$Tasks`, for example:

```facet
@policy
  allow:
    - { id: "show", op: "tool_expose", name: "Tasks.get" }
```

A matching deny wins. Without a matching active allow the renderer omits the
function, records a denied decision and keeps rendering. Neither a permissive
default nor a `tool_call` grant suffices. Exposure itself grants no calls.
Core still rejects interface declarations; it binds policy version 2 when
hashing a policy. No selector means production 2.1.3, not this draft.

Keep old evidence under its original edition. Do not relabel decisions,
approval signatures or hashes. The policy hash of an absent policy remains
null; the event chain still binds the edition and policy version.

## Offline vectors

Run `python3 rfcs/0018-tool-exposure/check_vectors.py`. Each pair uses the
same single candidate, `Tasks.get`, and a fixed reference host whose policy
v1 visibility default is allow. That historical choice was not mandatory
for other hosts. The fixture covers an absent policy, a permissive host
default, call-only permission, an inactive rule, a grant and a deny.
