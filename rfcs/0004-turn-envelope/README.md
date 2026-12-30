# RFC 0004: Typed turns and native continuations

**Status:** proposed for review (SPEC-06, R-05/R-06). **Profile:**
`facet.turn/1`. Offline client tools, non-streaming. This is not a new
FACET source construct or an amendment to [v2.1.3](../../archive/facet-v2.1.3.md).
It builds on [typed operations](../0002-typed-operations/README.md).

## Boundary

The §18 request is the immutable starting context. Its role ordering,
metadata, document hash and Appendix F chain remain unchanged. A provider
answer is **not** a new source block. Appending user text to impersonate a
tool result loses both its origin and its correlation ID.

For this profile, route a sequence of validated exchanges separately:

```text
request[n] = render(target, canonical_request, exchanges[0..n])
exchange   = complete assistant turn + ordered correlated replies
```

The host owns one session per run and fixes the profile, provider ID,
dialect, model and original request. Never replay provider-bound blocks
into a different session or model. Switching starts a new session. Any
portable summary must be an explicit new input, not an automatic rewrite.
Adapters perform pure translation only. They never authorize or dispatch.

## Semantics

1. Decode the full terminal response before accepting any call. Classify
   it as complete text, complete tool calls, refused, incomplete, schema
   failure, transport failure or unsupported/malformed. Only the two
   complete outcomes can advance. An unknown terminal signal, unsupported
   content or failed envelope cannot authorize its apparently valid prefix.
2. A complete assistant turn preserves ordered `assistant_text`, `tool_call`
   and supported provider-bound opaque blocks. A tool call contains
   `{id, name, arguments}`: a nonblank case-sensitive ID, the exact exposed
   `Interface.fn` and a JSON object. IDs are unique within the session,
   not business idempotency keys. Calls may repeat a function name.
   Presentation text is not a reversible representation of the turn.
3. Validate the entire batch, including ID reuse, exposure, arguments and
   representability, before the first handler. Guard each operation
   separately. An invalid result, policy stop or uncertain effect is not
   a recoverable tool reply. Stop without committing a partial exchange;
   retain prior decisions. This does not roll back effects.
4. Correlate exactly one reply per call, in call order. A reply is
   `{id, kind:"tool_result", value:<typed JSON>}` (including an explicit
   null if permitted) or `{id, kind:"tool_error", code:<safe label>}`.
   Only the host may designate a tool error as recoverable. Never export
   exception text as a label. Missing, extra, swapped, reused, duplicate or
   blank IDs fail the whole batch. Never guess by function name or reorder
   replies. Commit to history only after all these checks pass.
5. Render the complete previously accepted history in chronology, without
   mutating §18 or reexecuting a handler. Reject unrepresentable content,
   including unsupported opaque blocks. Budgeting the next context and
   retaining durable evidence are separate host obligations; no decision
   hash alone proves delivery or execution.

## Declared mapping profiles

A mapping is semantically equivalent if the original base plus the native
tail recovers all assistant block boundaries and order, canonical names,
typed arguments, IDs, reply kinds and values without guessing. The host
retains the original system-message boundaries. The proposal permits
different container counts, **not** arbitrary concatenation, loss of role
or schema changes. The stricter legacy [one-to-one recommendation](../../docs/adapter-requirements.md)
does not describe this proposed continuation profile.

| Capability | `openai-compat.v1` (Chat) | `anthropic-messages.v1` (Messages) |
| --- | --- | --- |
| Base system instructions | Ordered system messages | Ordered top-level system blocks, with original grouping retained by host |
| Assistant | One optional text field plus one function-call array | One ordered content array, including text interleaved with tool uses |
| Argument encoding | JSON object encoded as a string | JSON object in `input` |
| Matching | Function call `id` to `tool_call_id` | Tool use `id` to `tool_use_id` |
| Results | One `role: tool` message per call | One following `role: user` container with only ordered `tool_result` blocks |
| Protected continuation | Unsupported | Retain complete `thinking` with signature and `redacted_thinking` with data, in place |

For both profiles, the reply content is compact JSON text of the tagged
reply **excluding** its ID (carried by the native field). Messages also
sets `is_error` to match the kind. Thus a successful object resembling an
error cannot turn into an error. A typed string is JSON-encoded, not
interpreted as markup. Emit only names in the base request's reversible
map. No fallback conversion between dialects. Do not log, display, edit,
verify by guesswork or move opaque fields. These are synthetic offline
profiles, not claims of support for every transport, model, streaming or
server-side tool.

Protocol references: [Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create),
[parallel client tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)
and [Messages content blocks](https://platform.claude.com/docs/en/api/messages).
Strict reply order, session-unique IDs and tagged content are FACET host
choices, not universal vendor requirements.

## Stateless Responses mapping (ADP-08, R-10)

The [third recording](responses.json) extends this draft, not the normative
language or §18. The offline `openai-responses.v1` profile uses an explicit
model, `store: false`, encrypted reasoning inclusion, one ordered `input`
message per text message and flat `type: function` tools with `strict: true`.
It makes the closed operation parameter list explicit at the root with
`additionalProperties: false`. Keep required fields and property schemas
intact. Reject open maps, unrestricted values, unions, standalone null,
unmapped media and other unsupported schemas rather than silently weakening
strictness or translating through Chat.

Accept only a completed response for the fixed model. Check every item,
including the last, before exposing any call. Preserve the whole ordered
`output` sequence: assistant messages with plain output text, reasoning
items with opaque encrypted content, and client function calls with JSON
object arguments encoded as strings. Preserve message phases and original
argument strings. Reasoning is private continuation data, not display text.
Reject refusal, errors, incomplete or unknown items, missing protected
data, reused item IDs or reused call IDs. Item IDs and call IDs are
separate session namespaces.

Append those items to `input`, then one `function_call_output` per call.
Use the call's `call_id`, **not** the item's `id`, and compact tagged reply
JSON in `output`. No server-side history, streaming, hosted tools or
inference. This is a deliberately narrow client profile, not a claim
about every model. See [function calling](https://developers.openai.com/api/docs/guides/function-calling)
and [stateless reasoning](https://developers.openai.com/api/docs/guides/reasoning).

## Executable examples

[Two recordings](vectors.json) call the same tool twice with different
arguments. Both carry a success and a recoverable error. The Messages
fixture additionally interleaves text and synthetic protected data.
`tail` is exactly the suffix after the base conversation, not a replacement
for the base. Run `python3 rfcs/0004-turn-envelope/check_vectors.py` to
reverse all three mappings and check six invalid reply orders. This fixture
checker does not call providers or execute handlers.
