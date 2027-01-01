import math

import torch

from macromind_ai.feedback.calibration import read_weights, store_weight
from macromind_ai.meal.counted import by_pieces, is_counted
from macromind_ai.meal.estimate import (dish_trust, lean_on_table,
                                        read_photo)
from macromind_ai.meal.model import load_meal
from macromind_ai.meal.train import train_meal
from pieces import Pieces


class Meals:
    def __init__(self, cfg, device):
        self.cfg = cfg
        self.device = device
        self.model = load_meal(cfg["meal"]["model"], device)
        self.pieces = Pieces(cfg, device)

    def look(self, food, near, about):
        dish, per100 = about
        views = [torch.tensor(food[v], device=self.device)
                 for v in ("view", "full")]
        beside = self.cfg["meal"]["beside"] * math.log(food["rank"])
        photo = read_photo(self.model, views, food["share"], beside)
        food["raw"] = photo
        counted = self.pieces.weigh(food, dish, photo) if dish else None
        if counted:
            photo = counted
        elif is_counted(self.model, dish, food["label"]):
            photo = by_pieces(photo, dish["unit"]["grams"])
        trust = dish_trust(near, self.cfg["meal"]["known"])
        if per100 is None or trust == 0:
            return photo, False
        soft = self.cfg["meal"]["soft"]["macros"]
        return lean_on_table(photo, per100, trust, soft), True

    def calibrate(self, food, grams):
        store_weight(self.cfg, food, {
            "grams": grams, "predicted": round(food["photo"]["grams"]),
            "label": food["label"]})
        return self.stats()

    def retrain(self):
        train_meal(self.cfg)
        self.model = load_meal(self.cfg["meal"]["model"], self.device)

    def stats(self):
        rows = read_weights(self.cfg)
        errors = [abs(float(r["predicted"]) / float(r["grams"]) - 1)
                  for r in rows if r["predicted"]]
        return {"weighed": len(rows),
                "new_weights": len(rows) - self.model["calibration"],
                "weight_error": round(100 * sum(errors) / len(errors))
                if errors else None}
