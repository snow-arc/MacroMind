import re

PIECES = re.compile(r"\d{1,2}(\.5)?")


def read_named(text, known, most):
    out = {}
    for part in (text or "").split(","):
        label, _, count = part.strip().partition("=")
        if label in known:
            fits = PIECES.fullmatch(count) and float(count) <= most
            out[label] = float(count) if fits else None
    return out


def share_answers(foods, named, answers):
    labels = [food["label"] for food in foods]
    main = next((labels.index(x) for x in named if x in labels), 0)
    for place, food in enumerate(foods):
        food["answers"] = dict(answers) if place == main else {}
        if named.get(food["label"]) is not None \
                and food["label"] not in labels[:place]:
            food["answers"]["pieces"] = named[food["label"]]
