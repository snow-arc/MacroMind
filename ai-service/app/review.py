import os

from macromind_ai.feedback.review import (QUEUE_NAME, queue_item, read_queue,
                                          reject_item)
from macromind_ai.feedback.store import store_answer
from macromind_ai.infer.predictor import embed_crop, open_image


class Review:
    def __init__(self, service, spec):
        self.service = service
        self.reader = service.reader
        self.spec = spec

    def submit(self, token, place, label):
        if len(read_queue(self.spec)) >= self.spec["queue_max"]:
            raise OverflowError("الطابور ممتلئ، جرّب لاحقاً")
        food = self.service.plates.pending.take(token, place)
        label, best = self.reader.naming.resolve(label), food["top"][0]
        queue_item(self.spec, food["crop"], {
            "label": label["label"], "predicted": best["label"],
            "confidence": round(best["confidence"], 4)})
        return label

    def batch(self):
        cut = self.service.cfg["app"]["confident"]
        rows = read_queue(self.spec)
        rows.sort(key=lambda row: row["predicted"] == row["label"]
                  or float(row["confidence"]) < cut)
        name = self.reader.naming.show
        return {"total": len(rows), "items": [
            dict(row, name=name(row["label"]),
                 guess=name(row["predicted"]))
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
            crop = open_image(fh.read())
        feature = embed_crop(self.reader.eyes["bundle"], crop,
                             self.service.cfg)[0]
        store_answer(self.service.cfg, crop, feature, {
            "label": row["label"], "predicted": row["predicted"],
            "confidence": row["confidence"]})
        os.remove(path)
