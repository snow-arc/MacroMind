from macromind_ai.assistant.arabic import forms
from macromind_ai.assistant.known import MACROS
from macromind_ai.nutrition.answers import adjust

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


def _amount(desk, label, count, share):
    dish, pantry = desk.pantry.dishes[label], desk.pantry
    if count is not None and dish["unit"]:
        share = count * dish["unit"]["grams"] / dish["portion_g"]
        return "count", count, pantry.values(label, share)
    if count is not None and dish["protein"]:
        value, _ = adjust(pantry.values(label), dish, {"pieces": count},
                          desk.plan.spec)
        return "meat", count, value
    if share or count:
        return "plates", share or count, pantry.values(label, share or count)
    return "portion", 1, pantry.values(label)


def _one(desk, label, amount, nutrient):
    key, count, value = amount
    unit = desk.pantry.dishes[label]["unit"]
    shown = desk.say.texts["shown"][key].format(
        value=f"{count:g}", unit=unit["ar"] if unit else "",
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
    seen = memory.pictured
    found = {k: round(v) for k, v in (seen.model_dump(exclude={
        "foods"}) if seen else desk.plan.guess(memory)).items()}
    if nutrient not in MACROS:
        return desk.reply(memory, desk.say.pick(
            "seen" if seen else "guess", **found))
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
    if "count" in slots:
        counts[slots.get("count_of") or labels[0]] = slots["count"]
    memory.before = [x for x in memory.about if x not in labels]
    memory.about, memory.topic = labels[:4], "values"
    share = slots.get("share")
    lines = [_one(desk, x, _amount(desk, x, counts.get(x), None if k
                                   else share), slots["nutrient"])
             for k, x in enumerate(memory.about)]
    if len(lines) > 1 and not counts and not share:
        whole = desk.pantry.total(memory.about)
        lines.append(desk.say.pick("sum", kcal=round(whole["kcal"]),
                                   protein=round(whole["protein"])))
    lines.append(desk.care(memory, memory.about))
    return desk.reply(memory, "\n".join(filter(None, lines)),
                      cards=[desk.card([x]) for x in memory.about])
