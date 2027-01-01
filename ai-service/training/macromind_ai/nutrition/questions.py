from macromind_ai.nutrition.answer_math import piece_grams
from macromind_ai.nutrition.question_items import choices, number


def meal_questions(spec):
    return [number("people", spec["texts"]["people"],
                   spec["limits"]["people"])]


def questions(dish, spec):
    texts = spec["texts"]
    if dish is not None and dish["drink"]:
        return [_pieces(dish, spec)]
    found = [_size(dish, spec),
             _pieces(dish, spec), _cups(dish, spec),
             choices("oil", texts["oil"], spec["oils"], texts["oils"])]
    return [item for item in found if item is not None]


def _size(dish, spec):
    texts = spec["texts"]
    text = texts["size_unknown"]
    if dish is not None:
        if dish["unit"]:
            return None
        text = texts["size"].format(grams=f"{dish['portion_g']:g}")
    return choices("size", text, spec["sizes"], texts["sizes"])


def _pieces(dish, spec):
    if dish is None or not (dish["unit"] or dish["protein"]):
        return None
    if dish["unit"]:
        text = spec["texts"]["cup" if dish["drink"] else "unit"].format(
            unit=dish["unit"]["ar"], grams=f"{dish['unit']['grams']:g}")
    else:
        text = spec["texts"]["pieces"][dish["protein"]].format(
            grams=f"{piece_grams(dish, spec):g}")
    return number("pieces", text, spec["limits"]["pieces"])


def _cups(dish, spec):
    if dish is None or not dish["starch"]:
        return None
    kind = dish["starch"]
    text = spec["texts"]["cups"][kind].format(
        grams=f"{spec['starches'][kind]['cup_g']:g}")
    return number("cups", text, spec["limits"]["cups"])
