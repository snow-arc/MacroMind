import numpy as np

from macromind_ai.infer.known import nearness
from macromind_ai.infer.look import load_eyes, load_model, see
from macromind_ai.infer.predictor import open_image
from macromind_ai.meal.parts import area_share
from macromind_ai.nutrition.alike import agreement
from macromind_ai.nutrition.named import one_cup
from macromind_ai.runtime import setup_device
from meals import Meals
from naming import Naming


class Reader:
    def __init__(self, cfg):
        self.cfg = cfg
        self.naming = Naming(cfg)
        self.device = setup_device(cfg)
        self.eyes = load_eyes(cfg, self.device)
        self.meals = Meals(cfg, self.device)

    def reload(self):
        self.eyes["model"] = load_model(self.cfg, self.device)

    def look(self, image_bytes, named=()):
        seen = see(self.eyes, open_image(image_bytes),
                   (self.cfg, self.naming.dishes), named)
        for food in seen["foods"]:
            food["top"] = [dict(self.naming.about(p["label"]), **p)
                           for p in food["top"]]
        foods = seen["foods"]
        shares = area_share(np.array([f["box"] for f in foods]).reshape(
            -1, 4), np.zeros(len(foods), int))
        for food, share in zip(foods, shares):
            food.update(full=seen["full"], share=float(share))
            self.weigh(food)
        return sorted(foods, key=lambda f: -f["photo"]["grams"])

    def weigh(self, food):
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
        food["sure"] = food["known"] and (chosen or self.agreed(food["top"]))

    def agreed(self, top):
        spec = self.cfg["app"]
        share, score = agreement(top, self.naming.dishes, spec["alike"])
        return share >= spec["confident"] and score >= spec["usual"]
