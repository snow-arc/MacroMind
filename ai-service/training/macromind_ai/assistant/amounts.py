from macromind_ai.assistant.arabic import forms
from macromind_ai.assistant.convert import birds, in_grams
from macromind_ai.assistant.numbers import (add_half, number, one_piece,
                                            part)
from macromind_ai.assistant.units import (EACH, KIND, NOT_AFTER, NOT_BEFORE,
                                          SINGLE, TWO, TWO_FOOD)


LOVE = frozenset("بحبه بحبها بحب بحبهم بحبو".split())


def _kind(word, table):
    if word in LOVE:
        return None
    return next((table[f] for f in forms(word) if f in table), None)


def _tail(items, place):
    rest = items[place + 1:place + 4]
    for k in range(len(rest)):
        if rest[k] == "|" or (k + 1 < len(rest) and part(rest[k])
                              and _kind(rest[k + 1], KIND)):
            return rest[:k]
    return rest[:2]


def _unit(items, place, claimed):
    word = items[place]
    for k in (place - 1, place + 1):
        if 0 <= k < len(items) and k not in claimed:
            value = number(items[k])
            if value is None and (k < place or word.startswith("ال")):
                value = part(items[k])
            if value is not None:
                claimed.add(k)
                return value
    asked = place and items[place - 1] in EACH
    single = SINGLE.intersection(forms(word)) and "ال" not in word[:3]
    return 1.0 if single and not asked else None


def _bare(items, place, ends):
    word = items[place]
    value = number(word) or part(word)
    before = items[place - 1] if place else ""
    after = items[place + 1] if place + 1 < len(items) else ""
    if not value or value > 50 or before in NOT_BEFORE | EACH:
        return None
    if NOT_AFTER.intersection(forms(after)):
        return None
    beside = place in ends.values() or place + 1 in ends
    if number(word) is None or word.endswith(("واحد", "وحده", "واحده")):
        return value if beside else None
    return value


def read_amounts(items, foods, claimed):
    found, ends = [], {f["place"]: f["end"] for f in foods}
    for place, word in enumerate(items):
        two, kind, value = _kind(word, TWO), _kind(word, KIND), None
        if two or TWO_FOOD.intersection(forms(word)):
            kind, value = two or "pieces", 2.0
        elif kind:
            value = _unit(items, place, claimed)
        if value is None and one_piece(items, place):
            kind, value = "pieces", 1.0
        if value is not None:
            value = add_half(value, _tail(items, place))
            found.append({"kind": kind, "value": value, "place": place})
    found = in_grams(found, items) + birds(items, claimed)
    taken = claimed | {f["place"] for f in found}
    for place in range(len(items)):
        alone = not taken.intersection((place, place - 1, place + 1))
        value = _bare(items, place, ends) if alone else None
        if value and not (items[place].startswith("و") and part(items[place])):
            value = add_half(value, _tail(items, place))
            found.append({"kind": "pieces", "value": value, "place": place})
    return sorted(found, key=lambda a: a["place"])
