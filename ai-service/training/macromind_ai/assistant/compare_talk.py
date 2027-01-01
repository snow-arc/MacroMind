from macromind_ai.assistant.vague import usual_kind


def compare(desk, memory, slots):
    labels = slots.get("foods", []) + usual_kind(
        desk, slots.get("unknown_foods", []))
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
