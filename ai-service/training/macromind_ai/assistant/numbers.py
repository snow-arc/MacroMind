import re

from macromind_ai.assistant.units import NOT_AFTER, NUTRIENTS, ONE_FOOD

DIGITS = re.compile(r"\d{1,6}(\.\d{1,3})?")
PARTS = {"نص": 0.5, "نصف": 0.5, "ربع": 0.25, "تلت": 0.33, "ثلث": 0.33,
         "half": 0.5}
COUNTS = {
    "واحد": 1, "واحده": 1, "وحده": 1, "اثنين": 2, "اتنين": 2, "ثنين": 2,
    "تنين": 2, "ثنتين": 2, "تنتين": 2, "اثنتين": 2, "ثلاث": 3, "ثلاثه": 3,
    "تلات": 3, "تلاته": 3, "تلت": 3, "اربع": 4, "اربعه": 4, "خمس": 5,
    "خمسه": 5, "ست": 6, "سته": 6, "سبع": 7, "سبعه": 7, "ثمان": 8,
    "ثماني": 8, "ثمانيه": 8, "تمان": 8, "تمانيه": 8, "تمن": 8, "تسع": 9,
    "تسعه": 9, "عشر": 10, "عشره": 10, "حداعش": 11, "احدعش": 11,
    "طنعش": 12, "اتنعش": 12, "اثنعش": 12, "تلتعش": 13, "ثلاثطعش": 13,
    "اربعطعش": 14, "خمسطعش": 15, "خمستعش": 15, "عشرين": 20, "one": 1,
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
HEADS = ("وال", "لل", "ال", "و", "ل")


def number(word):
    if DIGITS.fullmatch(word):
        return float(word)
    if word in COUNTS:
        return float(COUNTS[word])
    for head in HEADS:
        if word.startswith(head) and word[len(head):] in COUNTS:
            return float(COUNTS[word[len(head):]])
    return None


def part(word):
    return PARTS.get(word[1:] if word.startswith("و") else word)


def add_half(value, following):
    for word in following:
        more = part(word) if word.startswith("و") else None
        if more:
            return value + more
    return value


def in_grams(amounts, items):
    out = []
    for one in amounts:
        after = items[one["place"] + 1:one["place"] + 2]
        if one["kind"] == "kilos":
            one = dict(one, kind="grams", value=1000 * one["value"])
        if one["kind"] != "grams" or not NUTRIENTS.intersection(after):
            out.append(one)
    return out


def one_piece(items, place):
    word, last = items[place].removeprefix("و"), items[max(place - 1, 0)]
    near = items[max(place - 1, 0):place + 2]
    single = word in ONE_FOOD or word[:3] == "بال" and word[3:] in ONE_FOOD
    each = word == "بحبه" and last in NOT_AFTER
    return (single or each) and not any(number(w) for w in near)
