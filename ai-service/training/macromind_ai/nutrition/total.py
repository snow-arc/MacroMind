from macromind_ai.nutrition.answer_math import MACROS

SUMS = ("grams", "kcal", *MACROS)


def _digits(key):
    return 1 if key in MACROS else 0


def add_up(estimates, people, eaten=1):
    if not estimates:
        return None
    out = {key: round(sum(e[key] for e in estimates), _digits(key) or None)
           for key in SUMS}
    slack = sum((e["high"] - e["grams"]) ** 2 for e in estimates) ** 0.5
    out["low"] = max(0, round(out["grams"] - slack))
    out["high"] = round(out["grams"] + slack)
    out["per_person"] = {key: round(out[key] * eaten / people,
                                    None if key == "kcal" else 1)
                         for key in SUMS}
    return out
