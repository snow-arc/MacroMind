from macromind_ai.assistant.kinds import topped_with
from macromind_ai.assistant.take import LOOSE, STARCH, same_food
from macromind_ai.assistant.topic import AMOUNTS

THIS = frozenset("هاي هاد هادا هاذا هذا هذه هذي هيه هي هو".split())


def gives_amount(memory, slots):
    return bool(memory.pictured and not slots.get("asks")
                and any(slots.get(key) is not None for key in AMOUNTS))


def points_at(memory, slots):
    seen = memory.pictured
    return bool(seen and seen.foods and slots.get("foods")
                and slots["items"][0] in THIS
                and not set(slots["foods"]) & set(seen.foods))


def named_foods(desk, memory, slots):
    said = slots.get("foods", []) + topped_with(desk, slots)
    near = [*memory.foods, *(x for x in said if x in LOOSE or x not in STARCH)]
    same = {x: same_food(desk, memory.foods if x in STARCH else near, x)
            for x in said}
    seen = memory.pictured
    extra = [x for x in same.values() if seen and x not in seen.foods]
    for owner, amount in (("count_of", "count"), ("cups_of", "cups")):
        if same.get(slots.get(owner)) in extra:
            slots.update({owner: None, amount: None})
    same = {k: v for k, v in same.items() if v not in extra}
    slots["count_of"] = same.get(slots.get("count_of"))
    slots["weights"] = {same.get(k): v for k, v in slots.get(
        "weights", {}).items() if k is None or k in same}
    memory.foods = [x for x in dict.fromkeys([
        *memory.foods, *same.values()]) if x not in slots.get("avoid", [])][:8]
    here = list(dict.fromkeys(same.values()))
    memory.about = here[:4] or memory.about
    return here, extra


def remove(desk, memory, slots):
    gone = slots["gone"]
    memory.foods = [x for x in memory.foods if x not in gone]
    return dict(desk.reply(memory, desk.say.pick(
        "removed", what=desk.say.foods(gone))), gone=gone)


def beside(desk, labels):
    if not labels:
        return ""
    kcal = desk.pantry.total(labels, 1.0)["kcal"]
    return desk.say.pick("beside", what=desk.say.foods(labels),
                         kcal=round(kcal))
