from macromind_ai.assistant.memory import Given, Offer
from macromind_ai.assistant.suggest import suggest

CLASH = {"light": "filling", "filling": "light", "quick": "cook",
         "cook": "quick", "sweet": "protein"}
ORDER = {"اول": 0, "ثاني": 1, "تاني": 1, "ثالث": 2, "تالت": 2, "اخير": -1}


def chosen(items, count):
    for word in items:
        bare = word.removeprefix("ال").removesuffix("ه")
        if (bare != word or len(items) == 1) and bare in ORDER \
                and ORDER[bare] < count:
            return ORDER[bare]
    return None


def remember(memory, slots):
    wants = memory.wants
    wants.avoid = list(dict.fromkeys([
        *wants.avoid, *slots.get("avoid", []), *slots.get("denied", [])]))
    wants.vegetarian = wants.vegetarian or bool(slots.get("vegetarian"))
    wants.include = slots.get("include", []) + slots.get("foods", []) or (
        [] if slots.get("wish") or slots.get("meal") else wants.include)
    wants.meal = slots.get("meal") or wants.meal
    wants.most_kcal = slots.get("most_kcal") or wants.most_kcal
    wish = slots.get("wish", [])
    against = {CLASH[w] for w in wish if w in CLASH}
    wants.wish = (wish + [w for w in wants.wish if w not in wish
                          and w not in against])[:3]
    if "cook" in wish and not slots.get("meal"):
        wants.meal = "lunch"


def ideas(desk, memory, slots):
    remember(memory, slots)
    wants, left = memory.wants.model_dump(), slots.get("left")
    wants["seen"] = memory.seen[-desk.spec["suggest"]["forget"]:]
    if left and left >= 100:
        wants["most_kcal"] = min(left, wants["most_kcal"] or left)
    found = suggest(desk.pantry, wants, desk.spec["suggest"], memory.turn)
    if not found:
        memory.seen, memory.offered = [], []
        return desk.reply(memory, desk.say.pick("no_idea"),
                          choices=desk.say.texts["buttons"]["start"][:2])
    memory.asked = None
    memory.offered = [Offer(foods=idea["foods"], share=idea["share"])
                      for idea in found]
    memory.seen = (memory.seen + [x for idea in found
                                  for x in idea["foods"][:1]])[-200:]
    care = desk.say.pick("allergy") if memory.wants.avoid \
        and memory.careful else ""
    return desk.reply(memory, desk.say.pick("suggest", memory.turn), care,
                      choices=desk.say.texts["buttons"]["after"],
                      cards=[desk.card(i["foods"], i["share"], i["note"])
                             for i in found])


def choose(desk, memory, slots):
    offer = memory.offered[slots["place"] or 0]
    labels = offer.foods
    memory.foods, memory.about = list(labels), list(labels)
    memory.counts, memory.offered, memory.seen = {}, [], []
    memory.given, memory.done = Given(), True
    card = desk.card(labels, offer.share)
    return desk.reply(memory, desk.say.pick(
        "chosen", what=desk.say.foods(labels), kcal=round(card["kcal"]),
        protein=round(card["protein"])), cards=[card])
