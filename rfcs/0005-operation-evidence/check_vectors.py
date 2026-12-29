"""RFC 0005: independent check of trusted offline fixtures, not a general verifier."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def digest(value):
    # ASCII property names and safe integer counters in these examples only.
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "sha256:" + sha256(encoded.encode("utf-8")).hexdigest()


def chain(seed, events):
    head = seed
    for i, event in enumerate(events, start=1):
        require(type(event["seq"]) is int and event["seq"] == i, "noncontiguous seq")
        head = digest({"prev": head, "event": event})
    return head


def guard_head(guard, context, seeds):
    require(context == {"profile": "hypervisor", "mode": "exec"}, "wrong context")
    metadata = guard["metadata"]
    require(metadata["facet_version"] == "2.1.3" and metadata["policy_version"] == "1",
            "unsupported version")
    seed = digest({**metadata, **context})
    require(seed == seeds["legacy"], "legacy seed mismatch")
    log = guard["provenance"]
    require(all(e["mode"] == context["mode"] for e in log["events"]), "wrong mode")
    head = chain(seed, log["events"])
    require(log["hash_chain"] == {"algo": "sha256", "head": head}, "legacy head mismatch")
    return head


def check_case(v, case):
    key = case["guard"]
    guard, meta, seeds = v["guards"][key], v["metadata"][key], v["seeds"][key]
    require(v["version"] == "facet.evidence/2", "unexpected version")
    require(guard_head(guard, v["context"], seeds) == meta["guard_head"], "different guard")
    op = digest({"domain": "facet.operation/1", "scope_hash": meta["scope_hash"],
                 "document_hash": guard["metadata"]["document_hash"],
                 "intent_hash": meta["intent_hash"]})
    require(meta["operation_id"] == op, "wrong operation")
    decision = guard["provenance"]["events"][-1]
    require(decision["op"] == "tool_call", "wrong operation kind")
    seed = digest({"domain": v["version"], "metadata": meta})
    require(seed == seeds["receipt"], "receipt seed mismatch")
    events = case["events"]
    require(case["head"] == chain(seed, events), "receipt head mismatch")
    require(events[0] == {"seq": 1, "state": "proposed", "validation": "valid"}, "validation")
    path = [e["state"] for e in events[1:]]
    if decision["decision"] == "denied":
        require(path == ["denied"] and events[-1]["code"] == decision.get("error_code", "F454"),
                "wrong denial")
    else:
        require(decision["decision"] == "allowed", "unexpected decision")
        if path in (["authorized", "cancelled"], ["authorized", "reserved", "cancelled"]):
            return
        require(path[:3] == ["authorized", "reserved", "dispatching"], "missing prerequisite")
        require(path[3:] in (["succeeded"], ["failed_confirmed"], ["unknown"],
                              ["unknown", "reconciled"]), "bad terminal state")


def check(v):
    cases = {case["id"]: case for case in v["cases"]}
    require(len(v["cases"]) == 6 and set(cases) == {
        "success", "deny", "failed", "cancelled", "unknown", "reconciled"
    }, "missing case")
    for case in v["cases"]:
        check_case(v, case)
    require(cases["reconciled"]["events"][:-1] == cases["unknown"]["events"], "lost prefix")
    for kind in ("version", "legacy", "seq", "missing", "head", "reordered", "skip_reserve"):
        altered = deepcopy(v)
        case = altered["cases"][0]
        events = case["events"]
        if kind == "version":
            altered["version"] = "future"
        elif kind == "legacy":
            altered["guards"]["allow"]["provenance"]["events"][0]["name"] = "other"
        elif kind == "seq":
            events[1]["seq"] = 1
        elif kind == "missing":
            events.pop()
        elif kind == "head":
            case["head"] = digest("other")
        elif kind == "reordered":
            events[2], events[3] = events[3], events[2]
        else:
            events.pop(2)
            for i, event in enumerate(events, start=1):
                event["seq"] = i
            case["head"] = chain(altered["seeds"]["allow"]["receipt"], events)
        try:
            check_case(altered, case)
        except ValueError:
            continue
        raise AssertionError(f"accepted {kind}")


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8")))
    print("RFC 0005: 2 legacy chains, 6 lifecycle receipts, 7 rejected mutations")
