import math

OIL = {"very_small": "low", "small": "low", "normal": "normal",
       "large": "high", "very_large": "high"}
MUCH = frozenset("كتير كثير كتيره كثيره زياده".split())


def closest_size(plates, sizes):
    return min(sizes, key=lambda name: abs(math.log(sizes[name] / plates)))


def in_context(slots, asked, items, sizes):
    out, much = dict(slots), bool(MUCH.intersection(items))
    if asked == "oil" and "oil" not in out:
        size = out.pop("size", "large" if much else None)
        out["oil"] = OIL.get(size)
    if asked == "size" and much:
        out.setdefault("size", "large")
    if asked in ("people", "cups") and "count" in out \
            and not out.get("foods"):
        out.setdefault(asked, out.pop("count"))
    if "plates" in out:
        out["share"] = out.pop("plates")
        out.setdefault("size", closest_size(out["share"], sizes))
    return {key: value for key, value in out.items()
            if value or value == 0 and key == "count"}
