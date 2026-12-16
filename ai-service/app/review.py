import os

from macromind_ai.data.names import display, resolve_label
from macromind_ai.feedback.review import (QUEUE_NAME, queue_item, read_queue,
                                          reject_item)
from macromind_ai.feedback.store import store_answer
from macromind_ai.infer.predictor import embed_one
from macromind_ai.nutrition.lookup import for_dish


class Review:
    def __init__(self, service, spec):
        self.service = service
        self.spec = spec

    def submit(self, token, label):
        if len(read_queue(self.spec)) >= self.spec["queue_max"]:
            raise OverflowError("الطابور ممتلئ، جرّب لاحقاً")
        item = self.service.pending.pop(token)
        label = resolve_label(self.service.names, label)
        best = item["top"][0]
        queue_item(self.spec, item["bytes"], {
            "label": label, "predicted": best["label"],
            "confidence": round(best["confidence"], 4)})
        return {"name": display(self.service.names, label),
                "nutrition": for_dish(self.service.nutrition, label)}

    def batch(self):
        cut = self.service.cfg["app"]["confident"]
        rows = read_queue(self.spec)
        rows.sort(key=lambda row: row["predicted"] == row["label"]
                  or float(row["confidence"]) < cut)
        names = self.service.names
        return {"total": len(rows), "items": [
            dict(row, name=display(names, row["label"]),
                 guess=display(names, row["predicted"]))
            for row in rows[:self.spec["batch"]]]}

    def decide(self, approve, reject):
        if not all(QUEUE_NAME.fullmatch(name) for name in approve + reject):
            raise ValueError("اسم ملف غير صالح")
        rows = {row["file"]: row for row in read_queue(self.spec)}
        approved = [name for name in approve if name in rows]
        rejected = [name for name in reject if name in rows]
        for name in approved:
            self._approve(rows[name])
        for name in rejected:
            reject_item(self.spec, name)
        return {"approved": len(approved), "rejected": len(rejected)}

    def _approve(self, row):
        path = os.path.join(self.spec["queue"], row["file"])
        with open(path, "rb") as fh:
            data = fh.read()
        feature = embed_one(self.service.bundle, data, self.service.cfg,
                            self.service.detector)[0]
        store_answer(self.service.cfg, data, feature, {
            "label": row["label"], "predicted": row["predicted"],
            "confidence": row["confidence"]})
        os.remove(path)
