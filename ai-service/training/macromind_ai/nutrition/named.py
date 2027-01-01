import re

from macromind_ai.nutrition.answer_math import MACROS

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
    first = next(iter(named), None)
    main = labels.index(first) if first in labels else (
        0 if first is None else None)
    for place, food in enumerate(foods):
        food["answers"] = dict(answers) if place == main else {}
        if named.get(food["label"]) is not None \
                and food["label"] not in labels[:place]:
            food["answers"]["pieces"] = named[food["label"]]


def count_pieces(grams, dish):
    if dish is None or not dish["unit"]:
        return None
    count = grams / dish["unit"]["grams"]
    return max(0.5, round(2 * count) / 2) if count < 2.75 else round(count)


def one_cup(dish, per100):
    grams = dish["portion_g"]
    return dict({key: per100[key] * grams / 100 for key in MACROS},
                grams=grams)
