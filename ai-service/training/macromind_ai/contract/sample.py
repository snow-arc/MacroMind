import json

WIDE = 88
TOKEN = "3b07b02e75694eec8dd4de294220e4f6"


def compact(value, level=0):
    pad, flat = "  " * level, json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or len(flat) + len(pad) < WIDE:
        return flat
    if isinstance(value, dict):
        rows = ["%s  %s: %s" % (pad, json.dumps(key), compact(
            part, level + 1)) for key, part in value.items()]
        return "{\n" + ",\n".join(rows) + "\n" + pad + "}"
    rows = [pad + "  " + compact(part, level + 1) for part in value]
    return "[\n" + ",\n".join(rows) + "\n" + pad + "]"


def shorten(reply):
    reply = dict(reply, token=TOKEN)
    for food in reply["foods"]:
        food["predictions"] = food["predictions"][:1]
        if "spots" in food:
            food["spots"] = food["spots"][:2]
        for view in food.get("where", []):
            shown = [cell for cell in view["cells"] if cell][:2]
            view["cells"] = ["", *shown]
        for asked in food["questions"]:
            if "choices" in asked:
                asked["choices"] = asked["choices"][:1]
    return reply


def put_block(text, heading, block):
    start = text.index("```json\n", text.index(heading)) + len("```json\n")
    return text[:start] + block + "\n" + text[text.index("```", start):]


def foods_page(foods):
    lines = ["# Supported foods", "", "%d foods and drinks. `label` is the "
             "value the API uses, and the values are for 100 g." % len(foods),
             "", "| label | Arabic name | kcal | protein | carbs | fat | "
             "usual portion | counted by |", "|---" * 8 + "|"]
    for food in sorted(foods, key=lambda f: f["label"]):
        facts, unit = food.get("nutrition"), food.get("unit")
        values = facts["per100"] if facts else {}
        cells = [food["label"], food["name"], *(
            "%g" % values[key] if facts else "" for key in (
                "kcal", "protein", "carbs", "fat")),
            "%g g" % food["portion_g"] if food.get("portion_g") else "",
            "%s (%g g)" % (unit["en"], unit["grams"]) if unit else ""]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
