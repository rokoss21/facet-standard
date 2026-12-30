"""Independent ASCII / safe integer dispatch fixture, not general JCS."""
import hashlib
import json
from pathlib import Path
import runpy


def check():
    base = Path(__file__).resolve().parent
    old = base.parent / "0003-trusted-guard"
    api = runpy.run_path(str(old / "check_vectors.py"))
    digest = api["digest"]
    v = json.loads((old / "vectors.json").read_text(encoding="utf-8"))
    v.update(json.loads((base / "vectors.json").read_text(encoding="utf-8")))
    spec = (base.parents[1] / "archive/facet-v2.2.0-alpha.9.md").read_text(encoding="utf-8")
    assert f'**Version:** {v["edition"]}' in spec and "### 13.13 " in spec
    assert v["edition"] in v["source"]
    v["contract"]["facet_version"] = v["edition"]
    doc = "sha256:" + hashlib.sha256(v["source"].encode()).hexdigest()
    v["operation_id"] = digest({
        "domain": "facet.operation/1", "scope_hash": v["handles"]["scope"],
        "document_hash": doc, "intent_hash": v["handles"]["intent"],
    })
    bound = api["proposal"](v, v["policy"], v["args"], v["snapshot"])
    expected = {
        "document_hash": doc, "operation_id": v["operation_id"],
        "proposal_hash": digest({
            "domain": "facet.proposal/1", "operation_id": v["operation_id"],
            "actor_hash": v["handles"]["actor"], "host_profile_id": v["host_profile_id"],
            "schema_hash": bound["schema_hash"], "policy_version": "1",
            "policy_hash": bound["policy_hash"], "args_hash": bound["args_hash"],
            "float_tags": [],
        }),
        "binding_hash": digest(bound),
    }
    assert expected == v["expected"]
    for case in v["cases"]:
        assert api["decide"](v, case) == case["expect"], case["id"]
    assert v["args"]["currency"] == v["currency"]
    amount = v["args"]["amount_minor"]
    assert 0 < amount <= v["budget"] < 2 * amount
    print(f'RFC 0015: operation, proposal, binding and {len(v["cases"])} decisions checked')


if __name__ == "__main__":
    check()
