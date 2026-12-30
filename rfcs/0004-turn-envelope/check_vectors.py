"""Check the RFC 0004 offline examples, not a general provider parser."""
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def correlated(calls, ids):
    expected = [call["id"] for call in calls]
    return bool(expected) and all(s.strip() for s in expected) and (
        len(set(expected)) == len(expected) and expected == ids
    )


def recover(client):
    raw = client["response"]
    if client["provider_id"] == "openai-responses.v1":
        request = client["request"]
        tool, = request["tools"]
        require(request["store"] is False and tool["strict"] is True and
                tool["parameters"]["additionalProperties"] is False and
                tool["name"] == "Inventory__lookup", "wrong Responses capability")
        require(raw["status"] == "completed" and raw["model"] == request["model"],
                "wrong Responses envelope")
        items = raw["output"]
        require(client["tail"][:len(items)] == items, "changed Responses items")
        calls = [(c["call_id"], c["name"], json.loads(c["arguments"]))
                 for c in items if c["type"] == "function_call"]
        rest = client["tail"][len(items):]
        require(all(r["type"] == "function_call_output" for r in rest), "wrong output")
        replies = [(r["call_id"], json.loads(r["output"])) for r in rest]
    elif client["provider_id"] == "openai-compat.v1":
        assistant, *rest = client["tail"]
        require(assistant["role"] == "assistant", "wrong role")
        require(raw["choices"] == [{"finish_reason": "tool_calls", "message": assistant}],
                "changed Chat assistant")
        calls = [(c["id"], c["function"]["name"], json.loads(c["function"]["arguments"]))
                 for c in assistant["tool_calls"]]
        require(all(r["role"] == "tool" for r in rest), "wrong Chat role")
        replies = [(r["tool_call_id"], json.loads(r["content"])) for r in rest]
    else:
        require(client["provider_id"] == "anthropic-messages.v1", "unknown profile")
        assistant, *rest = client["tail"]
        require(assistant["role"] == "assistant", "wrong role")
        require(raw["stop_reason"] == "tool_use" and raw["content"] == assistant["content"],
                "changed or reordered Messages blocks")
        calls = [(b["id"], b["name"], b["input"]) for b in assistant["content"]
                 if b["type"] == "tool_use"]
        require(len(rest) == 1 and rest[0]["role"] == "user", "expected one result batch")
        replies = []
        for r in rest[0]["content"]:
            body = json.loads(r["content"])
            require(r["type"] == "tool_result" and r["is_error"] is (body["kind"] == "tool_error"),
                    "invalid result flag")
            replies.append((r["tool_use_id"], body))

    require(all(name == "Inventory__lookup" for _, name, _ in calls), "unknown tool")
    require(all("id" not in body for _, body in replies), "ambiguous result id")
    return ([{"id": i, "name": "Inventory.lookup", "arguments": a} for i, _, a in calls],
            [{"id": i, **body} for i, body in replies])


def check(v):
    require(v["version"] == "facet.turn/1", "unsupported envelope version")
    require([c["provider_id"] for c in v["clients"]] ==
            ["openai-compat.v1", "anthropic-messages.v1"], "profiles missing")
    responses = json.loads(Path(__file__).with_name("responses.json").read_text(encoding="utf-8"))
    require(responses["provider_id"] == "openai-responses.v1", "wrong Responses profile")
    for client in [*v["clients"], responses]:
        calls, results = recover(client)
        require(calls == v["calls"] and results == v["results"], "lost call or result")
        require(correlated(calls, [r["id"] for r in results]), "wrong order")
        for case in v["reject"]:
            require(not correlated(calls, case["ids"]), case["case"])
    print(f"Three native tails round-trip; {len(v['reject'])} invalid ID lists rejected per client.")


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8")))
