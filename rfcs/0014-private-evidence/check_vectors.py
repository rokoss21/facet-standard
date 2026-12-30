"""Independent ASCII vectors for §13.12, not a general JCS implementation."""
import hashlib
import json
from pathlib import Path


def check():
    base = Path(__file__).resolve().parent
    data = json.loads((base / "vectors.json").read_text(encoding="utf-8"))
    spec = (base.parents[1] / "archive/facet-v2.2.0-alpha.8.md").read_text(encoding="utf-8")
    assert f'**Version:** {data["edition"]}' in spec and "### 13.12 " in spec
    outcomes = data["outcomes"]
    assert set(outcomes) == {"completed", "incomplete", "policy_denied", "handler_failed", "succeeded"}
    for reason, digest in outcomes.items():
        body = json.dumps({"domain": "facet.outcome/1", "reason": reason},
                          separators=(",", ":"), sort_keys=True)
        assert digest == "sha256:" + hashlib.sha256(body.encode()).hexdigest()
    print("RFC 0014: five public category vectors checked")


if __name__ == "__main__":
    check()
