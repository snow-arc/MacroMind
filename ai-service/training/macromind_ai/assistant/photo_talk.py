import re

from macromind_ai.assistant.known import MACROS

ENERGY = {"protein": 4, "carbs": 4, "fat": 9}
TOPICS = (
    ("why", r"(?:ليش|ليه|لماذا).*(?:سعر|كتير|كثير|عالي|دهون|كارب|دسم)"),
    ("how", r"كيف (?:حسب|عرف|قدر|طلع)\w*|من وين (?:جبت|الرقم|هالرقم)"
            r"|علي شو (?:حسب|اعتمد)\w*"),
    ("sure", r"متاكد\w*|عنجد|واثق\w*|دقيق\w*|الدقه|نسبه الخطا|اكيد هيك"),
    ("burn", r"(?:ا|ت|ن)?حرق\w*|امشي|بمشي|اركض|مشي"),
    ("healthy", r"صحي|صحيه|مفيد|مفيده|مضر|مضره|منيحه للجسم|بتنصح"))


def photo_topic(items, memory):
    if not memory.pictured or not memory.pictured.kcal:
        return None
    text = " ".join(items)
    return next((key for key, words in TOPICS if re.search(
        rf"(?<!\w)(?:{words})(?!\w)", text)), None)


def _shares(seen):
    parts = {key: getattr(seen, key) * ENERGY[key] for key in MACROS}
    whole = max(sum(parts.values()), 1)
    return {key: 100 * part / whole for key, part in parts.items()}


def _walk(desk, kcal):
    minutes = 10 * max(1, round(kcal / desk.spec["chat"]["walk"] / 10))
    shown = desk.say.texts["shown"]["minutes"]
    hours, half = divmod(round(minutes / 30), 2)
    if minutes < 60:
        return shown["less"].format(value=minutes)
    said = shown.get(str(hours), shown["few" if hours < 11 else "many"])
    said = said.format(value=hours)
    return shown["half"].format(value=said) if half else said


def about_photo(desk, memory, slots):
    seen, names = memory.pictured, desk.say.texts["nutrients"]
    share, topic = _shares(seen), slots["photo_topic"]
    main = max(share, key=share.get)
    said = [desk.say.pick("photo_" + topic, kcal=round(seen.kcal),
                          nutrient=names[main], percent=round(share[main]),
                          protein=round(seen.protein),
                          time=_walk(desk, seen.kcal))]
    if topic == "healthy":
        said += [desk.say.pick("photo_" + note) for note, wanted in (
            ("fatty", share["fat"] >= 45), ("strong", share["protein"] >= 25),
            ("heavy", seen.kcal >= 900)) if wanted]
        said.append(desk.say.pick("photo_balance"))
    return desk.reply(memory, " ".join(said), choices=desk.say.texts[
        "buttons"]["lighter"] if topic in ("healthy", "why") else [])
