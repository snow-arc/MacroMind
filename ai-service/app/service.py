import os
import shutil
import time
import uuid
from collections import OrderedDict

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.data.names import display, load_names, resolve_label
from macromind_ai.data.world import load_world
from macromind_ai.feedback.store import (append_feature, append_log,
                                         read_log, save_image)
from macromind_ai.infer.predictor import embed_one, load_head, top_k
from macromind_ai.nutrition.lookup import for_dish, load_table
from macromind_ai.runtime import setup_device
from macromind_ai.train.export import save_model
from macromind_ai.train.head import fit_head


class Service:
    def __init__(self, cfg):
        self.cfg = cfg
        self.names = load_names(cfg)
        self.nutrition = load_table(cfg)
        self.bundle = load_backbone(cfg["world"]["backbone"],
                                    setup_device(cfg))
        self.model = load_head(cfg["app"]["model"], self.bundle["device"])
        self.pending = OrderedDict()

    def predict(self, image_bytes):
        feature = embed_one(self.bundle, image_bytes, self.cfg)
        top = [dict(p, name=display(self.names, p["label"]),
                    nutrition=for_dish(self.nutrition, p["label"]))
               for p in top_k(self.model, feature, self.cfg,
                              self.cfg["app"]["top_k"])]
        token = uuid.uuid4().hex
        self.pending[token] = {"bytes": image_bytes, "feature": feature[0],
                               "top": top}
        while len(self.pending) > self.cfg["app"]["pending"]:
            self.pending.popitem(last=False)
        return {"token": token, "predictions": top,
                "confident": top[0]["confidence"] >= self.cfg["app"]
                ["confident"]}

    def feedback(self, token, label):
        item = self.pending.pop(token)
        label = resolve_label(self.names, label)
        rel = save_image(self.cfg, label, item["bytes"])
        append_feature(self.cfg, self.cfg["world"]["backbone"], {
            "file": rel, "label": label, "feature": item["feature"]})
        best = item["top"][0]
        append_log(self.cfg, {"file": rel, "label": label,
                              "predicted": best["label"],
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
        return self.stats()

    def stats(self):
        rows = read_log(self.cfg)
        hits = sum(1 for row in rows if row["predicted"] == row["label"])
        return {"photos": len(rows), "correct": hits,
                "new": len(rows) - self.model["feedback_count"],
                "classes": [display(self.names, c)
                            for c in self.model["classes"]]}
