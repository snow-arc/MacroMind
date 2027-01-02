from macromind_ai.nutrition.answer_math import (piece_grams, pull, scale,
                                                swap)


def _inside(state, parts):
    found = {part: state["inside"].pop(part, 0.0) for part in parts}
    main, total = max(found, key=found.get), sum(found.values())
    state["inside"][main] = total
    return main, total


def change_meat(state, row, count, spec):
    part, meat = _inside(state, row["parts"])
    if count == 0 and meat > spec["mostly"] * state["grams"]:
        scale(state, 1e-6)
    elif count is not None:
        told = count * row["piece_g"]
        new = pull(told, max(meat, told / 2), spec["trust"]["pieces"],
                   spec["band"]) if count > 0 else 0.0
        swap(state, (part, meat, new), row)
    state["meat_fat"] = state["inside"][part] * row["fat"] / 100


def apply_cups(state, dish, answers, spec):
    cups = answers.get("cups")
    if dish is None or not dish["starch"] or cups is None:
        return False
    row = spec["starches"][dish["starch"]]
    part, starch = _inside(state, row["parts"])
    told = cups * row["cup_g"]
    new = pull(told, max(starch, told / 2), spec["trust"]["cups"],
               spec["band"]) if cups > 0 else 0.0
    swap(state, (part, starch, new), row)
    return True


def with_kind(dish, inside):
    found = {kind: inside.get(kind, 0) for kind in ("chicken", "meat")}
    if dish is None or dish["protein"] not in found \
            or not any(found.values()):
        return dish
    return dict(dish, protein=max(found, key=found.get))


def count_meat(inside, dish, spec):
    if dish is None or dish["unit"] or not dish["protein"]:
        return None
    grams = sum(inside.get(part, 0) for part in spec["proteins"][
        dish["protein"]]["parts"])
    return round(2 * grams / piece_grams(dish, spec)) / 2
