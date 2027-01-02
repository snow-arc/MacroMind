MACROS = ("protein", "carbs", "fat")


def clip(value, low, high):
    return min(max(value, low), high)


def pull(told, base, trust, band):
    told = clip(told, base / band, base * band)
    return base ** (1 - trust) * told ** trust


def scale(state, grams):
    ratio = grams / state["grams"]
    for key in MACROS:
        state[key] *= ratio
    state["inside"] = {part: value * ratio
                       for part, value in state["inside"].items()}
    state["grams"] = grams


def swap(state, change, row):
    part, old, new = change
    for key in MACROS:
        state[key] += (new - old) * row[key] / 100
    state["grams"] += new - old
    state["inside"][part] = new


def piece_grams(dish, spec):
    return dish.get("piece_g") or spec["proteins"][dish["protein"]]["piece_g"]
