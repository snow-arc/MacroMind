from macromind_ai.assistant.arabic import forms
from macromind_ai.assistant.numbers import number
from macromind_ai.assistant.units import ALONE, KIND, NOT_AFTER, TWO, WE


def _after_l(items, place):
    word = items[place]
    if word == "ل" and place + 1 < len(items):
        return number(items[place + 1]), place + 1
    if word.startswith("ل"):
        rest = word[1:]
        return number("ال" + rest[1:] if rest.startswith("ل") else rest), place
    return None, place


def _counted(items, place):
    word = items[place]
    if word in ALONE:
        return 1.0, place
    if items[place:place + 2] == ["نص", "بنص"]:
        return 2.0, place
    if word in WE and place + 1 < len(items):
        return number(items[place + 1]), place + 1
    value, at = _after_l(items, place)
    after = items[at + 1] if at + 1 < len(items) else ""
    names = forms(after)
    if NOT_AFTER.intersection(names) or any(
            n in KIND or n in TWO for n in names):
        return None, place
    return value, at


def read_people(items):
    found, claimed = [], set()
    for place in range(len(items)):
        value, at = _counted(items, place)
        if value and value <= 100:
            claimed.add(at)
            found.append({"kind": "people", "value": value, "place": at})
    return found, claimed
