def answers_now(memory):
    return memory.given.model_dump(exclude_none=True), {
        "pieces": dict(memory.counts), "grams": dict(memory.weights)}


def as_text(value):
    return value if isinstance(value, str) else f"{value:g}"


def removals(labels):
    return [{"old": label, "label": "not_food", "answers": {}}
            for label in labels]


def changes_of(memory, before, renamed):
    given, counts = before
    seen, rows = memory.pictured.foods, {}
    old = {renamed[1]: renamed[0]} if renamed else {}

    def row(label):
        name = old.get(label, label)
        name = name if name in seen else seen[0]
        return rows.setdefault(name, {
            "old": name, "label": renamed[1] if renamed and name
            == renamed[0] else name, "answers": {}})["answers"]

    if not seen:
        return []
    if renamed and renamed[0] in seen:
        row(renamed[1])
    for field, now in answers_now(memory)[1].items():
        for label, value in now.items():
            if counts[field].get(label) != value \
                    and old.get(label, label) in seen:
                row(label)[field] = as_text(value)
    fresh = {key: as_text(value) for key, value in answers_now(memory)[
        0].items() if given.get(key) != value}
    if fresh:
        row(next(iter(memory.about or memory.foods), seen[0])).update(fresh)
    return list(rows.values())


def wrong_food(memory, slots):
    labels, here = slots.get("foods", []), memory.foods
    seen = [x for x in labels if memory.pictured and x in here]
    asked = memory.about[:1] if memory.asked == "food" else []
    old = [x for x in (*slots.get("denied", []), *seen, *asked)
           if x in here] or here[:1]
    return old, [x for x in labels if x not in seen]
