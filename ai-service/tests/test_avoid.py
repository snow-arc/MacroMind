from talker import helper, report

WORDS = {"meat": ("لحمة", "اللحمة", "لحم"), "chicken": ("دجاج", "الدجاج"),
         "fish": ("سمك", "السمك"), "eggs": ("بيض", "البيض"),
         "dairy": ("حليب", "ألبان", "اللاكتوز"), "nuts": ("مكسرات",),
         "gluten": ("قمح", "الجلوتين")}
SAID = ("شو أتعشى بدون {}", "بدي غدا وبدون {}", "اقترحلي أكلة ما فيها {}",
        "عشا خفيف ومن غير {}", "بدي إشي بلا {}", "ما بحب {} شو آكل؟",
        "شو أفطر؟ ما باكل {}", "جوعان بس ما بدي {}",
        "اقترح غدا، عندي حساسية {}", "عندي حساسية من {}، شو آكل؟")
MORE = ("غيرهم", "إشي أخف", "فيه بروتين أكتر", "للغدا")


def shown(desk, got):
    for card in got["cards"]:
        for food in card["foods"]:
            yield food["name"], desk.pantry.tags[food["label"]]["groups"]


def wrong(assistant):
    for group, words in WORDS.items():
        for word in words:
            for text in SAID:
                said, state = text.format(word), None
                for turn in (said, *MORE):
                    got = assistant.reply(turn, state)
                    state = got["state"]
                    bad = [name for name, groups in shown(
                        assistant.desk, got) if group in groups]
                    if bad or group not in state["wants"]["avoid"]:
                        yield "%s / %s: %s %s" % (
                            said, turn, bad, state["wants"]["avoid"])


if __name__ == "__main__":
    count = sum(map(len, WORDS.values())) * len(SAID) * (1 + len(MORE))
    report("avoid", count, list(wrong(helper())))
