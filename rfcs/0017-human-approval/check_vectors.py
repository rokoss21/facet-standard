"""Recompute the bounded ASCII integer example, not a general JCS implementation."""
import hashlib
import json
from pathlib import Path
import runpy


def payload(case):
    root = Path(__file__).resolve().parent
    old = root.parent / "0003-trusted-guard"
    api = runpy.run_path(str(old / "check_vectors.py"))
    digest = api["digest"]
    v = json.loads((old / "vectors.json").read_text(encoding="utf-8"))
    v.update(json.loads((root.parent / "0015-guarded-dispatch/vectors.json").read_text(encoding="utf-8")))
    v["source"] = v["source"].replace(v["edition"], case["edition"])
    v["contract"]["facet_version"] = case["edition"]
    doc = "sha256:" + hashlib.sha256(v["source"].encode()).hexdigest()
    v["operation_id"] = digest({
        "domain": "facet.operation/1", "scope_hash": v["handles"]["scope"],
        "document_hash": doc, "intent_hash": v["handles"]["intent"],
    })
    bound = api["proposal"](v, v["policy"], v["args"], v["snapshot"])
    proposal = digest({
        "domain": "facet.proposal/1", "operation_id": v["operation_id"],
        "actor_hash": v["handles"]["actor"], "host_profile_id": v["host_profile_id"],
        "schema_hash": bound["schema_hash"], "policy_version": "1",
        "policy_hash": bound["policy_hash"], "args_hash": bound["args_hash"],
        "float_tags": [],
    })
    message = {
        "domain": "facet.human-approval/1", "policy_version": "1",
        "key_id": "reviewer-1", "decision": case["decision"],
        "proposal_hash": proposal, "binding_hash": digest(bound),
        "nonce": "ab" * 16, "expires_at": 100,
    }
    return doc, json.dumps(message, sort_keys=True, separators=(",", ":"))


def check():
    root = Path(__file__).resolve().parent
    spec = (root.parents[1] / "archive/facet-v2.2.0-alpha.11.md").read_text(encoding="utf-8")
    rows = json.loads((root / "vectors.json").read_text(encoding="utf-8"))
    assert [row["decision"] for row in rows] == ["allow", "deny"]
    for row in rows:
        assert f'**Version:** {row["edition"]}' in spec and "### 13.14 " in spec
        assert payload(row) == (row["document_hash"], row["message"])
        assert len(bytes.fromhex(row["public_key"])) == 32
        assert len(bytes.fromhex(row["signature"])) == 64
    print("RFC 0017: approval and refusal preimages agree")


if __name__ == "__main__":
    check()
