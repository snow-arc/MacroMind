from macromind_ai.nutrition.answer_math import (clip, piece_grams, pull,
                                          scale, swap)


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
        if count == 0:
            scale(state, 1e-6)
            return True
        scale(state, pull(count * dish["unit"]["grams"], state["grams"],
                          spec["trust"]["pieces"], spec["unit_band"]))
        return True
    if not dish["protein"]:
        return False
    row = spec["proteins"][dish["protein"]]
    row = dict(row, piece_g=piece_grams(dish, spec))
    _apply_meat(state, row, count, spec)
    return count is not None


def _apply_meat(state, row, count, spec):
    grams = state["grams"]
    meat = clip(spec["meat_share"] * state["protein"] * 100 / row["protein"],
                0.05 * grams, 0.8 * grams)
    if count is not None:
        new = 0.0
        if count > 0:
            new = pull(count * row["piece_g"], meat, spec["trust"]["pieces"],
                       spec["band"])
        swap(state, meat, new, row)
        meat = new
    state["meat_fat"] = meat * row["fat"] / 100


def apply_cups(state, dish, answers, spec):
    cups = answers.get("cups")
    if dish is None or not dish["starch"] or cups is None:
        return False
    row = spec["starches"][dish["starch"]]
    starch = min(spec["starch_share"] * state["carbs"] * 100 / row["carbs"],
                 0.9 * state["grams"])
    if starch < 5 and cups == 0:
        return True
    starch = max(starch, 5.0)
    new = pull(cups * row["cup_g"], starch, spec["trust"]["cups"],
               spec["band"])
    swap(state, starch, new, row)
    return True


def apply_oil(state, level, spec):
    free = max(state["fat"] - state.get("meat_fat", 0.0), 0.0)
    state["fat"] += free * (spec["oils"][level] ** spec["trust"]["oil"] - 1)
