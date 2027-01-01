import numpy as np

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.infer.crop import load_detector
from macromind_ai.infer.familiar import local_odds
from macromind_ai.infer.known import nearness
from macromind_ai.infer.predictor import (embed_foods, load_head, open_image,
                                          top_k)
from macromind_ai.meal.parts import area_share
from macromind_ai.nutrition.named import one_cup
from macromind_ai.runtime import setup_device
from meals import Meals
from naming import Naming

NOT_FOOD = "not_food"


class Reader:
    def __init__(self, cfg):
        self.cfg = cfg
        self.naming = Naming(cfg)
        self.bundle = load_backbone(cfg["world"]["backbone"],
                                    setup_device(cfg), cfg["tune"]["model"])
        self.detector = load_detector(cfg["crop"], self.bundle["device"])
        self.meals = Meals(cfg, self.bundle["device"])
        self.reload()

    def reload(self):
        self.model = load_head(self.cfg["app"]["model"],
                               self.bundle["device"])
        self.model["odds"] = local_odds(self.model["classes"],
                                        self.cfg["familiar"])

    def look(self, image_bytes, named=()):
        seen = embed_foods(self.bundle, open_image(image_bytes), self.cfg,
                           self.detector)
        for food in seen["foods"]:
            food["top"] = [dict(self.naming.about(p["label"]), **p)
                           for p in top_k(self.model, food["feature"],
                                          self.cfg, named)]
            food["label"] = food["top"][0]["label"]
        foods = [f for f in seen["foods"] if f["label"] != NOT_FOOD]
        shares = area_share(np.array([f["box"] for f in foods]).reshape(
            -1, 4), np.zeros(len(foods), int))
        for food, share in zip(foods, shares):
            food.update(full=seen["full"], share=float(share))
            self.weigh(food)
        return sorted(foods, key=lambda f: -f["photo"]["grams"])

    def weigh(self, food):
        label, best = food["label"], food["top"][0]
        chosen = label != best["label"]
        near = 1.0 if chosen else nearness(self.model, food["feature"],
                                           label)
        dish, usual = self.naming.dishes.get(label), self.naming.usual(label)
        if dish and dish["drink"] and usual:
            food["photo"], food["known"] = one_cup(dish, usual), True
        else:
            food["photo"], food["known"] = self.meals.look(
                food, near, usual)
        food["dish"] = dish if food["known"] else None
        food["sure"] = food["known"] and (
            chosen or best["confidence"] >= self.cfg["app"]["confident"])
