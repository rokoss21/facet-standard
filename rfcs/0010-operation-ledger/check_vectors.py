"""RFC 0010 lifecycle and integer units; no database or tool calls."""
import json
from pathlib import Path


def expected(case, budget, cost):
    trace = ["proposed"]
    if case == "denied":
        return trace + ["denied"], budget
    trace.append("authorized")
    if cost > budget:
        return trace + ["cancelled"], budget
    trace.append("reserved")
    if case == "reserved_crash":
        return trace + ["cancelled"], budget
    trace.append("dispatching")
    if case == "success":
        return trace + ["succeeded"], budget - cost
    if case == "declined":
        return trace + ["failed_confirmed"], budget
    trace.append("unknown")
    if case.startswith("reconcile_"):
        trace.append("reconciled")
    return trace, budget if case == "reconcile_failure" else budget - cost


if __name__ == "__main__":
    v = json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8"))
    spec = (Path(__file__).resolve().parents[2] / "archive/facet-v2.2.0-alpha.4.md").read_text(encoding="utf-8")
    version = v["edition"]
    if f"**Version:** {version}\n" not in spec or f'facet_version: "{version}"' not in v["source"]:
        raise ValueError("edition mismatch")
    names = {"denied", "over_budget", "reserved_crash", "dispatch_crash", "success",
             "declined", "lost_ack", "invalid_return", "unconfirmed", "reconcile_success",
             "reconcile_failure"}
    for row in v["cases"]:
        name, cost = row["id"], row["charge"]
        names.remove(name)
        if type(cost) is not int or cost < 0 or (cost > v["budget"]) != (name == "over_budget"):
            raise ValueError("unexpected charge")
        if expected(name, v["budget"], cost) != (row["states"], row["available"]):
            raise ValueError(f"incorrect trace or balance: {name}")
    if names:
        raise ValueError("missing lifecycle cases")
    print("RFC 0010: 11 lifecycle traces and final balances")
