import os
import tomllib

from macromind_ai.config import CONFIG_DIR
from macromind_ai.inside.parts import MACROS, as_grams, read_recipes

SUMS = ("grams", "kcal", *MACROS)


def read_config(name, key):
    with open(os.path.join(CONFIG_DIR, name), "rb") as fh:
        return tomllib.load(fh)[key]


class Pantry:
    def __init__(self, cfg, table, dishes):
        spec = cfg["assistant"]
        self.table, self.dishes = table, dishes
        self.recipes = read_recipes(cfg["inside"])
        self.tags = {label: tags for label, tags in read_config(
            spec["tags"], "tags").items() if label in table
            and label in dishes}
        self.ideas = [idea for idea in read_config(spec["ideas"], "ideas")
                      if all(label in self.tags for label in idea["foods"])]

    def values(self, label, share=1.0):
        per100 = self.table[label]["per100"]
        grams = self.dishes[label]["portion_g"] * share
        out = {key: per100[key] * grams / 100 for key in MACROS}
        out["inside"] = as_grams(self.recipes.get(label, ()), grams, 0.01)
        return dict(out, grams=grams, kcal=4 * out["protein"]
                    + 4 * out["carbs"] + 9 * out["fat"])

    def total(self, labels, share=1.0):
        parts = [self.values(label, share) for label in labels]
        return {key: sum(part[key] for part in parts) for key in SUMS}

    def groups(self, labels):
        return {g for label in labels for g in self.tags[label]["groups"]}
