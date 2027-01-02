from macromind_ai.assistant.fit import closest_size
from macromind_ai.assistant.link import told_amounts
from macromind_ai.nutrition.answers import adjust


def plates_said(slots, sizes):
    share, size = slots.get("share"), slots.get("size")
    if size is None:
        return share
    if share is None:
        return sizes[size]
    near = closest_size(share, sizes)
    return share if near == size else share * sizes[size]


def cup_of(desk, label):
    spec, dish = desk.cfg["answers"], desk.pantry.dishes[label]
    cups = {k: v for k, v in spec["cups"].items() if k != "other"}
    if dish["starch"]:
        return spec["starches"][dish["starch"]]["cup_g"]
    return next((int(grams) for grams, names in cups.items()
                 if label in names), spec["cups"]["other"])


def said_of(desk, slots, labels):
    weights, counts = told_amounts(slots, labels[0])
    cups, owner = slots.get("cups"), slots.get("cups_of") or labels[0]
    if cups and owner in desk.pantry.dishes:
        unit = desk.pantry.dishes[owner]["unit"]
        if unit and unit["en"] == "cup":
            counts.setdefault(owner, cups)
        else:
            weights.setdefault(owner, cups * cup_of(desk, owner))
    return weights, counts


def amount_of(desk, label, said, share):
    dish, pantry = desk.pantry.dishes[label], desk.pantry
    grams, count = said
    if grams:
        return "grams", grams, pantry.values(label, grams
                                             / dish["portion_g"])
    if count is not None and dish["unit"]:
        share = count * dish["unit"]["grams"] / dish["portion_g"]
        return "count", count, pantry.values(label, share)
    if count is not None and dish["protein"]:
        value, _ = adjust(pantry.values(label), dish, {"pieces": count},
                          desk.plan.spec)
        return "meat" if count else "none", count, value
    if share or count:
        return "plates", share or count, pantry.values(label, share or count)
    return "portion", 1, pantry.values(label)
