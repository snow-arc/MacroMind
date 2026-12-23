import os
import shutil
import time
import uuid
from collections import OrderedDict

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.data.names import display, load_names, resolve_label
from macromind_ai.data.world import load_world
from macromind_ai.feedback.store import read_log, store_answer
from macromind_ai.infer.crop import load_detector
from macromind_ai.infer.predictor import embed_pair, load_head, top_k
from macromind_ai.nutrition.lookup import for_dish, load_table
from macromind_ai.runtime import setup_device
from macromind_ai.train.export import save_model
from macromind_ai.train.head import fit_head
from portion import Portions


class Service:
    def __init__(self, cfg):
        self.cfg = cfg
        self.names = load_names(cfg)
        self.nutrition = load_table(cfg)
        self.bundle = load_backbone(cfg["world"]["backbone"],
                                    setup_device(cfg), cfg["tune"]["model"])
        self.model = load_head(cfg["app"]["model"], self.bundle["device"])
        self.portions = Portions(cfg, self.bundle["device"])
        self.detector = load_detector(cfg["crop"], self.bundle["device"])
        self.pending = OrderedDict()

    def predict(self, image_bytes):
        feature, square, box = embed_pair(self.bundle, image_bytes, self.cfg,
                                          self.detector)
        top = [dict(p, name=display(self.names, p["label"]),
                    nutrition=for_dish(self.nutrition, p["label"]))
               for p in top_k(self.model, feature, self.cfg,
                              self.cfg["app"]["top_k"])]
        token = uuid.uuid4().hex
        portion = self.portions.estimate(square)
        self.pending[token] = {"bytes": image_bytes, "feature": feature[0],
                               "square": square, "top": top,
                               "portion": portion}
        while len(self.pending) > self.cfg["app"]["pending"]:
            self.pending.popitem(last=False)
        return {"token": token, "predictions": top, "portion": portion,
                "box": None if top[0]["label"] == "not_food" else box,
                "confident": top[0]["confidence"] >= self.cfg["app"]
                ["confident"]}

    def feedback(self, token, label):
        item = self.pending[token]
        if item.get("answered"):
            raise KeyError(token)
        item["answered"] = True
        label = resolve_label(self.names, label)
        best = item["top"][0]
        store_answer(self.cfg, item["bytes"], item["feature"], {
            "label": label, "predicted": best["label"],
            "confidence": round(best["confidence"], 4)})
        return dict(self.stats(), name=display(self.names, label),
                    nutrition=for_dish(self.nutrition, label))

    def retrain(self):
        app = self.cfg["app"]
        world = load_world(self.cfg, self.cfg["world"]["backbone"])
        rows = (world["split"] != "test").nonzero()[0]
        model = fit_head(world["features"][rows], world["labels"][rows],
                         len(world["classes"]), self.cfg)
        model["feedback_count"] = int((world["source"] == "feedback").sum())
        os.makedirs(app["history"], exist_ok=True)
        shutil.copyfile(app["model"], os.path.join(
            app["history"], time.strftime("%Y%m%d-%H%M%S") + ".pt"))
        save_model(app["model"], model, world["classes"], self.cfg)
        self.model = load_head(app["model"], self.bundle["device"])
        self.portions.retrain()
        return self.stats()

    def stats(self):
        rows = read_log(self.cfg)
        hits = sum(1 for row in rows if row["predicted"] == row["label"])
        return dict(self.portions.stats(), photos=len(rows), correct=hits,
                    new=len(rows) - self.model["feedback_count"],
                    classes=[display(self.names, c)
                             for c in self.model["classes"]])
