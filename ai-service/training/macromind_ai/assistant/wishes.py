import re

from macromind_ai.assistant.numbers import number
from macromind_ai.assistant.units import NOT_AFTER

WISHES = {
    "light": r"خفيف|خفيفه|دايت|ريجيم|رجيم|قليل السعرات|سعرات قليله|اخف"
             r"|light|diet|انحف|اخس|اضعف|تنحيف|تخسيس|انزل وزن(?:ي)?",
    "protein": r"بروتين|البروتين|عضل|عضلات|تمرين|التمرين|الجيم|جيم|protein",
    "low_carb": r"كيتو|keto|لو كارب|low carb|قليل الكارب|كارب قليل"
                r"|بدون كارب|بلا نشويات|بدون نشويات|بدون خبز|بلا خبز",
    "filling": r"يشبع|بشبع|مشبع|تشبع|يشبعني|اشبع|دسم|ميت جوع|جوعان كتير"
               r"|تعبي المعده|يعبي المعده"
               r"|يسد الجوع",
    "quick": r"سريع|سريعه|اسرع|عالسريع|بسرعه|مستعجل|مستعجله|خمس دقايق|quick",
    "cheap": r"رخيص|رخيصه|ارخص|اقتصادي|اقتصاديه|مفلس|طفران|عالقد"
             r"|ما تفضي الجيبه|طالب|ليرتين|ليره|مصروف|ميزانيه|cheap",
    "cook": r"اطبخ|نطبخ|طبخه|طبخات|بطبخ|اطبخلهم|cook",
    "sweet": r"حلو|حلويات|تحليه|تحلايه|سكريات|حلا|sweet"}
REQUEST = re.compile(
    r"(?<!\w)و?(?:بدي|بدنا|حاب|حابب|عايز|اريد|محتاج|اعطيني|عطيني|هات|اقترح"
    r"|نفسي|مشتهي|مشتهيه|عبالي|خاطري"
    r"|اقترحلي|انصحني|تنصحني|بتنصحني|شو اكل|شو باكل|شو ناكل|بتنصح"
    r"|شو اعمل|شو اطبخ|اطبخ|اشي"
    r"|شي|فكره|اكله|جوعان|جعان|اخف|ارخص|اشبع|اسرع|احسن|افضل|snack)(?!\w)")
TOLD = re.compile(
    r"(?<!\w)(?:اكلت|اكلنا|فطرت|فطرنا|تغديت|تغدينا|تعشيت|تعشينا|شربت"
    r"|شربنا|عملت|طبخت|طبخنا|غداي|فطوري|عشاي)(?!\w)")
VALUES = re.compile(r"(?<!\w)(?:كم|قديش|قيمه|القيمه)(?!\w)")
PLEA = re.compile(r"(?<!\w)و?(?:بدي|بدنا|اعطيني|هات|اقترح|شو اكل|اشي)(?!\w)")
IDEA = re.compile(
    r"(?<!\w)(?:شو (?:اكل|باكل|ناكل|رايك|اطبخ|نطبخ|افطر|اتغدي|اتعشي)"
    r"|(?:اقترح|انصحني|بتنصحني)\w*|بشو بتنصح|اعطيني فكره)(?!\w)")
MAY = re.compile(
    r"(?<!\w)(?:بقدر|فيني|ممكن|يمكنني|مسموح|بنفع|بينفع|بتنفع|ينفع|يجوز"
    r"|بضر|بيضر|بتضر|يضر|خطر|مضر)")
LIMIT = re.compile(
    r"(?:اقل من|تحت|حدود|ما يتعدي|ما تتعدي|لحد|ماكس|max|under) (?:ال )?$")
GREEN = re.compile(r"(?<!مش )(?<!مو )(?:نباتي|صيامي|ما باكل لحوم|فيجن"
                   r"|vegan|vegetarian)")


def manner_of(text):
    asks = bool(VALUES.search(text))
    return {"plea": bool(IDEA.search(text)), "asks": asks,
            "told": bool(TOLD.search(text)) and not asks,
            "may": bool(MAY.search(text))}


def asking(text, meal):
    if TOLD.search(text) and not PLEA.search(text):
        return False
    if VALUES.search(text) and not PLEA.search(text):
        return False
    short = meal is not None and len(text.split()) <= 4
    return short or bool(REQUEST.search(text))


def read_wishes(text):
    return [name for name, words in WISHES.items() if re.search(
        rf"(?<!\w)(?<!مش )(?:و|وب|ب)?(?:ال)?(?:{words})(?!\w)", text)]


def read_limit(items, wanted):
    for place, word in enumerate(items):
        value = number(word)
        if value is None or value < 50:
            continue
        before = " ".join(items[max(place - 3, 0):place]) + " "
        unit = items[place + 1:place + 2]
        if LIMIT.search(before) or (wanted and NOT_AFTER.intersection(unit)
                                    and "غرام" not in unit):
            return int(value)
    return None


def vegetarian(text):
    return bool(GREEN.search(text))
