from macromind_ai.assistant.beside import beside, named_foods
from macromind_ai.assistant.changes import wrong_food
from macromind_ai.assistant.kinds import still_lost
from macromind_ai.assistant.memory import new_meal, photo_fields
from macromind_ai.assistant.say import ask
from macromind_ai.assistant.take import take_amounts
from macromind_ai.assistant.vague import which_kind

MORE = frozenset("كمان وكمان معه ومعه معها ومعها معهم ومعهم برضو".split())
EVERY = ["food", "people", "size", "pieces", "cups", "oil"]


def go_on(desk, memory, slots, said=""):
    item = None if memory.pictured else desk.plan.next(memory)
    memory.asked, memory.done = item["field"] if item else None, not item
    if item:
        asked = desk.say.pick("ask_food") if memory.asked == "food" \
            else ask(desk.say, item, desk.plan.dish(memory))
        return desk.reply(memory, said, asked,
                          choices=desk.buttons(memory.asked))
    if memory.pictured:
        return desk.reply(memory, said or desk.say.pick("fine"))
    guess = desk.say.pick("guess", **{
        k: round(v) for k, v in desk.plan.guess(memory).items()}) \
        if memory.foods else ""
    return desk.reply(memory, said, guess, desk.say.pick("ready"),
                      ready=True, photo=photo_fields(memory))


def tell(desk, memory, slots):
    lost = slots.get("unknown_foods", [])
    if slots.get("foods") and (memory.asked == "food" or memory.done) \
            and not memory.pictured and not MORE.intersection(slots["items"]):
        new_meal(memory)
    memory.meal = slots.get("meal") or memory.meal
    here, extra = named_foods(desk, memory, slots)
    memory.offered = []
    what = ([desk.say.foods(here)] if here else []) + take_amounts(
        desk, memory, slots)
    said = [desk.say.pick("changed" if memory.pictured else "noted",
                          memory.turn, what="، ".join(what))
            if what else "", beside(desk, extra)]
    lost = [] if memory.pictured and what else still_lost(
        desk, memory, lost)
    which = which_kind(desk, memory, lost, said[0])
    if which:
        return which
    for key, names in (("unknown", lost), ("drinks", slots.get("drinks"))):
        said += [desk.say.pick(key, what="، ".join(names))] if names else []
    said.append(desk.care(memory, here + extra))
    if lost and not memory.foods and "food" not in memory.skipped:
        memory.skipped.append("food")
    return go_on(desk, memory, slots, " ".join(t for t in said if t))


def skip(desk, memory, slots):
    if memory.asked and memory.asked not in memory.skipped:
        memory.skipped.append(memory.asked)
    if len(memory.skipped) >= desk.spec["chat"]["most_skips"]:
        memory.skipped = list(EVERY)
    return go_on(desk, memory, slots, desk.say.pick("skipped", memory.turn))


def agree(desk, memory, slots):
    seen = memory.pictured
    if seen and seen.guess and not memory.given.people:
        memory.given.people = seen.guess
        return desk.reply(memory, desk.say.pick(
            "changed", what=desk.say.answer("people", seen.guess)))
    if memory.asked and memory.asked != "food":
        memory.skipped = list(EVERY)
    return go_on(desk, memory, slots)


def correct(desk, memory, slots):
    old, labels = wrong_food(memory, slots)
    if not old:
        return tell(desk, memory, slots)
    if labels:
        place = memory.foods.index(old[0])
        kept = [x for x in memory.foods if x != old[0] and x not in labels]
        memory.foods = (kept[:place] + labels + kept[place:])[:8]
        memory.counts = {labels[0] if k == old[0] else k: v
                         for k, v in memory.counts.items()}
    amounts = take_amounts(desk, memory, slots)
    if not labels and not amounts:
        memory.asked, memory.about = "food", old[:1]
        return desk.reply(memory, desk.say.pick("sorry"),
                          choices=desk.buttons("food"))
    what = ([desk.say.foods(labels)] if labels else []) + amounts
    out = go_on(desk, memory, slots, desk.say.pick(
        "changed", what="، ".join(what)))
    moved = labels and labels[0] != old[0]
    return dict(out, renamed=(old[0], labels[0]) if moved else None)
