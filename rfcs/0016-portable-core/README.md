# RFC 0016: Portable Core messages and inline literals

Incorporated in [FACET 2.2.0-alpha.10](../../archive/facet-v2.2.0-alpha.10.md), sections
2.1.1 and 5.3 and informative Appendix B. Review only.

Core already has a merged literal map. A single lookup and a finite path
walk need no dependency graph. Returning the source spelling of a missing
variable is ambiguous; rejecting every reference would make even imported
literal overrides unusable. Quoted dollar strings are still data.

A Core budget describes the target, not a guarantee. Rejecting or packing
oversize messages would make a minimal renderer implement part of Phase 4.
Use Hypervisor when a bounded layout is required. Compare full requests
within one profile; cross-profile layout differences are intentional.

Inside brackets a physical line break may separate entries, including in
nested maps. Commas remain useful on shared lines. A comment-only line
does not insert an element. The document hash covers resolved source,
including comments; equivalent content does not imply identical hashes.

## Migration and checks

Opt in with the entry selector in vectors.json. Earlier editions retain
their selectors, hashes and archived texts. Rebuild caches, signatures and
evidence for the selected edition. No change to policy version 1.
Run `python3 rfcs/0016-portable-core/check_vectors.py` from the standard
checkout. The compiler separately runs these vectors against the Rust
and independent Python Core implementations, including negative cases.
