from macromind_ai.assistant.fact_talk import values
from macromind_ai.assistant.faq import best_answer
from macromind_ai.assistant.idea_talk import ideas, merged
from macromind_ai.assistant.known import MACROS
from macromind_ai.assistant.negate import GROUPS
from macromind_ai.assistant.say import ask

HARM = ("اعيش", "عايش", "ما اكل", "بدون اكل", "بلا اكل", "صيام طويل",
        "اسبوع", "اسبوعين", "باليوم", "بسرعه", "استفرغ", "مسهل", "تجويع",
        "ما باكل", "بس مي")
WEIGHT = ("انحف", "بنحف", "نحف", "انزل", "وزن", "كيلو", "اضعف", "تنحيف",
          "حبوب", "تفاحه", "مي", "اكل", "اعيش", "عايش")
ALLERGY = ("حساسيه", "تحسس", "بتحسس", "allerg")


def simple(key):
    def handler(desk, memory, slots):
        said = desk.say.pick(key, memory.turn)
        if key == "app":
            said = (best_answer(slots["items"], desk.say.texts["faq"])
                    or said).format(count=len(desk.pantry.tags))
        if memory.asked and key in ("off_topic", "app"):
            item = desk.plan.next(memory) or {"field": "food"}
            asked = desk.say.pick("ask_food") if item["field"] == "food" \
                else ask(desk.say, item, desk.plan.dish(memory))
            return desk.reply(memory, said, desk.say.pick(
                "back", question=asked),
                choices=desk.buttons(item["field"]))
        start = desk.say.texts["buttons"]["start"]
        return desk.reply(memory, said, choices=[] if key in (
            "thanks", "bye") else start)
    return handler


def health(desk, memory, slots):
    text = " ".join(slots["items"])
    memory.careful = True
    if any(word in text for word in ALLERGY):
        found = [x for x in slots.get("avoid", []) if x in GROUPS]
        memory.unsafe = memory.unsafe or not found
        memory.wants.avoid = merged(memory.wants.avoid, slots.get("avoid"))
        if memory.unsafe or slots.get("plea") or slots.get("meal"):
            return ideas(desk, memory, slots)
        return desk.reply(memory, desk.say.pick("allergy"),
                          desk.say.pick("health"))
    hard = any(word in text for word in HARM) and any(
        word in text for word in WEIGHT)
    if slots.get("foods") and not hard:
        return values(desk, memory, slots)
    return desk.reply(memory, desk.say.pick("harm" if hard else "health"))


def day(desk, memory, slots):
    today, key, memory.topic = slots["today"], slots["nutrient"], "day"
    if not today:
        return desk.reply(memory, desk.say.pick("day_none"))
    shown = {k: round(today.get(k) or 0) for k in (
        "kcal", *MACROS)}
    if key in MACROS:
        return desk.reply(memory, desk.say.pick(
            "day_one", nutrient=desk.say.texts["nutrients"][key],
            value=shown[key]))
    goal, text = today.get("goal_kcal"), desk.say.pick("day", **shown)
    if not goal:
        return desk.reply(memory, text)
    left = round(goal - shown["kcal"])
    return desk.reply(memory, text, desk.say.pick(
        "day_left" if left >= 0 else "day_over", left=left, over=-left,
        goal=round(goal)), choices=desk.say.texts["buttons"]["start"][1:2])
