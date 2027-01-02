from macromind_ai.inside.parts import PARTS


def _toppings(label, recipe, main, spec):
    sweet = recipe[PARTS.index("sugar")] >= spec["rules"]["sweet"]["sugar"]
    if sweet or recipe[PARTS.index("water")] >= spec["sauce"]:
        return ()
    if main in spec["moves"]:
        return spec["under"]
    return spec["moves"] if main in spec["bases"] \
        or label in spec["topped"] else ()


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
            "parts": _toppings(label, recipe, main, spec)}
