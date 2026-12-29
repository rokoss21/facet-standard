"""Independent check of the small RFC 0002 fixture, not a schema engine."""

import hashlib
import json
from pathlib import Path


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate member")
    return obj


def reject(token):
    raise ValueError("number outside the recorded domain")


def parse_float(token):
    value = float(token)
    significand = token.lower().partition("e")[0]
    if not abs(value) <= 9007199254740991 or (
        value == 0 and any(c in "123456789" for c in significand)
    ):
        reject(token)
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject, parse_float=parse_float)


def matches(value, schema):
    if "oneOf" in schema:
        return sum(matches(value, member) for member in schema["oneOf"]) == 1
    kind = schema["type"]
    if kind == "object":
        return (isinstance(value, dict) and schema["additionalProperties"] is False
                and value.keys() == schema["properties"].keys() == set(schema["required"])
                and all(matches(value[k], v) for k, v in schema["properties"].items()))
    if kind == "array":
        return isinstance(value, list) and all(matches(v, schema["items"]) for v in value)
    if kind == "integer":
        return type(value) is int and abs(value) <= 9007199254740991
    if kind == "string":
        return isinstance(value, str)
    if kind == "null":
        return value is None
    raise ValueError(f"unsupported fixture schema: {kind}")


def check(vectors):
    descriptor = vectors["descriptor"]
    encoded = json.dumps(descriptor, sort_keys=True, separators=(",", ":")).encode("ascii")
    if "sha256:" + hashlib.sha256(encoded).hexdigest() != vectors["schema_hash"]:
        raise ValueError("schema_hash differs from the descriptor")
    for case in vectors["args"]:
        try:
            value = decode(case["raw"])
        except ValueError:
            outcome = "invalid_json"
        else:
            outcome = "accept" if matches(value, descriptor["input_schema"]) else "invalid_arguments"
        if case["expect"] != outcome:
            raise ValueError(f"{case['id']}: got {outcome}")
    for case in vectors["results"]:
        valid = matches(case["value"], descriptor["output_schema"])
        if case["expect"] != ("accept" if valid else "invalid_result"):
            raise ValueError(case["id"])


if __name__ == "__main__":
    cases = decode(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8"))
    check(cases)
    print(f"Descriptor digest, {len(cases['args'])} argument and {len(cases['results'])} result vectors passed.")
