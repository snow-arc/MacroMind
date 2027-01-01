import re
from functools import lru_cache

LETTERS = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و",
    "ئ": "ي", "گ": "ك", "چ": "ج", "ڤ": "ف", "پ": "ب", "٫": ".", "٬": "",
    **{chr(0x0660 + k): str(k) for k in range(10)},
    **{chr(0x06F0 + k): str(k) for k in range(10)}})
MARKS = re.compile("[\u064b-\u065f\u0670\u0640\u200c-\u200f]")
REPEAT = re.compile(r"([^\W\d_])\1{2,}")
TOKEN = re.compile(r"\d+(?:[.,٫]\d+)?|[^\W\d_]+|[.،,؛;:!؟?…\n()]+")
JOINED = ("وعال", "وبال", "وال", "بال", "عال", "فال", "كال", "لل", "ال")
ENDINGS = (("تين", "", 6), ("تين", "ه", 6), ("ات", "", 5), ("ه", "", 4))
STOP = "|"
MOST = 500


def clean(text):
    text = MARKS.sub("", text.lower()).translate(LETTERS).replace("ء", "")
    return REPEAT.sub(r"\1", text)


def tokens(text):
    raw, items = [], []
    for found in TOKEN.findall(MARKS.sub("", text))[:MOST]:
        word = clean(found).replace(",", ".")
        if not any(c.isalnum() for c in found):
            word = STOP
        if word:
            raw.append(found)
            items.append(word)
    return raw, items


@lru_cache(maxsize=8192)
def bare(word):
    for head in JOINED:
        if word.startswith(head) and len(word) - len(head) >= 2:
            return word[len(head):]
    return word


@lru_cache(maxsize=8192)
def forms(word):
    out = [word, bare(word)]
    if len(word) >= 4 and word[0] in "وبلعف" \
            or len(word) == 3 and word[0] == "و":
        out += [word[1:], bare(word[1:])]
    return tuple(dict.fromkeys(out))


@lru_cache(maxsize=8192)
def stems(word):
    out = list(forms(word))
    for form in forms(word):
        out += [form[:-len(end)] + new for end, new, size in ENDINGS
                if form.endswith(end) and len(form) >= size]
    return tuple(dict.fromkeys(out))
