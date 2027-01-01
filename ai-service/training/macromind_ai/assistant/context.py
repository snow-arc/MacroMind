SHOOT = frozenset("اصور صور نصور تصوير صوره الصوره".split())
HOW = frozenset("كيف شلون ليش وين متي شو هل".split())
OTHER = frozenset("غير غيره غيرها غيرهم كمان غيرو".split())
SUM = frozenset("المجموع مجموع كلها الكل كله مجموعهم".split())
AGAINST = frozenset("لا مش مو غلط قصدي".split())
AMOUNTS = ("count", "counts", "cups", "people", "plates", "size", "oil")
WANTS = ("avoid", "most_kcal", "vegetarian", "wish", "meal")
FIRM = ("ask_values", "ask_compare", "ask_suggestion", "ask_day", "correct",
        "health")


def _starts(slots):
    items = frozenset(slots["items"])
    return bool(SHOOT & items) and not HOW & items


def _asked_again(found, memory, words):
    if words & SUM and memory.foods and "اليوم" not in words:
        return True
    return bool(memory.topic and "foods" in found and len(words) <= 3
                and not words & AGAINST and not found & {*AMOUNTS})


def _by_topic(slots, found, memory, best):
    words, named = set(slots["items"]), found & {"foods", "unknown_foods"}
    if best == "health":
        return None
    if memory.offered and found & {"denied", "wish", "most_kcal"} \
            or "foods" not in found and (
                "plea" in found or memory.seen and words & OTHER):
        return "ask_suggestion"
    if best != "ask_compare" and _asked_again(found, memory, words):
        return "ask_values"
    if found & {"avoid", "vegetarian"} and not named:
        return "tell_amount" if memory.foods and not memory.offered \
            else "ask_suggestion"
    if slots["nutrient"] and memory.topic in ("compare", "day") \
            and not named and best != "ask_suggestion":
        return "ask_" + memory.topic
    return None


def settle(rank, slots, memory, least):
    best, sure = rank[0]
    found = {key for key, value in slots.items() if value}
    topic = _by_topic(slots, found, memory, best)
    if topic:
        return topic
    if best in FIRM and (sure >= least or not found & {*AMOUNTS, "foods"}):
        return best
    if found & {"foods", "unknown_foods"}:
        return "tell_food"
    if not memory.asked and found.intersection(WANTS):
        return "ask_suggestion"
    if found.intersection(AMOUNTS):
        return "tell_amount"
    if not memory.asked and _starts(slots):
        return "start"
    if best in ("tell_food", "tell_amount") or sure < least:
        return "unsure"
    return best
