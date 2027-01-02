from macromind_ai.infer.boxes import area, shared, tables


def _is_meal(dish):
    return bool(dish and dish["protein"] and dish["starch"])


def _again(food, kept, dish, spec):
    least = spec["nested"] if dish and dish["unit"] else spec["twice"]
    return any(one["label"] == food["label"] and shared(
        one["box"], food["box"]) >= least for one in kept)


def is_clear(food, spec):
    top = food["top"][0]
    return top["confidence"] >= spec["confident"] \
        and top["score"] >= spec["usual"] * top["usual"]


def one_each(foods, dishes, cfg):
    spec, kept = cfg["crop"], []
    nested, whole = spec["nested"], tables([f["box"] for f in foods], spec)
    foods = [f for k, f in enumerate(foods)
             if is_clear(f, cfg["app"]) or not (
                 k in whole or f.get("shared"))]
    for food in sorted(foods, key=lambda f: -f["score"]):
        if not _again(food, kept, dishes.get(food["label"]), spec):
            kept.append(food)
    meals = [f for f in kept if _is_meal(dishes.get(f["label"]))
             and "free" not in f]
    return [f for f in kept if (dishes.get(f["label"]) or {}).get("drink")
            or not any(area(m["box"]) > area(f["box"]) and shared(
                m["box"], f["box"]) >= nested for m in meals)]


def worth_showing(foods, cfg):
    spec, sizes = cfg["app"], [area(food["box"]) for food in foods]
    least = cfg["crop"]["side"] * max(sizes, default=0)
    return [food for food, size in zip(foods, sizes)
            if size >= least or is_clear(food, spec)]
