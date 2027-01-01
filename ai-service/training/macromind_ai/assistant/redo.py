REDO = frozenset("قصدي خليها خليهم خليه خليني خليهن بقصد".split())


def latest(found, items):
    marks = [k for k, word in enumerate(items) if word in REDO
             or items[k:k + 2] == ["لا", "لا"]]
    for mark in marks:
        after = [f for f in found if f["place"] > mark]
        found = after or found
    return found
