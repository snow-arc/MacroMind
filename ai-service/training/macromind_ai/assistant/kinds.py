from macromind_ai.assistant.arabic import tokens
from macromind_ai.assistant.negate import group_of

KINDS = {"chicken": "chicken", "meat": "meat", "fish": "fish", "egg": "eggs",
         "shrimp": "fish"}


TOPPED = {"chicken": "chicken_pieces", "meat": "beef_pieces",
          "fish": "canned_tuna"}


def topped_with(desk, slots, near=None):
    foods, items = slots.get("foods", []), slots["items"]
    said = {group_of(word) for before, word in zip(["", *items], items)
            if word.startswith("بال") or near and before == near}
    return [label for group, label in TOPPED.items() if group in said
            and foods and not any(group in desk.pantry.tags[x]["groups"]
                                  for x in foods)]


def left_out(kind, avoid):
    return bool(kind) and (KINDS[kind] in avoid or kind == "chicken"
                           and "meat" in avoid)


def still_lost(desk, memory, lost):
    return [name for name in lost if not has_kind(
        desk, memory, group_of(tokens(name)[1][0]))]


def has_kind(desk, memory, group):
    return any(KINDS.get(desk.pantry.dishes[label]["protein"]) == group
               for label in memory.foods)
