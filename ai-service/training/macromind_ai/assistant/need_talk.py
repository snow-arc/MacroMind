from macromind_ai.assistant.needs import (ASKS, FIELDS, daily,
                                          read_needs)


BODY = {"age", "height", "weight"}


def wants_need(memory, slots):
    items = slots["items"]
    told = read_needs(items, memory.asked)
    if memory.asked in FIELDS and (told or not slots.get("foods")
                                   and len(items) <= 3):
        return True
    return len(BODY & set(told)) >= 2 or bool(ASKS.search(" ".join(items)))


def need(desk, memory, slots):
    told = read_needs(slots["items"], memory.asked)
    for field, value in told.items():
        setattr(memory.need, field, value)
    known = memory.need.model_dump(exclude_none=True)
    left = [field for field in FIELDS if field not in known]
    again = memory.asked in left
    memory.asked = left[0] if left else None
    if left and again and not told:
        memory.asked = None
        return desk.reply(memory, desk.say.pick("need_stop"))
    if left:
        first = "" if memory.need_open else desk.say.pick("need_start")
        memory.need_open = True
        return desk.reply(memory, first, desk.say.texts["ask"][left[0]],
                          choices=desk.buttons(left[0]))
    memory.need_open = False
    if known["age"] < 18:
        return desk.reply(memory, desk.say.pick("need_young"))
    return _answer(desk, memory, known)


def _answer(desk, memory, known):
    got = daily(known, desk.say.texts["activity"])
    shown = {key: 10 * round(value / 10) for key, value in got.items()}
    low, high = (1.6, 2.0) if known["move"] in ("medium", "high") \
        else (0.8, 1.2)
    thin = got["bmi"] < 18.5
    text = desk.say.pick("need_thin" if thin else "need_answer", **dict(
        shown, low=round(low * known["weight"]),
        high=round(high * known["weight"])))
    return desk.reply(memory, text, goal_kcal=shown["more" if thin
                                                     else "keep"])
