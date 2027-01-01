from macromind_ai.assistant.arabic import forms
from macromind_ai.assistant.known import MACROS

NUTRIENTS = {
    "protein": "بروتين بروتينات بروتينه بروتينها protein",
    "carbs": "كارب كاربوهيدرات كارب نشويات كربوهيدرات carbs carb سكر",
    "fat": "دهون دهن دهنيات fat", "kcal": "سعرات سعره كالوري calories اخف"}
WORDS = {word: key for key, names in NUTRIENTS.items()
         for word in names.split()}


def asked_nutrient(items):
    found = (WORDS[form] for word in items for form in forms(word)
             if form in WORDS)
    return next(found, None)


def _one(desk, label, count, nutrient):
    dish, unit = desk.pantry.dishes[label], None
    share, key = 1.0, "portion"
    if count:
        unit = dish["unit"]
        share = count * (unit["grams"] / dish["portion_g"] if unit else 1)
        key = "count" if unit else "plates"
    value = desk.pantry.values(label, share)
    shown = desk.say.texts["shown"][key].format(
        value=f"{count or 1:g}", unit=unit["ar"] if unit else "",
        grams=round(value["grams"]))
    numbers = {k: round(value[k]) for k in (*MACROS, "kcal")}
    if nutrient in MACROS:
        return desk.say.pick(
            "one_value", name=desk.say.show(label), amount=shown,
            kcal=numbers["kcal"], value=f"{numbers[nutrient]} غ",
            nutrient=desk.say.texts["nutrients"][nutrient])
    return desk.say.pick("values", name=desk.say.show(label), amount=shown,
                         **numbers)


def _meal(desk, memory, nutrient):
    found = {k: round(v) for k, v in desk.plan.guess(memory).items()}
    if nutrient not in MACROS:
        return desk.reply(memory, desk.say.pick("guess", **found))
    return desk.reply(memory, desk.say.pick(
        "meal_value", nutrient=desk.say.texts["nutrients"][nutrient],
        value=found[nutrient], kcal=found["kcal"]))


def values(desk, memory, slots):
    if not slots.get("foods") and not memory.careful and memory.foods \
            and set(memory.about) <= set(memory.foods):
        return _meal(desk, memory, slots["nutrient"])
    labels = slots.get("foods") or memory.about or memory.foods
    if not labels:
        lost = slots.get("unknown_foods")
        said = desk.say.pick("unknown", what="، ".join(lost)) if lost \
            else desk.say.pick("which_food")
        return desk.reply(memory, said)
    counts = dict(slots.get("counts", {}))
    if slots.get("count"):
        counts[slots.get("count_of") or labels[0]] = slots["count"]
    memory.before = [x for x in memory.about if x not in labels]
    memory.about, memory.topic = labels[:4], "values"
    lines = [_one(desk, x, counts.get(x), slots["nutrient"])
             for x in memory.about]
    if len(lines) > 1 and not counts:
        whole = desk.pantry.total(memory.about)
        lines.append(desk.say.pick("sum", kcal=round(whole["kcal"]),
                                   protein=round(whole["protein"])))
    lines.append(desk.care(memory, memory.about))
    return desk.reply(memory, "\n".join(filter(None, lines)),
                      cards=[desk.card([x]) for x in memory.about])


def compare(desk, memory, slots):
    labels = slots.get("foods", [])
    labels += [x for x in memory.about + memory.before if x not in labels]
    if len(labels) < 2:
        memory.about = labels
        return desk.reply(memory, desk.say.pick("which_two"))
    key, memory.topic = slots["nutrient"] or "kcal", "compare"
    memory.about = labels[:2]
    value = {x: desk.pantry.values(x)[key] for x in memory.about}
    low, high = sorted(memory.about, key=value.get)
    gap = round(100 * (1 - value[low] / max(value[high], 1)))
    end = desk.say.pick("less", first=desk.say.show(low), percent=gap) \
        if gap >= 10 else desk.say.pick("same")
    unit = " " + desk.say.texts["amounts"][key]
    return desk.reply(memory, desk.say.pick(
        "compare", first=desk.say.show(low), second=desk.say.show(high),
        a=f"{value[low]:.0f}{unit}", b=f"{value[high]:.0f}{unit}", end=end),
        cards=[desk.card([x]) for x in memory.about])
