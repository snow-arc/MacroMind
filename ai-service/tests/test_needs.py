from talker import helper, report, said

TIPS = ("كم بروتين بحتاج باليوم؟", "الموز بيسمن؟", "شو آكل بعد التمرين؟",
        "الصيام المتقطع منيح؟", "كم مي لازم أشرب؟", "كيف أطبخ مجدرة؟",
        "بدي وصفة الكبسة")
NOT_TIPS = ("أكلت خبز أسمر بدل الأبيض", "كم بروتين بالموز؟",
            "المقلوبة أخف ولا الكبسة؟", "شو أتعشى؟")


def needs(assistant):
    got = said(assistant, "احسبلي احتياجي، أنا شب عمري 22 وطولي 1.75 ووزني "
               "80 وبتمرن 3 مرات")
    if got.get("goal_kcal") != 2770:
        yield "need %s %s" % (got.get("goal_kcal"), got["text"])
    got = said(assistant, "كم سعرة بحتاج باليوم؟", "بنت", "24", "162", "55",
               "مشي خفيف")
    if got.get("goal_kcal") != 1760:
        yield "need %s %s" % (got.get("goal_kcal"), got["text"])
    got = said(assistant, "كم سعرة بحتاج باليوم؟", "شب", "15", "170", "60",
               "تمرين كل يوم")
    if got.get("goal_kcal"):
        yield "a goal for a child"


def tips(assistant):
    for text in TIPS + NOT_TIPS:
        if (said(assistant, text)["intent"] == "tip") != (text in TIPS):
            yield "tip or not: %s" % text


if __name__ == "__main__":
    talker = helper()
    report("needs", 14, [*needs(talker), *tips(talker)])
