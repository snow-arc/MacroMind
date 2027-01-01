from talker import helper, report

KABSA, MIXED = ["kabsa"], ["falafel", "hummus"]
CASES = (
    (KABSA, "هاي الصينية لأربع أشخاص", ("kabsa", "kabsa", {"people": "4"})),
    (KABSA, "لشخصين", ("kabsa", "kabsa", {"people": "2"})),
    (KABSA, "لشخص واحد", ("kabsa", "kabsa", {"people": "1"})),
    (KABSA, "لستة أشخاص", ("kabsa", "kabsa", {"people": "6"})),
    (KABSA, "كبيرة", ("kabsa", "kabsa", {"size": "large"})),
    (KABSA, "فيها 3 قطع دجاج", ("kabsa", "kabsa", {"pieces": "3"})),
    (KABSA, "لا مش كبسة هاي منسف", ("kabsa", "mansaf", {})),
    (KABSA, "هاي منسف", ("kabsa", "mansaf", {})),
    (KABSA, "هذا مندي لـ3 أشخاص", ("kabsa", "mandi", {"people": "3"})),
    (KABSA, "أكلت معها سلطة", None),
    (KABSA, "مع كاسة لبن", None),
    (KABSA, "كاسة الحليب كامل الدسم", None),
    (KABSA, "معها كاستين عصير برتقال", None),
    (KABSA, "كم بروتين فيها؟", None),
    (KABSA, "شو أتعشى؟", None),
    (MIXED, "6 حبات فلافل", ("falafel", "falafel", {"pieces": "6"})),
    (MIXED, "فيها 6 حبات", ("falafel", "falafel", {"pieces": "6"})),
    (MIXED, "الحمص حصة صغيرة", ("hummus", "hummus", {"size": "small"})),
    (MIXED, "هاي مش فلافل هاي كبة", ("falafel", "kibbeh", {})),
    (KABSA, "وزنها 300 غرام", ("kabsa", "kabsa", {"grams": "300"})),
    (KABSA, "نص كيلو", ("kabsa", "kabsa", {"grams": "500"})),
    (KABSA, "الوزن غلط هي 450 غ", ("kabsa", "kabsa", {"grams": "450"})),
    (KABSA, "بدي 30 غرام بروتين", None),
    (KABSA, "أكلت نصها", ("kabsa", "kabsa", {"eaten": "0.5"})),
    (KABSA, "أكلت ربعها بس", ("kabsa", "kabsa", {"eaten": "0.25"})),
    (KABSA, "أكلت صحنين", ("kabsa", "kabsa", {"eaten": "2"})),
    (KABSA, "ما أكلت الدجاج", ("kabsa", "kabsa", {"pieces": "0"})),
    (KABSA, "أكلت الرز بس", ("kabsa", "kabsa", {"pieces": "0"})),
    (KABSA, "فيها نص دجاجة", ("kabsa", "kabsa", {"pieces": "2"})),
    (KABSA, "متأكد؟", None),
    (KABSA, "هل هاي صحية؟", None),
    (KABSA, "ليش السعرات كثير؟", None),
    (KABSA, "كم لازم أمشي لأحرقها؟", None),
    (MIXED, "الحمص مش موجود", ("hummus", "not_food", {})),
    (MIXED, "احذف الحمص", ("hummus", "not_food", {})),
    (MIXED, "الفلافل 200 غرام", ("falafel", "falafel", {"grams": "200"})),
    (MIXED, "ومعها 2 خبز", None),
    (MIXED, "كم سعرة ب 6 حبات فلافل؟", None))


FIXES = (("مش فلافل", "كبة", ("falafel", "kibbeh")),
         ("الحمص غلط", "متبل", ("hummus", "baba_ghanoush")),
         ("غلط", "هاي كبة", ("falafel", "kibbeh")),
         ("مش فلافل", "شكرا", None))


def photo_of(foods):
    return {"foods": foods, "kcal": 900, "protein": 40, "carbs": 100,
            "fat": 30}


def wrong(assistant):
    for foods, text, want in CASES:
        got = assistant.reply(text, photo=photo_of(foods))["changes"]
        have = [(c["old"], c["label"], c["answers"]) for c in got]
        if have != ([want] if want else []):
            yield "%s: %s" % (text, have)
    first = assistant.reply("لأربعة أشخاص", photo=photo_of(KABSA))
    again = assistant.reply("شكرا", first["state"], photo=photo_of(KABSA))
    if again["changes"]:
        yield "the same answer was sent twice: %s" % again["changes"]
    if assistant.reply("مقلوبة لأربعة")["changes"]:
        yield "changes without a photo"
    for first, text, want in FIXES:
        state = assistant.reply(first, photo=photo_of(MIXED))["state"]
        got = assistant.reply(text, state, photo=photo_of(MIXED))["changes"]
        if [(c["old"], c["label"]) for c in got] != ([want] if want else []):
            yield "%s, %s: %s" % (first, text, got)
    for text, people in (("اه", "5"), ("نعم", "5"), ("لا لثلاثة", "3")):
        got = assistant.reply(text, photo=dict(photo_of(KABSA), guess=5))
        if [c["answers"] for c in got["changes"]] != [{"people": people}]:
            yield "guess of five, %s: %s" % (text, got["changes"])


if __name__ == "__main__":
    report("photo talk", len(CASES) + len(FIXES) + 5, list(wrong(helper())))
