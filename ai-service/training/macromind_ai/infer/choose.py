from macromind_ai.infer.foods import area, shared


def _is_meal(dish):
    return bool(dish and dish["protein"] and dish["starch"])


def one_each(foods, dishes, nested):
    kept = []
    for food in sorted(foods, key=lambda f: -f["score"]):
        if not any(k["label"] == food["label"] and shared(
                k["box"], food["box"]) >= nested for k in kept):
            kept.append(food)
    meals = [f for f in kept if _is_meal(dishes.get(f["label"]))]
    return [f for f in kept if (dishes.get(f["label"]) or {}).get("drink")
            or not any(area(m["box"]) > area(f["box"]) and shared(
                m["box"], f["box"]) >= nested for m in meals)]


def worth_showing(foods, cfg):
    spec, sizes = cfg["app"], [area(food["box"]) for food in foods]
    least = cfg["crop"]["side"] * max(sizes, default=0)
    return [food for food, size in zip(foods, sizes) if size >= least
            or food["top"][0]["confidence"] >= spec["confident"]
            and food["top"][0]["score"] >= spec["usual"]
            * food["top"][0]["usual"]]
