"""Small independent §13.11 oracle for the fixed ASCII corpus."""
import hashlib
import json
from pathlib import Path


def h(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(data).hexdigest()


def records(data):
    guard = data["guard"]
    start = dict(kind="start", metadata=data["metadata"])
    allowed = dict(kind="guard", event=guard)
    denied = dict(kind="guard", event=dict(guard, decision="denied", error_code="F454"))
    valid = dict(kind="return", status="validated_result")
    unknown = dict(kind="return", status="unknown")
    def stop(reason):
        return dict(kind="stop", turns=2, reason=reason)

    return {
        "completed": [start, allowed, valid, stop("completed")],
        "incomplete": [start, allowed],
        "denied": [start, denied, stop("policy_denied")],
        "failed": [start, allowed, unknown, stop("handler_failed")],
        "rejected": [start, stop("provider_rejected")],
        "exhausted": [start, allowed, valid, stop("recording_exhausted")],
    }


def vectors(data):
    result = {}
    for name, events in records(data).items():
        head = h({"domain": "facet.run/1"})
        for i, event in enumerate(events, 1):
            head = h(dict(prev=head, event=dict(event, seq=i)))
        result[name] = head
    return result


def check():
    base = Path(__file__).resolve().parent
    spec = (base.parents[1] / "archive/facet-v2.2.0-alpha.7.md").read_text(encoding="utf-8")
    data = json.loads((base / "vectors.json").read_text(encoding="utf-8"))
    assert f'**Version:** {data["metadata"]["facet_version"]}' in spec and "### 13.11 " in spec
    assert vectors(data) == data["heads"]
    assert len(set(data["heads"].values())) == 6
    modified = dict(data, guard=dict(data["guard"], name="Inventory.change"))
    assert vectors(modified)["completed"] != data["heads"]["completed"]
    print("RFC 0013: six run checkpoints and changed guard checked")


if __name__ == "__main__":
    check()
