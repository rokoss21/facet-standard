# RFC 0009: One intent, many attempts

**Status:** incorporated in [FACET 2.2.0-alpha.3](../../archive/facet-v2.2.0-alpha.3.md) §13.7.

A second provider call ID can mean a retry. Two identical calls can also
be separate business actions. Neither the provider ID nor an argument
digest distinguishes these cases. A trusted host supplies the tenant,
resolved document and intent. It chooses a new intent for a new action.
Bind the actor to the proposal, not the key: switching actors under the
same intent must conflict instead of opening a second path to dispatch.

| Candidate | Key | Proposal | Local result |
| --- | --- | --- | --- |
| Previously unseen, valid and allowed | New | New | Claim before handler entry |
| Different provider attempt, reordered keys | Same | Same | Duplicate, no dispatch |
| Changed actor, arguments, tool, policy or host profile | Same | Different | Conflict, original claim unchanged |
| Different tenant, document or explicit intent | New | New | Independent guard and claim |

The key is compatible with [RFC 0005](../0005-operation-evidence/README.md).
The proposal digest is not its snapshot-dependent `binding_hash`. It is not
a guard decision, a budget reservation or a downstream receipt. Do not store
a model-selected intent or publish plain hashes of guessable secrets. The
host authenticates and commits opaque handles out of band. Compare only
within the lifetime and sharing scope of one authoritative store. Do not
infer that an empty store after restart means no effect occurred.

The [vectors](vectors.json) use synthetic commitments, ASCII object keys
and simple numbers. Run `python3 rfcs/0009-operation-identity/check_vectors.py`
from the standard root. The [independent checker](check_vectors.py) fixes
the expected preimages, not a general JCS implementation. The tool descriptor
uses [RFC 0002](../0002-typed-operations/README.md); the public outcome rules
remain [§13.6](../../archive/facet-v2.2.0-alpha.3.md). No new F codes, policy version or
provider fields. Keep the old version selector for archived documents and
never silently re-key a pending operation during a document upgrade.
