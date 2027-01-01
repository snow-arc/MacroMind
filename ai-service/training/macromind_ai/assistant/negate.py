from macromind_ai.assistant.arabic import STOP, forms

DISLIKE = tuple("بحب بيحب بتحب بنحب باكل بياكل بتاكل بدي بدنا بده بدها "
                "بقدر".split())
AVOID = tuple(tuple(p.split()) for p in (
    "ما بقدر اكل", "مش بدي", "مش حاب", "من غير", "زهقت من", "مليت من",
    "طفشت من", "حساسيه", "بدون",
    "بلا", "بلاش", "ضد", "ما فيه", "ما فيها", "ما في", "ما يكون",
    "خالي", "خاليه", "تحسس", "بتحسس", "اتحسس", "يتحسس", "بتتحسس",
    "ما بتحمل", "ما يتحمل", "بعيد", "ابعد", "شيل", "حساسيتي",
    "غير", "الا", "بكره", "ممنوع", "without"))
DENY = (("ما", "اكلت"), ("ما", "اكلنا"), ("مش",),
        ("مو",), ("not",), ("ليس",), ("مب",))
FILLERS = frozenset("من عن ال لا اي فيه فيها بين على علي كمان اكل the".split())
JOINERS = frozenset("و ولا او or and".split())
GROUPS = {
    "meat": "لحمه لحم لحوم meat", "chicken": "دجاج جاج فراخ chicken",
    "fish": "سمك اسماك بحريات fish", "eggs": "بيض eggs",
    "dairy": "حليب البان اجبان لاكتوز لبن جبنه dairy",
    "nuts": "مكسرات فستق لوز جوز كاجو nuts",
    "gluten": "جلوتين غلوتين قمح gluten", "sugar": "سكر سكريات sugar"}
GROUP = {w: name for name, words in GROUPS.items() for w in words.split()}


def group_of(word):
    return next((GROUP[f] for f in forms(word) if f in GROUP), None)


def _negator(items, place):
    said = (items[place].removeprefix("و"), *items[place + 1:place + 4])
    if said[0] == "ما" and len(said) > 1 and said[1].startswith(DISLIKE):
        return "avoid", place + 2
    for kind, table in (("avoid", AVOID), ("deny", DENY)):
        for phrase in table:
            if said[:len(phrase)] == phrase:
                return kind, place + len(phrase)
    return None, place + 1


def _chain(items, place, ends):
    found = []
    while place < len(items) and items[place] != STOP:
        found.append(place)
        after = ends.get(place, place + 1)
        if after >= len(items):
            break
        word = items[after]
        if word in JOINERS:
            place = after + 1
        elif word.startswith("و") and (after in ends or group_of(word)):
            place = after
        else:
            break
    return found


def _after(items, foods):
    for food in foods:
        said = items[food["end"]:food["end"] + 2]
        if len(said) == 2 and said[0] == "ما" and said[1].startswith(
                DISLIKE) and said[1].endswith(("ه", "ها", "هم")):
            yield food["place"]


def negations(items, foods):
    ends = {f["place"]: f["end"] for f in foods}
    avoid, denied, place = set(_after(items, foods)), set(), 0
    while place < len(items):
        kind, after = _negator(items, place)
        if kind:
            while after < len(items) and items[after] in FILLERS:
                after += 1
            found = _chain(items, after, ends)
            (avoid if kind == "avoid" else denied).update(found)
        place = max(after if kind else place + 1, place + 1)
    return avoid, denied | avoid
