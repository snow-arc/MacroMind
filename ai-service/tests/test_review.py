from talker import helper, report

from macromind_ai.nutrition.named import read_named, share_answers

AVOIDED = (("عندي حساسية من السمسم اقترحلي فطور", "sesame"),
           ("انا allergic للمكسرات اقترحلي اكلة", "nuts"),
           ("ما بقدر اكل السمسم، شو أفطر؟", "sesame"),
           ("عندي حساسية روبيان شو آكل", "fish"))


def said(assistant, *texts, today=None):
    state = None
    for text in texts:
        got = assistant.reply(text, state, today)
        state = got["state"]
    return got


def allergies(assistant):
    for text, group in AVOIDED:
        got = said(assistant, text)
        foods = [f["label"] for c in got["cards"] for f in c["foods"]]
        if group not in got["state"]["wants"]["avoid"] or any(
                group in assistant.desk.pantry.tags[x]["groups"]
                for x in foods):
            yield "%s: %s %s" % (text, got["state"]["wants"], foods)
    if said(assistant, "عندي حساسية من الفراولة، شو آكل؟",
            "طيب اقترح غدا")["cards"]:
        yield "ideas for an allergy it has no list for"
    if said(assistant, "بدي انزل وزني بدون اكل")["intent"] != "health":
        yield "no warning for not eating"


def talks(assistant):
    got = said(assistant, "مقلوبة لـ4")
    if got.get("change") or got["state"]["given"]["people"] != 4:
        yield "a new food is not a correction: %s" % got.get("change")
    got = said(assistant, "أكلت كبسة", "لا، هاي مندي")
    if got.get("change") != {"old": "kabsa", "label": "mandi"}:
        yield "change %s" % got.get("change")
    state = said(assistant, "مقلوبة لشخصين", "كاستين رز")["state"]
    if state["foods"] != ["maqluba"] or state["given"]["cups"] != 2:
        yield "rice of the dish became a second food: %s" % state
    if said(assistant, *["أكلت برياني"] * 9)["state"]["turn"] != 9:
        yield "repeating a food breaks the talk"
    state = said(assistant, "0 حبة فلافل")["state"]
    if state["counts"] != {"falafel": 0}:
        yield "zero pieces %s" % state["counts"]
    full = said(assistant, "شو آكل؟", today={"kcal": 1980,
                                             "goal_kcal": 2000})
    if any(card["kcal"] > 160 for card in full["cards"]):
        yield "big meal with the goal reached"


def values(assistant):
    whole = said(assistant, "كم سعرة بالمنسف؟")["text"]
    half = said(assistant, "كم سعرة بنص صحن منسف؟")["text"]
    meat = said(assistant, "كم سعرة ب 3 قطع مقلوبة؟")["text"]
    if whole == half or "1350" in meat:
        yield "%s / %s / %s" % (whole, half, meat)


def shared():
    foods = [{"label": "green_salad"}, {"label": "hummus"}]
    share_answers(foods, read_named("maqluba,green_salad", {
        "maqluba", "green_salad"}, 20), {"cups": 3})
    if foods[0]["answers"] or foods[1]["answers"]:
        yield "answers of a missing food moved to another one"


if __name__ == "__main__":
    talker = helper()
    report("review", 16, [*allergies(talker), *talks(talker),
                          *values(talker), *shared()])
