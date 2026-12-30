# RFC 0013: Bounded storage and run checkpoints

Incorporated in [FACET 2.2.0-alpha.7](../../archive/facet-v2.2.0-alpha.7.md) §13.11.

The business budget and available disk space are different limits. A rejected
or free attempt still consumes space. Limit storage even when charge is zero.
Stop before dispatch on a full database or journal. If an outcome cannot be
made durable, do not infer failure or release its reservation. Restore storage
capacity and use quiescent recovery on the same data. Never rotate outstanding
claims away to make room. Physical quotas and backup policy are host concerns.

The optional run journal records the guard prefix, guarded calls, observed
returns and a structured stop. It is distinct from the §13.10 receipt: an
agent may reject a turn before it has any valid tool proposal. Use a fresh
destination. Finish the guard artifact before committing stop. The first
entry is written after successful compilation and before the first model turn;
initial setup errors are outside this profile.

| Last durable checkpoint | Read-only interpretation |
| --- | --- |
| No complete start | No verified report |
| Allow, no return | Incomplete; entry unknown |
| Validated return, no stop | Incomplete; not a completed run |
| Denied call, matching stop | Terminal rejection; no matching return |
| Completed stop | Recorded completion, not authenticated execution |

An LF terminates a record. Ignore a torn final record before stop, never
skip a malformed complete one. A read-only report can include a rebuilt
Appendix F artifact. It never appends to the source or restores live state.
Keep earlier editions and journals unchanged. Do not upgrade receipts or
infer a business outcome from a guard log.

Run `python3 rfcs/0013-run-checkpoints/check_vectors.py`. The oracle uses
ASCII keys and safe integer values, not general JCS. [Fixtures](vectors.json)
give the same prefixes to a reader independently of SQLite and provider APIs.
