from macromind_ai.infer.known import nearness
from macromind_ai.meal.pieces import add_up_parts
from macromind_ai.nutrition.alike import agreement
from macromind_ai.nutrition.named import one_cup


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
        label, best = food["label"], food["top"][0]
        chosen = label != best["label"]
        near = 1.0 if chosen else nearness(self.eyes["model"],
                                           food["feature"], label)
        dish, usual = self.naming.dishes.get(label), self.naming.usual(label)
        if dish and dish["drink"] and usual:
            food["photo"], food["known"] = one_cup(dish, usual), True
        else:
            food["photo"], food["known"] = self.meals.look(
                food, near, (dish, usual))
        food["dish"] = dish if food["known"] else None
        food["sure"] = food["known"] and (chosen or self._agreed(food["top"]))

    def _agreed(self, top):
        spec = self.cfg["app"]
        share, score = agreement(top, self.naming.dishes, spec["alike"])
        return share >= spec["confident"] and score >= spec["usual"]
