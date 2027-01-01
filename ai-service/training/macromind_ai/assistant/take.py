KINDS = {"chicken": "chicken", "meat": "meat", "fish": "fish", "egg": "eggs",
         "shrimp": "fish"}
LOOSE = {"chicken_pieces": "chicken", "beef_pieces": "meat"}
STARCH = {"أرز": "rice", "brown_rice": "rice", "yellow_rice": "rice",
          "vermicelli_rice": "rice", "plain_spaghetti": "pasta",
          "plain_short_pasta": "pasta", "bulgur": "bulgur"}


def same_food(desk, memory, label):
    kind, starch = LOOSE.get(label), STARCH.get(label)
    for food in memory.foods if starch and label not in memory.foods else ():
        if desk.pantry.dishes[food]["starch"] == starch:
            return food
    for food in memory.foods if kind else ():
        if desk.pantry.dishes[food]["protein"] == kind \
                or kind in desk.pantry.tags[food]["groups"]:
            return food
    return label


def _given(desk, memory, slots):
    limits, noted = desk.cfg["answers"]["limits"], []
    for field in ("people", "eaten", "size", "cups", "oil"):
        value = slots.get(field)
        if not value:
            continue
        if field in limits:
            value = min(value, limits[field])
        value = max(1, int(value)) if field == "people" else value
        setattr(memory.given, field, value)
        noted.append(desk.say.answer(field, value))
    return noted


def _without(desk, memory, slots):
    noted = []
    for label in memory.foods:
        kind = desk.pantry.dishes[label]["protein"]
        if kind and KINDS[kind] in slots.get("avoid", []):
            memory.counts[label] = 0.0
            noted.append(desk.say.texts["without"][kind])
    return noted


def _cups(desk, slots):
    label = slots.get("cups_of")
    unit = desk.pantry.dishes[label]["unit"] if label else None
    if unit and unit["en"] == "cup":
        slots.setdefault("counts", {})[label] = slots.pop("cups")


def take_amounts(desk, memory, slots):
    _cups(desk, slots)
    most, noted = desk.cfg["answers"]["limits"]["pieces"], []
    counts = dict(slots.get("counts", {}))
    if slots.get("count") is not None:
        owner = slots.get("count_of") or next(iter(memory.foods), None)
        counts[owner] = slots["count"]
    for label, count in counts.items():
        if label in memory.foods and count <= most:
            memory.counts[label] = count
            noted.append(desk.say.answer("pieces", count))
    for label, grams in slots.get("weights", {}).items():
        label = label or next(iter(memory.foods), None)
        if label in memory.foods and grams <= desk.cfg["answers"][
                "limits"]["grams"]:
            memory.weights[label] = grams
            noted.append(desk.say.answer("grams", grams))
    return noted + _without(desk, memory, slots) + _given(
        desk, memory, slots)
