"""Check the fixed ASCII/boolean RFC 0018 cases without a compiler."""
import hashlib
import json
from pathlib import Path

cases = json.loads(Path(__file__).with_name("vectors.json").read_text())
assert len(cases) == 12
for old, new in zip(cases[::2], cases[1::2]):
    assert old["case"] == new["case"] and old["policy"] == new["policy"]
    for v, edition, version in [(old, "2.2.0-alpha.11", "1"), (new, "2.2.0-alpha.12", "2")]:
        assert (v["facet_version"], v["policy_version"]) == (edition, version)
        p = v["policy"]
        digest = None
        if p is not None:
            body = json.dumps(dict(policy=p, policy_version=version),
                              sort_keys=True, separators=(",", ":")).encode()
            digest = "sha256:" + hashlib.sha256(body).hexdigest()
        assert digest == v["policy_hash"]
        matches = [(kind, rule["id"]) for kind in ("deny", "allow")
                   for rule in (p or {}).get(kind, [])
                   if rule["op"] == "tool_expose" and rule["name"] == "Tasks.get"
                   and rule.get("when", True)]
        kind, rule_id = matches[0] if matches else ("allow" if version == "1" else "deny", None)
        assert v["decision"] == ("allowed" if kind == "allow" else "denied")
        assert v["policy_rule_id"] == rule_id
print("RFC 0018: 12 exposure decisions and policy hashes verified")
