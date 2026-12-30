# FACET Language Standard

[![Production](https://img.shields.io/badge/production-2.1.3-196c68)](./archive/facet-v2.1.3.md)
[![Preview](https://img.shields.io/badge/preview-2.2.0--alpha.12-935119)](./SPECIFICATION.md)
[![License](https://img.shields.io/badge/license-MIT-44546a)](./LICENSE)

**FACET defines how to construct an AI request from a contract.** It specifies
how imports and typed inputs become ordered messages, which tool schemas may
be exposed, and what must happen before a guarded operation can start.
The result is a provider-independent request, not a prediction of the model's answer.

[Read the production standard](./archive/facet-v2.1.3.md) · [Explore the preview](./SPECIFICATION.md) · [Install the Rust compiler](https://github.com/rokoss21/facet-compiler#install) · [Browse the rationale](./RATIONALE.md)

## Choose an edition

| Document | Status | Use it for |
|---|---|---|
| [FACET 2.1.3](./archive/facet-v2.1.3.md) | Production recommendation | Existing contracts and inputs without a selector |
| [FACET 2.2.0-alpha.12](./SPECIFICATION.md) | Development specification | Opt-in testing of typed operations, portable Core and guarded execution |
| [Earlier editions](./archive/) | Historical texts and previews | Reading an existing contract or verifying its evidence against the right version |

This **review draft** is not a replacement for 2.1.3. The
[reference compiler](https://github.com/rokoss21/facet-compiler) has its own version:
`fct 0.2.0-alpha.12` on `review/provider-turn-safety`, distinct from the
[released v0.1.4 binary](https://github.com/rokoss21/facet-compiler/releases/tag/v0.1.4).
Policy version `"2"` requires an explicit `tool_expose` allow rule. Production
and previews through alpha.11 retain policy version `"1"`.

## Read a contract

This example opts into the preview so that you can run it in either profile.
Use the development compiler and name the file `hello.facet`:

```facet
@meta
  facet_version: "2.2.0-alpha.12"

@context
  budget: 3

@vars
  greeting: "Hello"

@user
  content: $greeting
```

```bash
facet-fct core --input hello.facet
facet-fct run --input hello.facet --pure
```

| Profile | Expected result | Why |
|---|---|---|
| Core | One user message, `Hello`, and `budget_units: 3` | Direct lookup of a merged literal. Core reports the budget without packing. |
| Hypervisor, Pure | `F901`, no request | Five UTF-8 bytes exceed three. A critical message cannot be truncated. |

Change the budget to `5` and both profiles retain the message. Quoting
`"$greeting"` would send the literal spelling instead. Profiles describe
**which phases run**; Pure and Exec describe **which effects are permitted**.
See [§2.1 and §11](./SPECIFICATION.md) and [RFC 0016](./rfcs/0016-portable-core/README.md).

## What the contract covers

1. **Resolve and check.** Normalize UTF-8, expand sandboxed imports in order, merge maps and validate types, policy and interface declarations.
2. **Compute and pack in Hypervisor.** Materialize inputs, evaluate dependencies, account for lens gas, then fit messages into the effective budget.
3. **Render.** Emit Canonical JSON with metadata, tools and messages. The document hash identifies the resolved source, not the response or all runtime inputs.
4. **Guard each applicable operation before dispatch.** Permission to expose a tool is not permission to run it. A deterministic denial is `F454`; a decision that cannot be established fails closed with `F455`.

Guard decisions occur at the operation, including during computation or
rendering. They are not an extra phase after rendering. An audit artifact is
separate from the request. It cannot by itself prove that a remote operation
took effect. Model accuracy, provider protocols and the correctness of
external services remain outside the language standard.

## What's in the 2.2 preview

| Question | Design and executable vectors |
|---|---|
| How do types constrain tool parameters and results? | [Signatures](./rfcs/0007-interface-constraints/README.md) and [typed outcomes](./rfcs/0008-tool-outcomes/README.md) |
| How do hosts distinguish a retry from a new operation? | [Operation identity](./rfcs/0009-operation-identity/README.md), [ledger](./rfcs/0010-operation-ledger/README.md) and [retry safety](./rfcs/0011-retry-safety/README.md) |
| What can be reconstructed without calling a tool? | [Offline replay](./rfcs/0012-offline-replay/README.md), [checkpoints](./rfcs/0013-run-checkpoints/README.md) and [private evidence](./rfcs/0014-private-evidence/README.md) |
| How do I make a tool visible without authorizing calls? | [Explicit tool exposure](./rfcs/0018-tool-exposure/README.md) |
| Who supplies authority? | [Trusted dispatch](./rfcs/0015-guarded-dispatch/README.md) and [one-use human approval](./rfcs/0017-human-approval/README.md) |
| How should a minimal renderer behave? | [Portable Core and multiline literals](./rfcs/0016-portable-core/README.md) |

The selected specification is normative. [RFCs](./rfcs/) explain design
decisions; a proposal alone is not a language feature. Native storage,
trusted state and approval verification require explicit host support.
Selecting an edition does not create credentials, a ledger or a transport.

## Verify the design

From this checkout, run the offline vector checks with Python 3.11 or newer:

```bash
for check in rfcs/*/check_vectors.py; do
  python3 "$check" || exit 1
done
```

For implementation evidence, see the compiler's
[edition pin](https://github.com/rokoss21/facet-compiler/blob/master/docs/conformance/edition.json),
[coverage report](https://github.com/rokoss21/facet-compiler/blob/master/docs/conformance/coverage-report.md)
and [cross-implementation tests](https://github.com/rokoss21/facet-compiler/blob/master/conformance/second_impl/DIVERGENCES.md).
A requirement mapped to a test is not a certification. Compare requests under
the same edition, profile, mode, host configuration, inputs and cache state.

When migrating, choose the edition in the entry file only. Imported modules
inherit it. Keep old source and artifacts for verification. Adding a selector
changes the document hash; regenerate the corresponding evidence rather than
editing a version string inside an old record.

## Further reading

[Manifesto](./MANIFESTO.md) · [Contract layer](./docs/contract-layer.md) · [Canonical JSON](./docs/canonical-json.md) · [Layout](./docs/token-box-model.md) · [Adapter requirements](./docs/adapter-requirements.md) · [Reproducibility](./docs/reproducibility.md)

## Author and license

[Emil Rokossovskiy](https://github.com/rokoss21) · [facetcore.dev](https://facetcore.dev/) · [rokoss21.com](https://rokoss21.com/)

This repository is available under the [MIT License](./LICENSE).
The reference compiler has [its own license terms](https://github.com/rokoss21/facet-compiler#license).
