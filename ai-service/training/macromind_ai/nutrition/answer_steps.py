from macromind_ai.nutrition.answer_math import piece_grams, pull, scale
from macromind_ai.nutrition.answer_parts import change_meat


def apply_portion(state, dish, answers, spec):
    people = 1 if dish is None or dish["drink"] \
        else answers.get("people", 1)
    if "size" not in answers and people == 1:
        return
    portion = state["grams"]
    if dish is not None:
        portion = dish["portion_g"] * people
    told = portion * spec["sizes"][answers.get("size", "normal")]
    several = people > 1
    scale(state, pull(told, state["grams"],
                      spec["trust"]["people" if several else "size"],
                      spec["people_band" if several else "band"]))


def apply_pieces(state, dish, answers, spec):
    count = answers.get("pieces")
    if dish is None:
        return False
    if dish["unit"]:
        if count is None:
            return False
        told = max(count * dish["unit"]["grams"], 1e-6)
        scale(state, told if state["counted"] or count == 0 else pull(
            told, state["grams"], spec["trust"]["pieces"],
            spec["unit_band"]))
        return True
    if not dish["protein"]:
        return False
    row = spec["proteins"][dish["protein"]]
    row = dict(row, piece_g=piece_grams(dish, spec))
    change_meat(state, row, count, spec)
    return count is not None


def apply_oil(state, level, spec):
    free = max(state["fat"] - state.get("meat_fat", 0.0), 0.0)
    more = free * (spec["oils"][level] ** spec["trust"]["oil"] - 1)
    if state["inside"]:
        oil = state["inside"].get("oil", 0.0)
        more = max(more, -oil)
        state["inside"]["oil"] = oil + more
    state["fat"] += more
    state["grams"] += more
