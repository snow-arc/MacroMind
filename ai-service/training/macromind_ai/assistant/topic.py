from macromind_ai.assistant.illness import speaks_of_illness

OTHER = frozenset("غير غيره غيرها غيرهم كمان غيرو".split())
HOME = frozenset("عندي عنا بالبيت بالتلاجه بالثلاجه متوفر موجود".split())
SUM = frozenset("المجموع مجموع كلها الكل كله مجموعهم".split())
AGAINST = frozenset("لا مش مو غلط قصدي".split())
AMOUNTS = ("count", "counts", "cups", "people", "plates", "size", "oil",
           "weights")


def _asked_again(found, memory, words):
    if words & SUM and memory.foods and "اليوم" not in words:
        return True
    return bool(memory.topic and "foods" in found and len(words) <= 3
                and not words & AGAINST and not found & {*AMOUNTS})


def _how_much(found, memory, words, named):
    return memory.topic == "values" and not named and len(words) <= 4 \
        and "told" not in found and not words & AGAINST \
        and bool(found & {"count", "cups", "share", "size", "weights"})


def _unwell(slots, found, memory, best):
    if speaks_of_illness(slots["items"]):
        return True
    if memory.careful and {"foods", "may"} <= found:
        return True
    return best == "health" and "avoid" not in found


def by_topic(slots, found, memory, best):
    words, named = set(slots["items"]), found & {"foods", "unknown_foods"}
    if _unwell(slots, found, memory, best):
        return "health"
    if memory.offered and found & {"denied", "wish", "most_kcal"} \
            or "foods" not in found and (
                "plea" in found or memory.seen and words & OTHER):
        return "ask_suggestion"
    if words & HOME and "foods" in found and "told" not in found \
            and not found & {*AMOUNTS}:
        return "ask_suggestion"
    if best != "ask_compare" and _asked_again(found, memory, words) \
            or _how_much(found, memory, words, named):
        return "ask_values"
    if memory.topic == "values" and memory.about and "avoid" in found \
            and not named and not memory.offered and len(words) <= 4:
        return "ask_values"
    if found & {"avoid", "vegetarian"} and not named:
        return "tell_amount" if memory.foods and not memory.offered \
            else "ask_suggestion"
    if slots["nutrient"] and memory.topic in ("compare", "day") \
            and not named and best != "ask_suggestion":
        return "ask_" + memory.topic
    return _told(found, memory, named)


def _told(found, memory, named):
    if "told" in found and named:
        return "tell_food"
    if memory.asked and found.intersection(AMOUNTS) and not named \
            and "asks" not in found:
        return "tell_amount"
    return None
