import re

from macromind_ai.assistant.arabic import forms

WEEK = r"(?:باليوم|يوميا|اليومي|يومي|بالنهار)"
ASKS = re.compile(
    r"(?:احتياجي|حاجتي|احتياج جسمي)|(?:كم|قديش|احسب|احسبلي)\b.*\b(?:سعره|"
    r"سعرات|كالوري)\b.*\b(?:احتاج|بحتاج|لازم اكل|لازمني|بلزمني|المفروض "
    rf"اكل|احرق|بحرق)|(?:احتاج|بحتاج|لازم اكل|بلزمني).*سعر.*{WEEK}")
BEFORE = {"عمري": "age", "عمر": "age", "طولي": "height", "طول": "height",
          "وزني": "weight", "وزن": "weight", "age": "age"}
AFTER = {"سنه": "age", "سنين": "age", "سم": "height", "cm": "height",
         "متر": "height", "كيلو": "weight", "كغ": "weight", "kg": "weight"}
RANGE = {"age": (10, 100), "height": (120, 220), "weight": (30, 250)}
SEX = {"m": "شب شاب رجل رجال ذكر زلمه ولد male",
       "f": "بنت صبيه ست مره انثي امراه سيده female"}
MOVE = (("high", "كل يوم|يوميا|رياضي|شغلي تعب|خمس|ست مرات|[56] مرات"),
        ("low", "ما بتمرن|بدون تمرين|بلا تمرين|قعده|قاعد|قاعده|مكتب|مكتبي"),
        ("medium", "تمرين|بتمرن|جيم|النادي|ثلاث|تلت|اربع|[34]|رياضه"),
        ("light", "مشي|بمشي|خفيف|مرتين|مره"))
FIELDS = ("sex", "age", "height", "weight", "move")


def _number(word):
    return float(word) if re.fullmatch(r"\d{1,3}(?:\.\d{1,2})?", word) \
        else None


def _fits(field, value):
    if field == "height" and 1.2 <= value <= 2.2:
        value *= 100
    low, high = RANGE[field]
    return value if low <= value <= high else None


def _field(items, place, asked):
    last = forms(items[place - 1]) if place else ()
    after = forms(items[place + 1]) if place + 1 < len(items) else ()
    for words, table in ((last, BEFORE), (after, AFTER)):
        for word in words:
            if word in table:
                return table[word]
    return asked if asked in RANGE and len(items) <= 3 else None


def read_needs(items, asked):
    out, text = {}, " ".join(items)
    said = {form for word in items for form in forms(word)}
    for place, word in enumerate(items):
        value, field = _number(word), _field(items, place, asked)
        if value and field:
            out.setdefault(field, _fits(field, value))
    for sex, names in SEX.items():
        if said.intersection(names.split()):
            out.setdefault("sex", sex)
    for move, pattern in MOVE if asked == "move" or "تمر" in text \
            or "مشي" in text else ():
        if re.search(pattern, text):
            out.setdefault("move", move)
    return {key: value for key, value in out.items() if value}


def daily(need, factors):
    rest = 10 * need["weight"] + 6.25 * need["height"] - 5 * need["age"]
    rest += 5 if need["sex"] == "m" else -161
    keep = rest * factors[need["move"]]
    least = 1500 if need["sex"] == "m" else 1200
    return {"keep": keep, "less": max(least, keep - 400), "more": keep + 300,
            "bmi": need["weight"] / (need["height"] / 100) ** 2}
