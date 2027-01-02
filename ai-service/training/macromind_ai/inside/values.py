import numpy as np

from macromind_ai.inside.greasy import OIL, move_oil, wanted_fat
from macromind_ai.inside.habits import habit_of
from macromind_ai.inside.parts import (MACROS, PARTS, SEEN, as_grams,
                                       read_facts, read_recipes)
from macromind_ai.inside.recipe import changed


def own_facts(recipe, told, facts):
    made = recipe @ facts
    scale = np.clip(told / np.maximum(made, 0.1), 0, 3)
    return facts * scale + (told - made * scale)


def seen_mix(seen, weight, taken, least):
    mine = np.array([part not in taken for part in SEEN])
    if seen[mine].sum() >= least:
        seen = np.where(mine, seen, 0)
    mix = np.append(seen * weight, np.zeros(len(PARTS) - len(seen)))
    return mix / max(mix.sum(), 1e-9)


def main_part(recipes, label):
    recipe = recipes.get(label)
    return None if recipe is None else PARTS[int(recipe.argmax())]


class Values:
    def __init__(self, cfg, saved):
        self.spec = cfg["inside"]
        self.facts = read_facts(self.spec)
        self.recipes = read_recipes(self.spec)
        self.usual = saved["usual"] if saved else {}
        self.fat = saved.get("fat", {}) if saved else {}
        self.weight = saved["weight"] if saved else None

    def _from_table(self, about, seen):
        label, per100, taken = about
        told = np.array([per100[key] for key in MACROS])
        recipe = self.recipes.get(label)
        if recipe is None or seen is None or label not in self.usual:
            return np.zeros(len(PARTS)) if recipe is None else recipe, \
                told, np.zeros(len(PARTS))
        kept, added = changed(recipe, seen, self.usual[label], (
            self.spec, taken, habit_of(label, recipe, self.spec)))
        values = kept @ own_facts(recipe, told, self.facts) \
            + added @ self.facts
        return kept + added, np.maximum(values, 0), added

    def _greasy(self, made, about, guess):
        label, per100, _ = about
        if per100 is not None and (label not in self.fat
                                   or made[0][OIL] < self.spec["oily"]):
            return made
        usual = None if per100 is None else self.fat[label]
        return move_oil(*made, wanted_fat(made[1][2], guess, usual,
                                          self.spec))

    def _made(self, about, seen):
        if about[1] is not None:
            return self._from_table(about, seen)
        mix = seen_mix(seen, self.weight, about[2], self.spec["own"])
        return mix, mix @ self.facts, np.zeros(len(PARTS))

    def fill(self, photo, about, seen):
        if about[1] is None and seen is None:
            return dict(photo, inside={})
        grams, (*made, added) = photo["grams"], self._made(about, seen)
        mix, values = self._greasy(made, about, 100 * photo["fat"] / grams) \
            if photo.get("fat") and grams > 0 else made
        beside = [part for part, share in zip(PARTS, added)
                  if share >= self.spec["worth_saying"]]
        return dict(photo, inside=as_grams(mix, grams, self.spec["least"]),
                    beside=beside,
                    **{key: float(value * grams / 100)
                       for key, value in zip(MACROS, values)})
