import numpy as np

from macromind_ai.infer.look import load_eyes, load_model, see
from macromind_ai.infer.predictor import open_image
from macromind_ai.meal.parts import area_share
from macromind_ai.meal.pieces import gather
from macromind_ai.runtime import setup_device
from meals import Meals
from naming import Naming
from scale import Scale


class Reader:
    def __init__(self, cfg):
        self.cfg = cfg
        self.naming = Naming(cfg)
        self.device = setup_device(cfg)
        self.eyes = load_eyes(cfg, self.device)
        self.meals = Meals(cfg, self.device)
        self.scale = Scale(cfg, self.naming, (self.eyes, self.meals))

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
            food.update(full=seen["full"], share=float(share),
                        rank=float(share / shares.max()))
        foods = gather(foods, self.naming.dishes)
        for food in foods:
            self.scale.weigh(food)
        return sorted(foods, key=lambda f: -f["photo"]["grams"])
