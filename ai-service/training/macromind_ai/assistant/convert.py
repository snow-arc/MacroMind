from macromind_ai.assistant.numbers import part
from macromind_ai.assistant.units import NUTRIENTS

SPOON, SMALL, BIRD = 15, 5, 600
BIRDS = frozenset("دجاجه جاجه فروجه فروج".split())


def in_grams(amounts, items):
    out = []
    for one in amounts:
        after = items[one["place"] + 1:one["place"] + 2]
        if one["kind"] in ("kilos", "spoons"):
            each = 1000 if one["kind"] == "kilos" else SMALL if \
                after == ["صغيره"] else SPOON
            one = dict(one, kind="grams", value=each * one["value"])
        if one["kind"] != "grams" or not NUTRIENTS.intersection(after):
            out.append(one)
    return out


def birds(items, claimed):
    found = []
    for place, word in enumerate(items):
        names = (word, word[1:], word[2:])
        if not BIRDS.intersection(names) or place in claimed:
            continue
        share = part(items[place - 1]) if place else None
        whole = items[place + 1:place + 2] in (["كامله"], ["كامل"])
        if share or whole:
            found.append({"kind": "grams", "value": BIRD * (share or 1),
                          "place": place})
    return found
