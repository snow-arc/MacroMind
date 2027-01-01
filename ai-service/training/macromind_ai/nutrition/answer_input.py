import re

NUMBER = re.compile(r"(0|[1-9][0-9]?)(\.[05])?")
WHOLE = re.compile(r"[1-9][0-9]?")
NAMES = {"size": "حجم الحصة", "pieces": "عدد القطع",
         "cups": "عدد الأكواب", "oil": "كمية الزيت",
         "people": "عدد الأشخاص"}


def read_answers(raw, spec):
    out = {}
    for field in NAMES:
        text = raw.get(field)
        if text is None or text == "":
            continue
        if field in ("size", "oil"):
            out[field] = _choice(field, text, spec[field + "s"])
        elif field == "people":
            out[field] = _people(text, spec["limits"][field])
        else:
            out[field] = _amount(field, text, spec["limits"][field])
    return out


def _choice(field, text, allowed):
    if text not in allowed:
        raise _error(field, "اختر واحداً من: " + "، ".join(allowed))
    return text


def _people(text, limit):
    if not WHOLE.fullmatch(text) or int(text) > limit:
        raise _error("people", f"اكتب عدداً صحيحاً من 1 إلى {limit}")
    return int(text)


def _amount(field, text, limit):
    if not NUMBER.fullmatch(text) or float(text) > limit:
        raise _error(field, f"اكتب رقماً من 0 إلى {limit} بخطوة 0.5، "
                            "مثل 2 أو 2.5")
    return float(text)


def _error(field, allowed):
    return ValueError(f"قيمة «{NAMES[field]}» ({field}) غير مقبولة. "
                      f"من فضلك {allowed}")
