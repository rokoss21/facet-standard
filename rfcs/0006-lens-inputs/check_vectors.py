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


def media_keys(kind, limit, digit="a", profile="local.default.v1"):
    image = kind == "image"
    fmt, arg, field = ("jpeg", "picture", "max_dim") if image else ("wav", "recording", "max_duration")
    asset = {
        "kind": kind, "format": fmt,
        "digest": {"algo": "sha256", "value": digit * 64},
        "shape": {"width": 64, "height": 48} if image else {"duration": 64},
    }
    call = {
        "lens": {"name": "x.fct.llm_call", "version": "1"},
        "input": "hello", "args": ["fixture"], "named_args": {arg: asset},
        "host_profile_id": profile, "facet_version": "2.2.0-alpha.11",
    }

    def digest():
        return sha256(json.dumps(call, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    event = digest()
    call["named_args"]["x.fct.media/1"] = {
        "/named_args/" + arg: [{"kind": kind, "format": fmt, field: limit}]
    }
    return event, digest()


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
    vectors = {
        "image": ("0518b83f8ec2edec82bcd1d62e8e05bbfe9dcea9f64fa00fcc0e09f394832df1",
                  "b377947277764ecaf7dd4b2cab317fac3f735e690f6ef08cd0e876a67017936c"),
        "audio": ("fe75e72c3da2fed5dfc7089015f998f7f0a6a80918fa615292215afde8884d8e",
                  "4db725711df9aa38b5ecc0920c62985581046ec01c2905021f4ce8b6851eb91a"),
    }
    for kind, (event, cache_key) in vectors.items():
        if media_keys(kind, 128) != (event, cache_key):
            raise AssertionError(f"{kind}: F.3 or Appendix C fixture changed")
        other_event, other_key = media_keys(kind, 256)
        if event != other_event or cache_key in (event, other_key):
            raise AssertionError("constraint isolation must not rewrite the event")
        for changed in ({"digit": "b"}, {"profile": "local.default.v2"}):
            other_event, other_key = media_keys(kind, 128, **changed)
            if event == other_event or cache_key == other_key:
                raise AssertionError("digest and profile bind both identities")
    print("RFC 0006: JPEG and WAV host fixtures, separate F.3 input and Appendix C cache keys")
