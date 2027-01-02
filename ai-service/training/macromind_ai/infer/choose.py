from macromind_ai.infer.foods import area, shared


def _is_meal(dish):
    return bool(dish and dish["protein"] and dish["starch"])


def _again(food, kept, dish, spec):
    least = spec["nested"] if dish and dish["unit"] else spec["twice"]
    return any(one["label"] == food["label"] and shared(
        one["box"], food["box"]) >= least for one in kept)


def one_each(foods, dishes, spec):
    kept, nested = [], spec["nested"]
    for food in sorted(foods, key=lambda f: -f["score"]):
        if not _again(food, kept, dishes.get(food["label"]), spec):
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
