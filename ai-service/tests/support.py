import itertools
import sys
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "training"))
SETTINGS = HERE / "training" / "configs" / "default.toml"
SETTINGS_ALL = tomllib.loads(SETTINGS.read_text(encoding="utf-8"))
SPEC = SETTINGS_ALL["answers"]
FIELDS = ("size", "pieces", "cups", "oil", "people")
ALL = {"size": "large", "pieces": 2.5, "cups": 1.0, "oil": "high",
       "people": 3}
INSIDE = {"grain": 150.0, "chicken": 80.0, "vegetables": 150.0,
          "oil": 8.0}
PHOTO = {"grams": 400.0, "protein": 30.0, "carbs": 50.0, "fat": 15.0,
         "inside": INSIDE}
NUMBERS = ("grams", "low", "high", "kcal", "protein", "carbs", "fat")


def dish(protein=None, starch=None, unit=None):
    if unit is not None:
        unit = {"ar": "حبة فلافل", "en": "falafel ball", "grams": unit}
    return {"portion_g": 350, "unit": unit, "protein": protein,
            "starch": starch, "drink": False}


DISHES = {"mixed": dish("chicken", "rice"), "meat": dish("meat"),
          "egg": dish("egg", "couscous"), "fish": dish("fish", "bulgur"),
          "unit": dish(unit=17), "pasta": dish(starch="pasta"),
          "plain": dish(), "none": None}


def subsets():
    for size in range(len(FIELDS) + 1):
        for names in itertools.combinations(FIELDS, size):
            yield {name: ALL[name] for name in names}


def photos(count):
    import random
    rng = random.Random(7)
    for _ in range(count):
        grams = rng.uniform(10, 2000)
        yield {"grams": grams, "protein": grams * rng.uniform(0, 0.3),
               "carbs": grams * rng.uniform(0, 0.6),
               "fat": grams * rng.uniform(0, 0.3)}


def run(scope):
    names = [n for n in scope if n.startswith("test_")]
    for name in names:
        scope[name]()
    print(f"{len(names)} passed")
