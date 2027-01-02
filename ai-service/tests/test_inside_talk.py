from talker import helper, report, said

ASKED = (
    ("شو فيه المنسف؟", "ask_inside", ("أرز", "لحم", "البروتين")),
    ("من وين البروتين بالمقلوبة؟", "ask_inside", ("دجاج", "البروتين")),
    ("شو مكونات الفتوش؟", "ask_inside", ("خضار", "خبز")),
    ("من شو معمولة الكنافة؟", "ask_inside", ("كنافة", "سكر")),
    ("وين البروتين بالأناناس؟", "ask_inside", ("مكوّن واحد",)),
    ("شو في عشا خفيف؟", "ask_suggestion", ()),
    ("ليش البروتين عالي بالمنسف؟", "ask_inside", ("لحم",)),
    ("كم غرام لحم بالمنسف؟", "ask_part", ("لحم", "منسف", "192")),
    ("كم رز بالمقلوبة؟", "ask_part", ("أرز", "مقلوبة")),
    ("كم دجاج بالفتوش؟", "ask_part", ("ما فيها دجاج",)),
    ("كم بروتين بصحن فتوش مع دجاج؟", "ask_values", ("فتوش", "دجاج")),
    ("كبسة بدون لحم كم سعرة؟", "ask_values", ("بدون دجاج", "328 غ")),
    ("كم بروتين بالمنسف بدون لحم؟", "ask_values", ("بدون لحمة", "358 غ")))
TOLD = (
    ("أكلت صحن معكرونة بالدجاج", ["pasta_tomato_sauce", "chicken_pieces"]),
    ("أكلت سلطة بالتونا", ["green_salad", "canned_tuna"]),
    ("أكلت مقلوبة بالدجاج", ["maqluba"]),
    ("أكلت مقلوبة وقطعتين دجاج", ["maqluba"]),
    ("أكلت منسف مع 3 قطع لحم", ["mansaf"]),
    ("أكلت رز وقطعتين دجاج", ["أرز", "chicken_pieces"]))


def asked(assistant):
    for text, intent, words in ASKED:
        got = said(assistant, text)
        if got["intent"] != intent or any(w not in got["text"]
                                          for w in words):
            yield "%s -> %s %s" % (text, got["intent"], got["text"])


def told(assistant):
    for text, foods in TOLD:
        got = said(assistant, text)
        if got["state"]["foods"] != foods:
            yield "%s -> %s" % (text, got["state"]["foods"])
    for texts in (("أكلت مقلوبة", "لا ما كان فيها دجاج"),
                  ("أكلت مقلوبة بدون دجاج",)):
        if said(assistant, *texts)["state"]["counts"] != {"maqluba": 0.0}:
            yield "without chicken: %s" % (texts,)
    got = said(assistant, "شو فيها الكبسة؟", "وبدون لحم؟")
    if "بدون دجاج" not in got["text"]:
        yield "kabsa without meat: %s" % got["text"]
    got = said(assistant, "أكلت مقلوبة وقطعتين دجاج")
    if got["state"]["counts"] != {"maqluba": 2.0}:
        yield "two pieces -> %s" % got["state"]["counts"]


def pictured(assistant):
    photo = {"foods": ["maqluba"], "kcal": 400, "protein": 9, "carbs": 70,
             "fat": 12, "guess": None, "inside": [
                 {"part": "grain", "name": "أرز", "grams": 260,
                  "protein": 7},
                 {"part": "vegetables", "name": "خضار", "grams": 130,
                  "protein": 2}]}
    for text in ("شو جواتها؟", "من وين البروتين؟", "شو فيها المقلوبة؟",
                 "ليش البروتين قليل؟"):
        got = assistant.reply(text, None, None, photo)
        if "دجاج" in got["text"] or "أرز 260 غ" not in got["text"]:
            yield "%s -> %s" % (text, got["text"])
    for text, word in (("وين الدجاج بالصورة؟", "ما شفت دجاج"),
                       ("كم رز فيها؟", "260 غ أرز")):
        got = assistant.reply(text, None, None, photo)
        if word not in got["text"]:
            yield "%s -> %s" % (text, got["text"])


if __name__ == "__main__":
    talker = helper()
    report("inside", 29, [*asked(talker), *told(talker), *pictured(talker)])
