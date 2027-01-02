from macromind_ai.assistant.amounts import read_amounts
from macromind_ai.assistant.arabic import tokens
from macromind_ai.assistant.foods import find_foods
from macromind_ai.assistant.loaves import filled_loaves
from macromind_ai.assistant.link import counted, weighed
from macromind_ai.assistant.manner import size_and_oil
from macromind_ai.assistant.meals import read_meals
from macromind_ai.assistant.negate import group_of, negations
from macromind_ai.assistant.people import read_people
from macromind_ai.assistant.redo import latest
from macromind_ai.assistant.unknown import amount_only, drinks, settle
from macromind_ai.assistant.wishes import (asking, manner_of, read_limit,
                                           read_wishes, vegetarian)


def _avoided(items, foods, places):
    labels = {f["place"]: f["label"] for f in foods}
    found = [group_of(items[k]) or labels.get(k) for k in sorted(places)]
    return list(dict.fromkeys(name for name in found if name))


def _amounts(items, foods, denied):
    people, claimed = read_people(items)
    found = read_amounts(items, foods, claimed) + people
    found = [a for a in found if a["place"] not in denied]
    out = []
    for kind in ("pieces", "cups", "people", "plates", "grams"):
        out += latest([a for a in found if a["kind"] == kind], items)
    return sorted(out, key=lambda a: a["place"])


def _manner(items, meals):
    text = " ".join(items)
    meal = meals[-1]["meal"] if meals else None
    wanted = asking(text, meal)
    size, oil = size_and_oil(text)
    return {"size": size, "oil": oil, "meal": meal,
            "wish": read_wishes(text) if wanted else [],
            "most_kcal": read_limit(items, wanted),
            "vegetarian": vegetarian(text), **manner_of(text)}


def read_slots(text, index):
    raw, items = tokens(text)
    foods, unknown = settle(items, raw, filled_loaves(
        items, find_foods(items, index)))
    avoid, denied = negations(items, foods)
    kept = latest([f for f in foods if f["place"] not in denied], items)
    meals = [m for m in read_meals(items) if m["place"] not in denied]
    out = _manner(items, latest(meals, items))
    amounts = _amounts(items, foods, denied)
    out.update(counted(amounts, items, kept), **weighed(
        amounts, items, kept))
    out["avoid"] = _avoided(items, foods, avoid)
    said = [] if amount_only(items) else [f["label"] for f in kept]
    out["foods"] = [name for name in dict.fromkeys(said)
                    if name not in out["avoid"]]
    out["include"] = list(dict.fromkeys(
        g for g in map(group_of, items) if g and not denied))
    out["drinks"] = drinks(items, raw, foods)
    out["denied"] = [f["label"] for f in foods
                     if f["place"] in denied - avoid]
    out["unknown_foods"] = [w for k, w in unknown.items() if k not in denied]
    return {key: value for key, value in out.items()
            if value or value == 0 and key == "count"}
