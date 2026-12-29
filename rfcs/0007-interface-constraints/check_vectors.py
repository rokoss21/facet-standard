"""Check the alpha.1 corpus independently of the Rust compiler."""
from hashlib import sha256
import json
from pathlib import Path
import re


def matches(value, schema):
    if "oneOf" in schema:
        return sum(matches(value, arm) for arm in schema["oneOf"]) == 1
    kind = schema["type"]
    if kind == "object":
        props = schema["properties"]
        return (type(value) is dict and schema["additionalProperties"] is False
                and value.keys() == props.keys() == set(schema["required"])
                and all(matches(value[k], child) for k, child in props.items()))
    if kind == "integer":
        limit = 2**53 - 1
        return (type(value) is int
                and schema.get("minimum", -limit) <= value <= schema.get("maximum", limit))
    if kind == "null":
        return value is None
    if kind == "string":
        if "pattern" in schema:
            if schema["pattern"] != "^[A-Z]{2}[0-9]+$":
                raise ValueError("unexpected fixture pattern")
            return type(value) is str and re.fullmatch("[A-Z]{2}[0-9]+", value) is not None
        return type(value) is str and value in schema["enum"]
    raise ValueError(f"unsupported fixture type: {kind}")


def check(cases):
    descriptor = cases["descriptor"]
    version = descriptor["facet_version"]
    spec = Path(__file__).resolve().parents[2].joinpath("archive", "facet-v2.2.0-alpha.1.md").read_text(encoding="utf-8")
    if (f"**Version:** {version}\n" not in spec or cases["source"] not in spec
            or f'facet_version: "{version}"' not in cases["source"]):
        raise ValueError("edition or source differs from the specification")
    raw = json.dumps(descriptor, sort_keys=True, separators=(",", ":")).encode("ascii")
    if "sha256:" + sha256(raw).hexdigest() != cases["schema_hash"]:
        raise ValueError("descriptor hash mismatch")
    for key, schema in [("args", "input_schema"), ("results", "output_schema")]:
        for i, case in enumerate(cases[key]):
            value = json.loads(case["raw"]) if key == "args" else case["value"]
            if matches(value, descriptor[schema]) != case["accept"]:
                raise ValueError(f"{key} case {i} differs from the contract")


if __name__ == "__main__":
    vectors = json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8"))
    check(vectors)
    print(f"RFC 0007: edition, schema hash, {len(vectors['args'])} calls, {len(vectors['results'])} results")
