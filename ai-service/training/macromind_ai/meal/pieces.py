from macromind_ai.meal.estimate import MACROS

SUMS = ("grams", "pieces", *MACROS)


def gather(foods, dishes):
    groups = {}
    for place, food in enumerate(foods):
        dish = dishes.get(food["label"])
        apart = not dish or not dish["unit"]
        groups.setdefault((food["label"], place if apart else 0),
                          []).append(food)
    return [_as_one(group) for group in groups.values()]


def _as_one(group):
    first = group[0]
    return dict(first, parts=group, boxes=[food["box"] for food in group],
                chance=max(food.get("chance", 1.0) for food in group))


def add_up_parts(parts):
    photo = dict(parts[0]["photo"])
    for key in SUMS:
        if key in photo:
            photo[key] = sum(part["photo"].get(key, 0) for part in parts)
    inside = [part["photo"].get("inside", {}) for part in parts]
    photo["inside"] = {name: sum(one.get(name, 0.0) for one in inside)
                       for name in dict.fromkeys(
                           name for one in inside for name in one)}
    photo["beside"] = list(dict.fromkeys(
        name for part in parts for name in part["photo"].get("beside", ())))
    if "family" in photo:
        photo["family"] = max(part["photo"].get("family", 0)
                              for part in parts)
    return photo
