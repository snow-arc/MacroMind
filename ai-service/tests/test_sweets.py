from talker import helper, report, said

ASKED = ("بدي حلو خفيف", "نفسي بإشي حلو", "اقترح حلويات",
         "بدي حلو قليل السعرات بعد الغدا")
SWEET = {"sugar", "fruit"}


def wrong(assistant):
    tags = assistant.desk.pantry.tags
    for text in ASKED:
        cards = said(assistant, text)["cards"]
        first = [card["foods"][0]["label"] for card in cards]
        if len(first) != 3 or not all(SWEET & set(
                tags[label]["groups"]) for label in first):
            yield "%s: %s" % (text, first)
    first = said(assistant, "شو أفطر؟")["cards"][0]["foods"][0]["label"]
    if "sugar" in tags[first]["groups"]:
        yield "a sweet for breakfast: %s" % first
    text = said(assistant, "كم سعرة بالبيضة؟")["text"]
    if "50 غ" not in text:
        yield "one egg: " + text


if __name__ == "__main__":
    report("sweets", len(ASKED) + 2, list(wrong(helper())))
