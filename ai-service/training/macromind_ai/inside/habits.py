from macromind_ai.inside.parts import PARTS


def _toppings(label, recipe, main, spec):
    parts = {"grain"} if label in spec["over_rice"] else set()
    sweet = recipe[PARTS.index("sugar")] >= spec["rules"]["sweet"]["sugar"]
    if sweet or recipe[PARTS.index("water")] >= spec["sauce"]:
        return parts
    if main in spec["moves"]:
        return parts | set(spec["under"])
    if main in spec["bases"] or label in spec["topped"] \
            or label in spec["sides"]:
        return parts | set(spec["moves"])
    return parts


def habit_of(label, recipe, spec):
    main = PARTS[int(recipe.argmax())]
    limits = spec["open"]
    if label in spec["hides"]:
        limits = spec["wrapped"]
    elif recipe[PARTS.index("water")] >= spec["sauce"]:
        limits = spec["stew"]
    elif main in spec["wraps"] and label not in spec["topped"]:
        limits = spec["wrapped"]
    return {"limits": limits,
            "gain": spec["leaves"] if label in spec["light"] else 1,
            "least": spec["side_least"] if label in spec["sides"] else 0,
            "kinds": label in spec["kinds"],
            "parts": _toppings(label, recipe, main, spec)}
