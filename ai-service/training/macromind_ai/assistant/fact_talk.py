from macromind_ai.assistant.arabic import forms
from macromind_ai.assistant.kinds import left_out, topped_with
from macromind_ai.assistant.known import MACROS
from macromind_ai.assistant.portion import (amount_of, plates_said,
                                            said_of)
from macromind_ai.assistant.vague import usual_kind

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


def _one(desk, label, amount, nutrient):
    key, count, value = amount
    dish = desk.pantry.dishes[label]
    unit = desk.say.texts["without"][dish["protein"]] if key == "none" \
        else dish["unit"]["ar"] if dish["unit"] else ""
    shown = desk.say.texts["shown"][key].format(
        value=f"{count:g}", unit=unit, grams=round(value["grams"]))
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
    found = {k: round(v) for k, v in (
        seen.model_dump(exclude={"foods", "guess", "inside"}) if seen
        else desk.plan.guess(memory)).items()}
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
    lost = slots.get("unknown_foods", [])
    labels = slots.get("foods", []) + topped_with(desk, slots, "مع") \
        or usual_kind(desk, lost) or memory.about or memory.foods
    if not labels:
        said = desk.say.pick("unknown", what="، ".join(lost)) if lost \
            else desk.say.pick("which_food")
        return desk.reply(memory, said)
    return _told(desk, memory, labels[:4], slots)


def _told(desk, memory, labels, slots):
    weights, counts = said_of(desk, slots, labels)
    counts.update({x: 0 for x in labels if left_out(
        desk.pantry.dishes[x]["protein"], slots.get("avoid", []))})
    memory.before = [x for x in memory.about if x not in labels]
    memory.about, memory.topic = labels, "values"
    share = plates_said(slots, desk.cfg["answers"]["sizes"])
    amounts = {x: amount_of(desk, x, (weights.get(x), counts.get(x)),
                            None if k else share)
               for k, x in enumerate(labels)}
    lines = [_one(desk, x, amounts[x], slots["nutrient"]) for x in labels]
    if len(lines) > 1 and not (counts or weights or share):
        whole = desk.pantry.total(labels)
        lines.append(desk.say.pick("sum", kcal=round(whole["kcal"]),
                                   protein=round(whole["protein"])))
    lines.append(desk.care(memory, labels))
    return desk.reply(memory, "\n".join(filter(None, lines)),
                      cards=[desk.card([x], amounts[x][2]["grams"]
                             / desk.pantry.dishes[x]["portion_g"],
                             value=amounts[x][2]) for x in labels])
