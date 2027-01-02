import numpy as np

from macromind_ai.infer.boxes import area
from macromind_ai.infer.look import load_eyes, load_model, see
from macromind_ai.infer.predictor import open_image
from macromind_ai.inside.gate import is_food
from macromind_ai.inside.values import main_part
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
        self.meals = Meals(cfg, self.device, self.eyes["inside"])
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
        shares = np.array([area(f["box"]) * f.get("free", 1.0)
                           for f in foods])
        shares = shares / max(shares.sum(), 1e-9)
        for food, share in zip(foods, shares):
            food.update(full=seen["full"], share=float(share),
                        rank=float(share / shares.max()))
        foods = gather(foods, self.naming.dishes)
        mains = [main_part(self.meals.values.recipes, f["label"])
                 for f in foods]
        for place, food in enumerate(foods):
            for part in food["parts"]:
                part["taken"] = mains[:place] + mains[place + 1:]
            self.scale.weigh(food)
        return sorted((food for food in foods
                       if is_food(food, self.cfg["inside"])),
                      key=lambda food: -food["photo"]["grams"])
