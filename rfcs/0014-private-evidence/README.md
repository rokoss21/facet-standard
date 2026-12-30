# RFC 0014: Private evidence, public outcomes

Incorporated in [FACET 2.2.0-alpha.8](../../archive/facet-v2.2.0-alpha.8.md) §13.12.

A terminal transcript is often collected by CI. Even a hash of a short input
can identify it. Keep the original Appendix F, attempt receipts and run journals
private. Verify them in full locally, then construct a new, narrow output
object. Never remove fields from a signed or hashed object and call it verified.

| Channel | Exposure |
| --- | --- |
| Agent stdout and local telemetry | Trusted diagnostics and categories, not the final model text or chain head |
| Verification | Consistency and optional comparison, not the supplied anchor |
| Recovery | Whether a stop exists, reason, counts and observed statuses; private reconstruction requires explicit local access |
| Attempt replay | Validate anchors and any required result first. Do not echo it by default. |
| Raw example | Explicitly requested, fixed synthetic fixture only; never arbitrary recordings |

A category digest groups equivalent outcomes across runs. It deliberately
collides for different inputs leading to the same category. It provides no
integrity for the underlying evidence. Do not use it as a deduplication key.

Agent retention is off unless selected by the host. Existing files are not
deleted on startup. The owner controls backup and disposal; changing retention
does not affect outstanding operation claims. Credentials are not evidence.
Contract identifiers used as diagnostics must be reviewed as public names.

Run `python3 rfcs/0014-private-evidence/check_vectors.py` for five independent
ASCII category vectors. They do not require any private inputs.
