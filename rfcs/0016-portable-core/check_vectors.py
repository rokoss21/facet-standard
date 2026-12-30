"""Validate the edition, fixture shape and independent Core expectations."""
import json
from pathlib import Path


def check():
    root = Path(__file__).resolve().parent
    spec = (root.parents[1] / "archive/facet-v2.2.0-alpha.10.md").read_text(encoding="utf-8")
    suite = json.loads((root / "vectors.json").read_text(encoding="utf-8"))
    assert f'**Version:** {suite["edition"]}' in spec
    assert "Core literal lookup" in spec and "INLINE-SEP" in spec
    cases = {case["id"]: case for case in suite["cases"]}
    assert len(cases) == len(suite["cases"]) == 19
    for case in cases.values():
        assert case["source"].endswith("\n")
        if "error" in case:
            assert set(case) == {"id", "source", "error"}
            assert case["error"] in {"F001", "F003", "F401", "F405", "F451", "F801"}
        else:
            assert set(case) == {"id", "source", "budget", "messages"}
            assert case["budget"] in (1, 4096)
    assert cases["nested"]["messages"] == cases["path"]["messages"]
    assert cases["quoted"]["messages"][0]["content"] == "$prompt"
    assert cases["gated"]["messages"] == []
    over = cases["over-budget"]
    assert len(over["messages"][0]["content"].encode()) > over["budget"]
    print(f"{len(cases)} portable Core vectors checked")


if __name__ == "__main__":
    check()
