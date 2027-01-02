from macromind_ai.infer.known import nearness
from macromind_ai.inside.firm import firm_parts
from macromind_ai.meal.pieces import add_up_parts
from macromind_ai.nutrition.alike import agreement
from macromind_ai.nutrition.named import one_cup


def fits(photo, dish, far):
    return not dish or photo["grams"] <= far * dish["portion_g"]


class Scale:
    def __init__(self, cfg, naming, models):
        self.cfg, self.naming = cfg, naming
        self.eyes, self.meals = models

    def weigh(self, food):
        for part in food["parts"]:
            part["label"] = food["label"]
            self._part(part)
        food["spots"] = [spot for part in food["parts"]
                         for spot in self.meals.pieces.spots(part)]
        first = food["parts"][0]
        food.update({key: first[key] for key in ("known", "dish", "sure")},
                    photo=add_up_parts(food["parts"]))

    def _part(self, food):
        label = food["label"]
        dish, usual = self.naming.dishes.get(label), self.naming.usual(label)
        chosen = label != food["top"][0]["label"]
        sure = chosen or self._agreed(food["top"])
        if dish and dish["drink"] and usual:
            food.update(known=True, sure=sure, dish=dish,
                        photo=one_cup(dish, usual))
            return
        photo = self.meals.weigh(food, dish, sure)
        known = bool(usual) and (chosen or nearness(
            self.eyes["model"], food["feature"], label)
            > self.cfg["meal"]["known"]) and (sure or fits(
                photo, dish, self.cfg["meal"]["far"]))
        about = label, usual if known else None, food["taken"]
        seen = food["seen"] if known else firm_parts(
            food["seen"], food["cells"], self.cfg["inside"]["firm"])
        food.update(known=known, sure=known and sure,
                    dish=dish if known else None,
                    photo=self.meals.values.fill(photo, about, seen))

    def _agreed(self, top):
        spec = self.cfg["app"]
        share, score = agreement(top, self.naming.dishes, spec["alike"])
        return share >= spec["confident"] and score >= spec["usual"]
