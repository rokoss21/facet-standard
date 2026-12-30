"""Check retry decisions and balances independently of any storage engine."""
import json
from pathlib import Path


def check():
    base = Path(__file__).resolve().parent
    data = json.loads((base / "vectors.json").read_text(encoding="utf-8"))
    spec = (base.parents[1] / "archive/facet-v2.2.0-alpha.5.md").read_text(encoding="utf-8")
    assert f'**Version:** {data["edition"]}' in spec and "### 13.9 " in spec
    assert data["edition"] in data["source"]
    assert data["workers"] == [2, 10, 100]
    seen = set()
    for case in data["cases"]:
        outcome = case["outcome"]
        failed = outcome in ("failed_confirmed", "reconciled_failure")
        assert failed or outcome in ("unknown", "succeeded")
        assert case["limit"] >= 1
        action = "stop"
        if outcome == "unknown":
            action = "query" if case["keyed"] else "manual"
        elif failed and case["limit"] > 1:
            action = "retry"
        spent = 0 if failed and action == "stop" else data["charge"]
        assert case["action"] == action, case["id"]
        assert case["calls"] == 1 + (action == "retry"), case["id"]
        assert case["available"] == data["budget"] - spent, case["id"]
        seen.add((outcome, action))
    assert seen == {("unknown", "query"), ("unknown", "manual"),
                    ("failed_confirmed", "retry"), ("reconciled_failure", "retry"),
                    ("failed_confirmed", "stop"), ("succeeded", "stop")}
    print(f"RFC 0011: {len(seen)} retry decisions checked")


if __name__ == "__main__":
    check()
