import numpy as np

from macromind_ai.inside.habits import habit_of
from macromind_ai.inside.parts import (MACROS, PARTS, as_grams, read_facts,
                                       read_recipes)
from macromind_ai.inside.recipe import changed


def own_facts(recipe, told, facts):
    made = recipe @ facts
    scale = np.clip(told / np.maximum(made, 0.1), 0, 3)
    return facts * scale + (told - made * scale)


class Values:
    def __init__(self, cfg, saved):
        self.spec = cfg["inside"]
        self.facts = read_facts(self.spec)
        self.recipes = read_recipes(self.spec)
        self.usual = saved["usual"] if saved else {}
        self.weight = saved["weight"] if saved else None

    def _from_photo(self, seen):
        mix = np.append(seen * self.weight, np.zeros(
            len(PARTS) - len(seen)))
        mix = mix / max(mix.sum(), 1e-9)
        return mix, mix @ self.facts

    def _from_table(self, about, seen):
        label, per100, taken = about
        told = np.array([per100[key] for key in MACROS])
        recipe = self.recipes.get(label)
        if recipe is None or seen is None or label not in self.usual:
            return np.zeros(len(PARTS)) if recipe is None else recipe, told
        kept, added = changed(recipe, seen, self.usual[label], (
            self.spec, taken, habit_of(label, recipe, self.spec)))
        whole = max(kept.sum() + added.sum(), 1e-9)
        values = kept @ own_facts(recipe, told, self.facts) \
            + added @ self.facts
        return (kept + added) / whole, np.maximum(values / whole, 0)

    def main_part(self, label):
        recipe = self.recipes.get(label)
        return None if recipe is None else PARTS[int(recipe.argmax())]

    def fill(self, photo, about, seen):
        if about[1] is None and seen is None:
            return dict(photo, inside={})
        mix, values = self._from_photo(seen) if about[1] is None \
            else self._from_table(about, seen)
        grams = photo["grams"]
        return dict(photo, inside=as_grams(mix, grams, self.spec["least"]),
                    **{key: float(value * grams / 100)
                       for key, value in zip(MACROS, values)})
