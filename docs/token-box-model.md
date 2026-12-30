# Token Box Model

This is a guide to **Phase 4 in Hypervisor**, not a separate specification.
Use §§10.4, 11, 12 and 18 of the [selected edition](../SPECIFICATION.md)
or the [frozen production text](../archive/facet-v2.1.3.md). In the preview,
Core reports a budget in metadata but does not run layout (§2.1.1).

## Count bytes, not provider tokens

For string content, one FACET Unit is one UTF-8 byte after NFC and LF
normalization. For example, both a precomposed `é` and `e` followed by
U+0301 cost two units; CRLF costs one. Provider token estimates cannot
change which messages fit. This budget does not predict a provider's
token limit or the size of an entire JSON request.

Each included message contributes one section. A false `when` removes the
block before layout. A section with `shrink: 0` is critical regardless of
role. This is the default for **all** roles unless overridden by
`@context.defaults` or a message. Critical content cannot be compressed,
truncated or dropped. Positive `shrink` makes a section flexible.

## Work through a request

```facet
@context
  budget: 4
@system
  content: "OK"
@user
  content: "Aé"
  min: 1
  shrink: 1
```

The fixed load is two units. The user message costs three. With four
units available, the user has room for two bytes. The longest valid
prefix within that allowance is `A`, not the first two bytes of `Aé`.

| Budget | Result in Hypervisor |
| ---: | --- |
| 5 | Keep `OK` and `Aé` unchanged. |
| 4 | Keep `OK` and `A`. One unit is unused. |
| 2 | Keep only `OK`. The flexible section cannot retain its one-unit minimum. |
| 1 | Reject with `F901`: even `OK` does not fit. |

## Packing order

1. Compute the fixed load. If it exceeds the budget, stop with `F901`.
2. If everything fits, keep every section, including empty strings.
   §11.3 does not prescribe expanding content to consume spare space.
3. Visit flexible sections in ascending priority, then descending
   `shrink`, then original section order. This is the order of
   **reduction**, not a new order for messages.
4. While over budget, apply the section's optional strategy first and
   remeasure. In Pure mode strategies are restricted to Level 0 (§9.8).
   If still necessary, shorten from the end without splitting UTF-8 or
   keeping less than the minimum. A minimum constrains retained content,
   not whether the section can be dropped.
5. In the preview the effective minimum is the smaller of the declared
   minimum and the section size. Drop a flexible section at its floor
   if still over budget. Stop when the request fits. Surviving messages
   keep canonical role order and relative order within a role (§18.1.2).

## When a strategy runs

For a flexible section containing `"  OK  "`, compare two budgets:

```facet
@context
  budget: 2
@user
  content: "  OK  "
  shrink: 1
  strategy: "" |> trim()
```

With two units, the strategy receives the section's content (§11.3).
Trimming leaves `OK`, which fits without truncation. With six units
the whole section fits already: the result is the original string, spaces
included. Do not rely on a strategy to remove sensitive data.

§9.8 requires more than Level 0 in Pure mode. On valid NFC+LF strings
the transformation must be deterministic, total and idempotent, independent
of locale, time, environment variables, files and network. For example,
trimming twice yields the same text as trimming once. By contrast, removing
every non-overlapping `ab` once from `aabb` yields `ab`; a second pass
would change it again. Check the **whole pipeline**, not just each step:
trimming and then deleting `X` from `X OK` exposes a leading space that
the second pass removes. A host's supported subset is not an additional
language rule.

## An unrepresentable minimum

A byte offset need not be a character boundary. With one byte remaining,
a flexible `é` and `min: 1`, neither the whole character nor the empty
prefix is a valid retained result. If it is the only flexible section,
dropping it is the only way to respect both the minimum and the budget.
A retained empty string with `min: 0` is different from a dropped section.

The preview does not explicitly specify a second-pass tie-break when
several sections have such gaps. Do not infer a portable choice among
multiple fitting subsets from a single compiler's output. The examples
above concern strings, not a byte representation for multimodal assets.
