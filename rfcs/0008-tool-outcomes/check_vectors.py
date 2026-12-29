"""Independent finite oracle for the two §13.6 example declarations."""

import json
from pathlib import Path


def expected(row):
    if "result" in row and "handler_error" in row:
        raise ValueError("ambiguous outcome")
    if "result" not in row and "handler_error" not in row:
        return ("missing_handler", [], None, None)
    if row["fn"] == "note":
        valid = not row["args"] and row["result"] == {"error": "out of stock"}
        if not valid:
            raise ValueError("unexpected note fixture")
    elif row["fn"] == "reserve":
        units = row["args"]["units"]
        if type(units) is not int:
            raise ValueError("unexpected quantity type")
        if not 1 <= units <= 8:
            return ("invalid_arguments", [], "/units", "max" if units > 8 else "min")
        if row.get("handler_error") is True:
            return ("handler_failed", ["unknown"], None, None)
        result = row["result"]
        if result is not None and (type(result) is not int or result < 0):
            return ("invalid_result", ["unknown"], "", "min")
    else:
        raise ValueError("unknown fixture")
    return ("completed", ["validated_result"], None, None)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    vectors = json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8"))
    version = vectors["edition"]
    spec = (root / "archive" / "facet-v2.2.0-alpha.2.md").read_text(encoding="utf-8")
    if f"**Version:** {version}\n" not in spec or f'facet_version: "{version}"' not in vectors["source"]:
        raise ValueError("edition drift")
    if len(vectors["cases"]) != 7:
        raise ValueError("missing fixture")
    for i, row in enumerate(vectors["cases"]):
        if expected(row) != (row["stop"], row["entries"], row.get("path"), row.get("constraint")):
            raise ValueError(f"wrong outcome at case {i}")
    print("RFC 0008: 7 typed outcomes, handler entries and failure pointers")
