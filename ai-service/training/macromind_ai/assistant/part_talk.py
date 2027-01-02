from macromind_ai.assistant.arabic import bare
from macromind_ai.inside.parts import PARTS
from macromind_ai.inside.show import what_is_inside

WORDS = {word: part for part, words in {
    "grain": "رز ارز برغل فريكه كسكس", "meat": "لحم لحمه",
    "chicken": "دجاج جاج فراخ", "fish": "سمك روبيان جمبري",
    "egg": "بيض", "bread": "خبز عجين", "vegetables": "خضار خضره خضروات",
    "oil": "زيت سمن سمنه دهن", "sugar": "سكر", "nuts": "مكسرات",
    "dairy": "لبن جبنه جميد", "pasta": "معكرونه",
    "potato": "بطاطا"}.items() for word in words.split()}
BEFORE = frozenset("كم قديش غرام غ وين قد فيها فيه كميه وزن".split())
ALONE = 0.8


def asked_part(items, memory, slots):
    asks = any(word in BEFORE for word in items[:2])
    for before, word in zip(items, items[1:]):
        part = WORDS.get(bare(word)) if not word.startswith("بال") else None
        if asks and part and before in BEFORE:
            return part if memory.pictured or slots.get("foods") \
                or memory.about else None
    return None


def _dish(desk, memory, slots):
    for label in [*slots.get("foods", []), *memory.about, *memory.foods]:
        recipe = desk.pantry.recipes.get(label)
        if recipe is not None and recipe.max() < ALONE:
            return label
    return None


def _seen(desk, memory, part):
    grams = sum(row.grams for row in memory.pictured.inside
                if row.part == part)
    return desk.say.pick("part_seen" if grams >= 1 else "part_not_seen",
                         value=round(grams), part=_name(desk, part))


def _name(desk, part):
    names = desk.cfg["inside"]["names"]
    return names["rice"] if part == "grain" else names[part]


def part_of(desk, memory, slots):
    part, dish = slots["part"], _dish(desk, memory, slots)
    seen = memory.pictured
    if seen and seen.inside and (not slots.get("foods")
                                 or dish in seen.foods):
        return desk.reply(memory, _seen(desk, memory, part))
    if not dish or part not in PARTS:
        return desk.reply(memory, desk.say.pick("which_food"))
    value = desk.pantry.values(dish)
    found = {row["part"]: row["grams"] for row in what_is_inside(
        value, desk.pantry.dishes[dish], desk.cfg["inside"])}
    memory.about, memory.topic = [dish], "values"
    return desk.reply(memory, desk.say.pick(
        "part_of" if part in found else "no_part", value=found.get(part, 0),
        name=desk.say.show(dish), grams=round(value["grams"]),
        part=_name(desk, part)))
