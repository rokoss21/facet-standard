"""Independent §13.10 fixture oracle; ASCII keys, no floats in this corpus."""
import hashlib
import json
from pathlib import Path


def raw(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def h(value):
    return raw(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def heads(v):
    edition = v["edition"]
    handles = v["handles"]
    doc = raw(v["source"].encode())
    scope, intent = handles["scope"], handles["intent"]
    operation = h(dict(domain="facet.operation/1", scope_hash=scope,
                       document_hash=doc, intent_hash=intent))
    schema = h(v["descriptor"])
    policy = h(dict(policy_version="1", policy=v["policy"]))
    host = v["host_profile_id"]
    proposal = h(dict(domain="facet.proposal/1", operation_id=operation,
                      actor_hash=handles["actor"], host_profile_id=host,
                      schema_hash=schema, policy_version="1", policy_hash=policy,
                      args_hash=h(v["args"]), float_tags=[]))
    metadata = dict(facet_version=edition, policy_version="1", profile="hypervisor",
                    mode="exec", run_id="run-1", turn=1, call_id="call-1",
                    provider_id="offline", provider_version="1", host_profile_id=host,
                    document_hash=doc, policy_hash=policy, schema_hash=schema,
                    scope_hash=scope, intent_hash=intent, operation_id=operation,
                    proposal_hash=proposal, canonical_request_hash=h(v["canonical"]),
                    provider_request_hash=h(v["request"]), provider_response_hash=h(v["response"]),
                    snapshot_hash=h(v["snapshot"]))
    guard = dict(seq=1, op="tool_call", name="Stock.reserve", effect_class="write",
                 mode="exec", decision="allowed", policy_rule_id=None, error_code=None,
                 input_hash=h(dict(interface="Stock", fn="reserve", args=v["args"],
                                   host_profile_id=host, facet_version=edition)))
    base = [dict(state="proposed", validation="valid"), dict(state="authorized"),
            dict(state="reserved"), dict(state="dispatching")]
    cases = {"rejected": [dict(state="rejected", validation="invalid")],
             "reserved": base[:3], "cancelled": base[:3] + [dict(state="cancelled")],
             "dispatching": base, "succeeded": base + [dict(state="succeeded", result_hash=h(v["result"]))]}
    for state in ("failed_confirmed", "unknown"):
        cases[state] = base + [dict(state=state, error_hash=h(dict(state=state)))]
    cases["reconciled"] = cases["unknown"] + [dict(state="reconciled", outcome="succeeded",
                                                   receipt_hash=handles["actor"])]
    result = {}
    for name, events in cases.items():
        rejected = name == "rejected"
        meta = dict(metadata, proposal_hash=None) if rejected else metadata
        head = h(dict(domain="facet.evidence/3", metadata=meta, guard=None if rejected else guard))
        for seq, event in enumerate(events, 1):
            head = h(dict(prev=head, event=dict(event, seq=seq)))
        result[name] = head
    return result


def check():
    base = Path(__file__).resolve().parent
    spec = (base.parents[1] / "archive/facet-v2.2.0-alpha.6.md").read_text(encoding="utf-8")
    data = json.loads((base / "vectors.json").read_text(encoding="utf-8"))
    assert f'**Version:** {data["edition"]}' in spec and "### 13.10 " in spec
    assert data["heads"] == heads(data)
    for key in ("snapshot", "result", "args", "response", "canonical", "request"):
        assert heads(dict(data, **{key: None}))["succeeded"] != data["heads"]["succeeded"]
    print("RFC 0012: eight lifecycle heads and six commitment changes checked")


if __name__ == "__main__":
    check()
