from macromind_ai.assistant.topic import AMOUNTS, by_topic

SHOOT = frozenset("اصور صور نصور تصوير صوره الصوره".split())
HOW = frozenset("كيف شلون ليش وين متي شو هل".split())
WANTS = ("avoid", "most_kcal", "vegetarian", "wish", "meal")
FIRM = ("ask_values", "ask_compare", "ask_suggestion", "ask_day", "correct",
        "health")


def _starts(slots):
    items = frozenset(slots["items"])
    return bool(SHOOT & items) and not HOW & items


def settle(rank, slots, memory, least):
    found = {key for key, value in slots.items() if value}
    if "foods" in found and found.intersection(AMOUNTS):
        rank = [one for one in rank if one[0] != "health"]
    best, sure = rank[0]
    topic = by_topic(slots, found, memory, best)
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
