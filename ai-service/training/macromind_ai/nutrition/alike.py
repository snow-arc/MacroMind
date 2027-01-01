import math

KINDS = ("protein", "starch")


def _kcal(guess):
    nutrition = guess["nutrition"]
    return nutrition["per100"]["kcal"] if nutrition else 0


def _alike(first, other, near):
    (a, dish_a), (b, dish_b) = first, other
    if not (dish_a and dish_b and _kcal(a) and _kcal(b)):
        return False
    kinds = [dish_a[key] for key in KINDS]
    return any(kinds) and kinds == [dish_b[key] for key in KINDS] \
        and bool(dish_a["unit"]) == bool(dish_b["unit"]) \
        and abs(_kcal(b) / _kcal(a) - 1) <= near


def agreement(guesses, dishes, near):
    pairs = [(guess, dishes.get(guess["label"])) for guess in guesses]
    same = [guess for place, (guess, dish) in enumerate(pairs)
            if not place or _alike(pairs[0], (guess, dish), near)]
    score = math.log(sum(math.exp(guess["score"]) for guess in same))
    return sum(guess["confidence"] for guess in same), \
        score / guesses[0]["usual"]
