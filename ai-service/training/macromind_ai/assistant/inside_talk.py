from macromind_ai.assistant.inside_words import named
from macromind_ai.inside.show import what_is_inside

SHOWN, ROUND = 6, 5


def _near(grams):
    return max(ROUND, ROUND * round(grams / ROUND)) if grams >= ROUND \
        else round(grams)


def _from(desk, parts, whole):
    found = [p for p in parts if p["protein"] >= max(1, 0.05 * whole)]
    found.sort(key=lambda part: -part["protein"])
    return desk.say.pick("from", whole=round(whole), what="، ".join(
        "%s %d غ" % (p["name"], round(p["protein"])) for p in found[:4])) \
        if found else desk.say.pick("no_protein")


def _one(desk, label):
    value, dish = desk.pantry.values(label), desk.pantry.dishes[label]
    parts = what_is_inside(value, dish, desk.cfg["inside"])
    if len(parts) < 2:
        return desk.say.pick("one_part", name=desk.say.show(label),
                             protein=round(value["protein"]),
                             grams=round(value["grams"]))
    return desk.say.pick(
        "inside", name=desk.say.show(label), grams=round(value["grams"]),
        what="، ".join("%s %d غ" % (p["name"], _near(p["grams"]))
                       for p in parts[:SHOWN])) + " " + _from(
            desk, parts, value["protein"])


def _seen(desk, memory):
    parts = sorted((part.model_dump() for part in memory.pictured.inside),
                   key=lambda part: -part["grams"])
    return desk.reply(memory, desk.say.pick(
        "inside_photo", what="، ".join("%s %d غ" % (
            part["name"], _near(part["grams"])) for part in parts[:SHOWN])),
        _from(desk, parts, memory.pictured.protein))


def inside(desk, memory, slots):
    seen, labels = memory.pictured, named(slots, memory)
    if seen and seen.inside and set(labels) <= set(seen.foods):
        return _seen(desk, memory)
    memory.about, memory.topic = labels, "values"
    return desk.reply(memory, "\n".join(_one(desk, x) for x in labels))
