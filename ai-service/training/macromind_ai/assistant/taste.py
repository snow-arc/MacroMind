import math


SWEET = {"sugar", "fruit"}


def is_dessert(tags):
    return tags["meals"] == ["snack"] and bool(SWEET & set(tags["groups"]))


def meal_of(wants):
    return "snack" if "sweet" in wants.get("wish", []) else wants.get("meal")


def aim(wants, spec):
    if wants.get("aim_kcal"):
        return wants["aim_kcal"]
    best = spec["aim"][meal_of(wants) or "any"]
    for wish, turn in spec["turn"].items():
        best *= turn if wish in wants.get("wish", []) else 1
    return min(best, wants.get("most_kcal") or best)


def taste(pantry, labels, value):
    tags = [pantry.tags[label] for label in labels]
    return {
        "light": 1.5 - value["fat"] / 15,
        "protein": 400 * value["protein"] / max(value["kcal"], 150) / 20 - 1,
        "low_carb": 1 - value["carbs"] / 30,
        "filling": max(t["filling"] for t in tags) - 2 + len(labels) / 4,
        "cook": -1.0 if any(t["quick"] for t in tags[:1]) else 1.0,
        "quick": 1.0 if all(t["quick"] for t in tags) else -1.0,
        "cheap": 1.0 if all(t["cheap"] for t in tags) else -1.0,
        "sweet": 2.0 if is_dessert(tags[0]) else -1.0}


def score(pantry, option, wants, spec):
    labels, value = option
    liked, wish = taste(pantry, labels, value), wants.get("wish", [])
    total = sum(max(-2.0, min(2.0, liked.get(w, 0.0))) for w in wish)
    if "sweet" not in wish:
        total -= spec["sweet_cost"] * ("sugar" in pantry.groups(labels))
    away = math.log(max(value["kcal"], 1) / aim(wants, spec))
    return total - spec["aim_cost"] * abs(away) + spec["pair_bonus"] * (
        len(labels) > 1)
