def _owner(amount, items, foods):
    place = amount["place"]
    for food in foods:
        if food["place"] <= place < food["end"]:
            return food["label"]
    for step in (1, 2):
        for food in foods:
            if food["place"] == place + step and \
                    not items[place + 1].startswith("و"):
                return food["label"]
    for gap in (0, 1, 2):
        for food in foods:
            if food["end"] == place - gap:
                return food["label"]
    return None


def counted(amounts, items, foods):
    out, counts = {}, {}
    for kind, key in (("pieces", "count"), ("cups", "cups"),
                      ("people", "people"), ("plates", "plates")):
        same = [a for a in amounts if a["kind"] == kind]
        if same:
            out[key] = same[0]["value"]
        if same and kind == "cups":
            out["cups_of"] = _owner(same[0], items, foods)
    pieces = [a for a in amounts if a["kind"] == "pieces"]
    cups = [a for a in amounts if a["kind"] == "cups"]
    rest, first = pieces[1:], None
    if pieces and cups and cups[0]["place"] < pieces[0]["place"] \
            and _owner(pieces[0], items, foods):
        rest = pieces
        del out["count"]
    elif pieces:
        first = _owner(pieces[0], items, foods)
        out["count_of"] = first
    for amount in rest:
        label = _owner(amount, items, foods)
        if label and label != first:
            counts.setdefault(label, amount["value"])
    if counts:
        out["counts"] = counts
    return out


def weighed(amounts, items, foods):
    return {"weights": {_owner(a, items, foods): a["value"]
                        for a in amounts if a["kind"] == "grams"}}


def told_amounts(slots, first):
    counts = dict(slots.get("counts", {}))
    if "count" in slots:
        counts[slots.get("count_of") or first] = slots["count"]
    weights = {k or first: v for k, v in slots.get("weights", {}).items()}
    return weights, counts
