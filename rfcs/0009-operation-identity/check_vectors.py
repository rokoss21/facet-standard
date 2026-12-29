"""Independent §13.7 replay. Fixtures use ASCII keys and exact nonintegral halves."""
from hashlib import sha256
import json
from pathlib import Path


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return "sha256:" + sha256(data.encode()).hexdigest()


def floats(value, path=""):
    if isinstance(value, float):
        yield [path, "float"]
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from floats(item, f"{path}/{i}")
    elif isinstance(value, dict):
        for k, item in value.items():
            escaped = k.replace("~", "~0").replace("/", "~1")
            yield from floats(item, f"{path}/{escaped}")


def check(v):
    version = v["edition"]
    spec = (Path(__file__).resolve().parents[2] / "archive" / "facet-v2.2.0-alpha.3.md").read_text(encoding="utf-8")
    if f"**Version:** {version}\n" not in spec or f'facet_version: "{version}"' not in v["source"]:
        raise ValueError("edition mismatch")
    doc = "sha256:" + sha256(v["source"].encode()).hexdigest()
    policy = digest({"policy_version": "1", "policy": v["policy"]})
    schema = digest(v["descriptor"])
    if (doc, policy, schema) != (v["document_hash"], v["policy_hash"], v["schema_hash"]):
        raise ValueError("document, policy or schema mismatch")
    if any(digest(k) != value for k, value in v["handles"].items()):
        raise ValueError("invalid synthetic handle")
    claims = {}
    outcomes = []
    for row in v["attempts"]:
        args = row.get("args", v["attempts"][0]["args"])
        op = digest({"domain": "facet.operation/1", "document_hash": doc,
                     "scope_hash": digest(row.get("scope", "scope")),
                     "intent_hash": digest(row.get("intent", "intent"))})
        proposal = digest({"domain": "facet.proposal/1", "operation_id": op,
                           "actor_hash": digest(row.get("actor", "actor")),
                           "host_profile_id": v["host_profile_id"], "schema_hash": schema,
                           "policy_version": "1", "policy_hash": policy, "args_hash": digest(args),
                           "float_tags": sorted(floats(args))})
        if op not in claims:
            result = "first"
            claims[op] = proposal
        else:
            result = "duplicate" if claims[op] == proposal else "conflict"
        if (op, proposal, result) != (row["operation_id"], row["proposal_hash"], row["outcome"]):
            raise ValueError(f"unexpected binding for {row['id']}")
        outcomes.append(result)
    if outcomes != ["first", "duplicate", "conflict", "conflict", "first", "first", "duplicate"]:
        raise ValueError("incomplete attempt matrix")
    print("RFC 0009: 7 attempts, 3 first claims, 2 duplicates, 2 conflicts")


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8")))
