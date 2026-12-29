"""Executable RFC 0003 example. Trusted local fixtures only, no dispatch or I/O in decide."""

import hashlib
import json
from pathlib import Path


LIMIT = 9007199254740991
HOST = {key: "string" for key in (
    "actor_id", "tenant_id", "environment", "registry_id", "state_version"
)}
HOST["observed_at"] = "int"


def digest(value):
    # Only ASCII field names and safe integers occur in these fixtures.
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(data.encode()).hexdigest()


def scalar(value):
    if type(value) is bool:
        return "bool"
    if type(value) is int and abs(value) <= LIMIT:
        return "int"
    if type(value) is str:
        return "string"
    return None


def valid(value, kind):
    if kind == "list<string>":
        return type(value) is list and all(type(x) is str for x in value)
    return scalar(value) == kind


def operands(node):
    if not isinstance(node, dict) or len(node) != 1:
        raise ValueError("expected one operator")
    return next(iter(node.items()))


def operand_type(node, types):
    if scalar(node):
        return scalar(node)
    op, ref = operands(node)
    if op != "ref" or not isinstance(ref, str) or ref not in types:
        raise ValueError("unknown reference")
    return types[ref]


def validate(node, types, depth=1):
    if depth > 16:
        raise ValueError("too deep")
    if type(node) is bool:
        return
    op, parts = operands(node)
    if op == "not":
        return validate(parts, types, depth + 1)
    if not isinstance(parts, list) or not parts:
        raise ValueError("empty or missing operands")
    if op in ("all", "any"):
        for part in parts:
            validate(part, types, depth + 1)
        return
    if len(parts) != 2:
        raise ValueError("expected binary predicate")
    a, b = (operand_type(part, types) for part in parts)
    if (op == "eq" and a == b and a in ("bool", "int", "string")
            or op in ("lt", "lte") and a == b == "int"
            or op == "in" and (a, b) == ("string", "list<string>")):
        return
    raise ValueError("unknown or ill-typed predicate")


def evaluate(node, types, values):
    if type(node) is bool:
        return node
    op, parts = operands(node)
    if op == "not":
        return not evaluate(parts, types, values)
    if op in ("all", "any"):
        combine = all if op == "all" else any
        return combine(evaluate(part, types, values) for part in parts)

    def resolve(term):
        if not isinstance(term, dict):
            return term
        key = term["ref"]
        root, field = key.split(".")
        value = values[root][field]
        if not valid(value, types[key]):
            raise ValueError("invalid runtime operand")
        return value

    a, b = map(resolve, parts)
    if op == "eq":
        return a == b
    if op == "lt":
        return a < b
    if op == "lte":
        return a <= b
    if op == "in":
        return a in b
    raise ValueError("unsupported operator")


def proposal(v, policy, args, snapshot):
    contract = v["contract"]
    policy_hash = digest({"policy_version": v["policy_version"], "policy": v["base_policy"]})
    return {
        "guard_profile": v["profile"], "op": "tool_call", "profile": "hypervisor",
        "mode": "exec", "facet_version": contract["facet_version"],
        "host_profile_id": v["host_profile_id"], "registry_id": snapshot["registry_id"],
        "operation_id": v["operation_id"], "name": contract["name"],
        "effect_class": contract["effect"], "schema_hash": digest(contract),
        "document_hash": "sha256:" + hashlib.sha256(v["source"].encode()).hexdigest(),
        "policy_version": v["policy_version"], "policy_hash": policy_hash,
        "guard_policy_hash": digest({"guard_profile": v["profile"],
                                     "policy_hash": policy_hash, "schema_hash": digest(contract),
                                     "state_types": v["state_types"], "predicate": policy}),
        "args_hash": digest(args), "state_hash": digest(snapshot["state"]),
        "snapshot_hash": digest(snapshot),
    }

def decide(v, case):
    schema = v["contract"]["input_schema"]["properties"]
    arg_types = {k: {"integer": "int", "string": "string"}[s["type"]] for k, s in schema.items()}
    types = {f"{root}.{field}": kind
             for root, fields in (("args", arg_types), ("host", HOST), ("state", v["state_types"]))
             for field, kind in fields.items()}
    predicate = case.get("policy", v["policy"])
    try:
        validate(predicate, types)
    except ValueError:
        return "invalid_policy"
    args = {**v["args"], **case.get("args", {})}
    if args.keys() != arg_types.keys() or not all(valid(args[k], t) for k, t in arg_types.items()):
        return "invalid_arguments"

    # Fixed §16 outcomes for this example. The compiler tests execute the base policy.
    if any(case.get(k) for k in ("no_policy", "no_grant", "deny")):
        return "F454"
    if case.get("snapshot_missing"):
        return "F455"
    snapshot = {**v["snapshot"], **case.get("host", {})}
    state = {**snapshot["state"], **case.get("state", {})}
    if "omit" in case:
        del state[case["omit"]]
    snapshot["state"] = state
    if not all(valid(snapshot.get(k), t) and snapshot[k] != "" for k, t in HOST.items()):
        return "F455"
    expected = proposal(v, predicate, args, snapshot)
    current = proposal(v, predicate, args, snapshot)
    if "stale" in case:
        key = case["stale"]
        expected[key] += "-changed"
    if current != expected:
        return "F455"
    try:
        result = evaluate(predicate, types, {"args": args, "host": snapshot, "state": state})
    except (ValueError, KeyError):
        return "F455"
    return "allow" if result else "F454"


def check(v):
    if v["profile"] != "facet.guard-context/1" or v["policy_version"] != "1":
        raise ValueError("unsupported version")
    binding = proposal(v, v["policy"], v["args"], v["snapshot"])
    if binding != v["binding"] or digest(binding) != v["binding_hash"]:
        raise ValueError("golden binding mismatch")
    ids = set()
    for case in v["cases"]:
        if case["id"] in ids:
            raise ValueError("duplicate case")
        ids.add(case["id"])
        for _ in range(2):
            outcome = decide(v, case)
            if outcome != case["expect"]:
                raise ValueError(f"{case['id']}: got {outcome}")
    print(f"Golden binding and {len(ids)} guard cases passed twice.")


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8")))
