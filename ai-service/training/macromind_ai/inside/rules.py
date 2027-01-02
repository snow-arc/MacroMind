import numpy as np

from macromind_ai.inside.parts import PARTS, SEEN, read_recipes
from macromind_ai.nutrition.dishes import load_dishes

CLASSES = ("none",) + SEEN


def _main(seen, spec):
    best = int(seen.argmax())
    alone = seen[best] >= spec["alone"] * seen.sum() > 0
    return SEEN[best] if alone else None


def rule(label, recipe, drink, spec):
    may = set(spec["always"]) | {
        part for part, share in zip(SEEN, recipe) if share >= spec["least"]}
    main, sweet = _main(recipe[:len(SEEN)], spec), spec["sweet"]
    if drink:
        may, main = may | set(spec["drinks"]), "drink"
    elif label in spec["main"]:
        main = spec["main"][label]
        may.add(main)
    elif recipe[PARTS.index("sugar")] >= sweet["sugar"] \
            or label in sweet["labels"]:
        may |= set(sweet["parts"])
        main = None if main in ("fruit", "nuts") else "sweets"
    if label in spec["either"]:
        may |= {"meat", "chicken"}
    return np.array([name in may for name in CLASSES], np.float32), \
        CLASSES.index(main) if main else -1


def read_rules(cfg, classes):
    recipes, dishes = read_recipes(cfg["inside"]), load_dishes(cfg)
    anything = np.ones(len(CLASSES), np.float32), -1
    found = [rule(label, recipes[label], dishes.get(label, {}).get("drink"),
                  cfg["inside"]["rules"]) if label in recipes else anything
             for label in classes]
    return np.stack([allowed for allowed, _ in found]), \
        np.array([main for _, main in found])
