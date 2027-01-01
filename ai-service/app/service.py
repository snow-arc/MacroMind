import os
import shutil
import time

from macromind_ai.assistant.talk import Assistant
from macromind_ai.data.world import load_world
from macromind_ai.feedback.store import read_log, store_answer
from macromind_ai.train.export import save_model
from macromind_ai.train.eyes import fit_head
from plates import Plates


class Service:
    def __init__(self, cfg):
        self.cfg = cfg
        self.plates = Plates(cfg)
        self.reader = self.plates.reader
        self.assistant = Assistant(cfg, self.reader.naming)

    def feedback(self, token, place, label):
        food = self.plates.pending.take(token, place)
        label, best = self.reader.naming.resolve(label), food["top"][0]
        store_answer(self.cfg, food["crop"], food["feature"][0], {
            "label": label["label"], "predicted": best["label"],
            "confidence": round(best["confidence"], 4)})
        return dict(self.stats(), **label)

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
        self.reader.reload()
        self.reader.meals.retrain()
        return self.stats()

    def stats(self):
        model = self.reader.eyes["model"]
        rows = read_log(self.cfg)[model["feedback_count"]:]
        hits = sum(row["predicted"] == row["label"] for row in rows)
        enough = len(rows) >= self.cfg["app"]["judged"]
        return dict(self.reader.meals.stats(), new=len(rows), correct=hits,
                    score=round(100 * hits / len(rows)) if enough else None,
                    classes=[self.reader.naming.show(c)
                             for c in model["classes"]])
