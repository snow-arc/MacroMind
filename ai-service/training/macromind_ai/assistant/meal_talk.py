from macromind_ai.assistant.memory import Given, photo_fields
from macromind_ai.assistant.say import ask
from macromind_ai.assistant.take import same_food, take_amounts
from macromind_ai.assistant.vague import which_kind

MORE = frozenset("كمان وكمان معه ومعه معها ومعها معهم ومعهم برضو".split())
EVERY = ["food", "people", "size", "pieces", "cups", "oil"]


def go_on(desk, memory, slots, said=""):
    item = desk.plan.next(memory)
    memory.asked, memory.done = item["field"] if item else None, not item
    if item:
        asked = desk.say.pick("ask_food") if memory.asked == "food" \
            else ask(desk.say, item, desk.plan.dish(memory))
        return desk.reply(memory, said, asked,
                          choices=desk.buttons(memory.asked))
    guess = desk.say.pick("guess", **{
        k: round(v) for k, v in desk.plan.guess(memory).items()}) \
        if memory.foods else ""
    return desk.reply(memory, said, guess, desk.say.pick("ready"),
                      ready=True, photo=photo_fields(memory))


def tell(desk, memory, slots):
    lost = slots.get("unknown_foods", [])
    if slots.get("foods") and (memory.asked == "food" or memory.done) \
            and not MORE.intersection(slots["items"]):
        memory.foods, memory.counts, memory.given = [], {}, Given()
        memory.skipped = []
    same = {x: same_food(desk, memory, x) for x in slots.get("foods", [])}
    slots["count_of"] = same.get(slots.get("count_of"))
    memory.foods = [x for x in dict.fromkeys([
        *memory.foods, *same.values()]) if x not in slots.get("avoid", [])][:8]
    memory.about = list(same.values())[:4] or memory.about
    memory.offered = []
    what = ([desk.say.foods(same.values())] if same else []) + take_amounts(
        desk, memory, slots)
    said = [desk.say.pick("noted", memory.turn, what="، ".join(what))
            if what else ""]
    which = which_kind(desk, memory, lost, said[0])
    if which:
        return which
    for key, names in (("unknown", lost), ("drinks", slots.get("drinks"))):
        said += [desk.say.pick(key, what="، ".join(names))] if names else []
    said.append(desk.care(memory, same.values()))
    memory.skipped += ["food"] if lost and not memory.foods else []
    return go_on(desk, memory, slots, " ".join(t for t in said if t))


def skip(desk, memory, slots):
    if memory.asked:
        memory.skipped.append(memory.asked)
    if len(memory.skipped) >= desk.spec["chat"]["most_skips"]:
        memory.skipped = list(EVERY)
    return go_on(desk, memory, slots, desk.say.pick("skipped", memory.turn))


def agree(desk, memory, slots):
    if memory.asked and memory.asked != "food":
        memory.skipped = list(EVERY)
    return go_on(desk, memory, slots)


def correct(desk, memory, slots):
    labels, amounts = slots.get("foods", []), []
    if labels:
        kept = [x for x in memory.foods[1:] if x not in labels]
        old, memory.foods = memory.foods[:1], (labels + kept)[:8]
        memory.counts = {labels[0] if [k] == old else k: v
                         for k, v in memory.counts.items()}
    amounts = take_amounts(desk, memory, slots)
    if not labels and not amounts:
        memory.asked = "food"
        return desk.reply(memory, desk.say.pick("sorry"),
                          choices=desk.buttons("food"))
    what = ([desk.say.foods(labels)] if labels else []) + amounts
    out = go_on(desk, memory, slots, desk.say.pick(
        "changed", what="، ".join(what)))
    return dict(out, change={"label": labels[0]} if labels else None)
