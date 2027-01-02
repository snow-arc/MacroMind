from macromind_ai.assistant.arabic import STOP, forms

DISLIKE = tuple("بحب بيحب بتحب بنحب باكل بياكل بتاكل بدي بدنا بده بدها "
                "بقدر".split())
AVOID = tuple(tuple(p.split()) for p in (
    "ما بقدر اكل", "مش بدي", "مش حاب", "من غير", "زهقت من", "مليت من",
    "طفشت من", "حساسيه", "بدون",
    "بلا", "بلاش", "ضد", "ما فيه", "ما فيها", "ما في", "ما يكون",
    "ما كان فيه", "ما كان فيها", "ما كان في", "ما كان معه", "ما كان معها",
    "خالي", "خاليه", "تحسس", "بتحسس", "اتحسس", "يتحسس", "بتتحسس",
    "ما بتحمل", "ما يتحمل", "بعيد", "ابعد", "شيل", "حساسيتي",
    "غير", "الا", "بكره", "ممنوع", "without",
    "allergic", "allergy"))
DENY = (("ما", "اكلت"), ("ما", "اكلنا"), ("مش",),
        ("مو",), ("not",), ("ليس",), ("مب",))
FILLERS = frozenset(
    "من عن ال لا اي فيه فيها بين على علي كمان اكل the to".split())
JOINERS = frozenset("و ولا او or and".split())
GROUPS = {
    "meat": "لحمه لحم لحوم meat", "chicken": "دجاج جاج فراخ chicken",
    "fish": "سمك اسماك بحريات روبيان جمبري قريدس محار سلمون تونا fish "
            "shrimp seafood",
    "eggs": "بيض بيضه بيضات بيضتين egg eggs",
    "dairy": "حليب البان اجبان لاكتوز لبن لبنه جبنه جبن dairy milk cheese "
             "lactose",
    "nuts": "مكسرات فستق لوز جوز كاجو بندق صنوبر nuts peanut peanuts",
    "gluten": "جلوتين غلوتين قمح طحين gluten wheat",
    "sesame": "سمسم طحينه طحينيه sesame tahini",
    "sugar": "سكر سكريات sugar"}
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
    ends = {f["end"]: f["place"] for f in foods}
    for place in range(1, len(items)):
        said, last = items[place:place + 2], items[place:] in (
            ["لا"], ["كمان", "لا"])
        refused = len(said) == 2 and said[0] == "ما" and said[1].startswith(
            DISLIKE) and (said[1].endswith(("ه", "ها", "هم"))
                          or place + 2 == len(items))
        if (refused or last) and (place in ends or group_of(
                items[place - 1])):
            yield ends.get(place, place - 1)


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
