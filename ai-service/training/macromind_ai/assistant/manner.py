import re

MANY = "كتير|كثير|كثيره|كتيره|زياده|جدا|عالاخر"
FAT = "(?:زيت|زيتها|زيته|زيتو|سمن|سمنه|سمنتها|دهن|دهنها|دهنه|oil)"
FEW = "قليل|قليله|خفيف|خفيفه|شوي|شويه|بسيط|خفيفين"
SIZES = (
    ("very_large", rf"كبير(?:ه)? (?:{MANY})|(?:{MANY}) كبير|ضخم|ضخمه|عملاق"
                   r"|قد الدنيا"),
    ("very_small", rf"صغير(?:ه)? (?:{MANY})|(?:{MANY}) صغير(?:ه)?|لقمه"
                   r"|لقمتين|شويه صغير"),
    ("large", r"كبير|كبيره|كبار|مليان|ملان|معبا|زياده عن العاده|اكتر|اكثر|ازيد"
              r"|اكبر|large|big"),
    ("small", r"صغير|صغيره|صغار|شوي|شويه|نص صحن|نصف صحن|كميه قليله|اقل|اصغر"
              r"|small"),
    ("normal", r"عادي|عاديه|وسط|متوسط|متوسطه|طبيعي|على قد|علي قد|قد حالي"
               r"|medium"))
OILS = (
    ("low", rf"(?:بدون|بلا|من غير|ما في|ما فيه|ما فيها|قليل|قليله) "
            rf"(?:ال)?{FAT}"
            rf"|(?:ال)?{FAT} (?:{FEW})|no oil"),
    ("high", rf"(?:ال)?{FAT} (?:كان |كانت |فيه |فيها )?(?:{MANY})"
             rf"|(?:{MANY}) (?:ال)?{FAT}"
             r"|(?:مليان|مغرق|مغرقه|غرقان|غرقانه|سابح) (?:ب)?(?:ال)?"
             rf"{FAT}|مدهن|مزيت"),
    ("normal", rf"(?:ال)?{FAT} (?:عادي|وسط|متوسط|طبيعي)"))
SKIP_BEFORE = ("يا ", "مش ", "مو ")


def _pattern(words):
    return rf"(?<!\w)(?:و|ب|ع|ل)?(?:ال)?(?:{words})(?!\w)"


def first(text, table):
    for name, words in table:
        for found in re.finditer(_pattern(words), text):
            before = text[max(found.start() - 4, 0):found.start()]
            if not before.endswith(SKIP_BEFORE):
                return name
    return None


def size_and_oil(text):
    oil = first(text, OILS)
    for _, words in OILS:
        text = re.sub(_pattern(words), "|", text)
    return first(text, SIZES), oil
