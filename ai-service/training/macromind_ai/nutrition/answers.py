from macromind_ai.nutrition.answer_math import MACROS, scale
from macromind_ai.nutrition.answer_parts import apply_cups
from macromind_ai.nutrition.answer_steps import (apply_oil, apply_pieces,
                                                 apply_portion)


def adjust(photo, dish, answers, spec):
    state, used = solve(photo, dish, answers, spec)
    spread = spec["known_spread"] if "grams" in used else [
        s for n, s in spec["spreads"] if len(used) >= n][-1]
    return _totals(state, spread), used


def solve(photo, dish, answers, spec):
    state = {key: float(photo[key]) for key in ("grams", *MACROS)}
    state["grams"] = max(state["grams"], 1e-6)
    state["counted"] = bool(photo.get("counted"))
    state["inside"] = dict(photo.get("inside", {}))
    apply_portion(state, dish, answers, spec)
    used = ["size"] if "size" in answers else []
    if apply_pieces(state, dish, answers, spec):
        used.append("pieces")
    if apply_cups(state, dish, answers, spec):
        used.append("cups")
    if "oil" in answers:
        apply_oil(state, answers["oil"], spec)
        used.append("oil")
    if "people" in answers:
        used.append("people")
    if "grams" in answers:
        scale(state, answers["grams"])
        used.append("grams")
    state["grams"] = max(state["grams"], float(spec["minimum"]))
    for key in MACROS:
        state[key] = max(state[key], 0.0)
    whole = sum(state[key] for key in MACROS)
    for key in MACROS:
        state[key] *= min(1.0, state["grams"] / max(whole, 1e-9))
    return state, used


def _kcal(state):
    return 4 * state["protein"] + 4 * state["carbs"] + 9 * state["fat"]


def _totals(state, spread):
    grams = state["grams"]
    out = {"grams": round(grams), "low": round(grams * (1 - spread)),
           "high": round(grams * (1 + spread)), "kcal": round(_kcal(state))}
    out.update({key: round(state[key], 1) for key in MACROS})
    return dict(out, inside=state["inside"])
