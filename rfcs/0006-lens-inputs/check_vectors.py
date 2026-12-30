"""Check RFC 0006 materialized inputs. Only ASCII strings and keys in this fixture."""
from hashlib import sha256
import json


def key(query, lens="x.test.counted"):
    name = query.strip()
    value = {
        "lens": {"name": lens, "version": "1"},
        "input": "hello",
        "args": [name],
        "named_args": {"tags": [{"name": name}]},
        "host_profile_id": "local.default.v1",
        "facet_version": "2.1.3",
    }
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return sha256(canonical.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    legacy = [
        "021f7b413041cd9941041fe435a3eae1a18753af89c2784267e5f0071c2007f8",
        "afbc9beef7f6d7fd0248db40d716c9ecd3f20f15cc15b78fa825e829a5055d80",
    ]
    if [key(q, "counted") for q in ("alpha", "beta")] != legacy:
        raise AssertionError("historical digests changed")
    alpha = "ce7954ee8997271918e8231b5a7145399e7c1b56732521cd8e2bf64416e81ac8"
    beta = "58b91ea835dc2aec688fe6219b52fdd40c5cef6546f0c2c43350757985780edf"
    cache = {key(" alpha "): "cached alpha"}
    if any(k in cache for k in [*legacy, key("alpha", "x.other.counted")]):
        raise AssertionError("cache hit across registry names")
    if key("alpha") != alpha or cache.get(alpha) != "cached alpha":
        raise AssertionError("equivalent arguments missed the cache")
    if key("beta") != beta or beta in cache or key("$query") in cache:
        raise AssertionError("distinct input or source reference reused an entry")
    print("RFC 0006: 2 historical and 2 qualified digests, equivalent hit, distinct host and value misses")
