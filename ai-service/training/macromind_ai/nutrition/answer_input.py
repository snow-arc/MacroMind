import re

HALVES = (re.compile(r"(0|[1-9][0-9]?)(\.[05])?"),
          "اكتب رقماً من 0 إلى {limit} بخطوة 0.5، مثل 2 أو 2.5")
WHOLE = (re.compile(r"[1-9][0-9]?"), "اكتب عدداً صحيحاً من 1 إلى {limit}")
ABOVE = (re.compile(r"(?!0+(\.0+)?$)[0-9]{1,4}(\.[0-9]{1,2})?"),
         "اكتب رقماً أكبر من 0 ولا يزيد عن {limit}")
NUMBERS = {"pieces": HALVES, "cups": HALVES, "people": WHOLE,
           "grams": ABOVE, "eaten": ABOVE}
NAMES = {"size": "حجم الحصة", "pieces": "عدد القطع",
         "cups": "عدد الأكواب", "oil": "كمية الزيت",
         "people": "عدد الأشخاص", "grams": "الوزن بالغرام",
         "eaten": "المأكول من الصحن"}


def read_answers(raw, spec):
    out = {}
    for field in NAMES:
        text = raw.get(field)
        if text is None or text == "":
            continue
        if field in NUMBERS:
            out[field] = _number(field, text, spec["limits"][field])
        else:
            out[field] = _choice(field, text, spec[field + "s"])
    return out


def _choice(field, text, allowed):
    if text not in allowed:
        raise _error(field, "اختر واحداً من: " + "، ".join(allowed))
    return text


def _number(field, text, limit):
    pattern, hint = NUMBERS[field]
    if not pattern.fullmatch(text) or float(text) > limit:
        raise _error(field, hint.format(limit=limit))
    return int(text) if field == "people" else float(text)


def _error(field, allowed):
    return ValueError(f"قيمة «{NAMES[field]}» ({field}) غير مقبولة. "
                      f"من فضلك {allowed}")
