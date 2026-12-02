from macromind_ai.feedback.calibration import read_weights, store_weight
from macromind_ai.train.regress import predict_regressor
from macromind_ai.train.weights import (load_weights, save_weights,
                                        train_weights)


class Portions:
    def __init__(self, cfg, device):
        self.cfg = cfg
        self.device = device
        self.model = load_weights(cfg["weight"]["model"], device)

    def estimate(self, feature):
        if self.model is None:
            return None
        spec = self.cfg["weight"]
        grams = float(predict_regressor(self.model, feature, self.cfg)[0, 0])
        grams = max(grams, spec["minimum"])
        spread = [s for n, s in spec["spreads"]
                  if self.model["calibration"] >= n][-1]
        return {"grams": round(grams), "low": round(grams * (1 - spread)),
                "high": round(grams * (1 + spread)),
                "calibrated": self.model["calibration"]}

    def calibrate(self, item, grams):
        portion = item["portion"] or {}
        store_weight(self.cfg, item["bytes"], item["square"][0], {
            "grams": grams, "predicted": portion.get("grams", ""),
            "label": item["top"][0]["label"]})
        return self.stats()

    def retrain(self):
        path = self.cfg["weight"]["model"]
        count = len(read_weights(self.cfg))
        save_weights(path, train_weights(self.cfg), count, self.cfg)
        self.model = load_weights(path, self.device)

    def stats(self):
        rows = read_weights(self.cfg)
        errors = [abs(float(r["predicted"]) / float(r["grams"]) - 1)
                  for r in rows if r["predicted"]]
        learned = self.model["calibration"] if self.model else 0
        return {"weighed": len(rows), "new_weights": len(rows) - learned,
                "weight_error": round(100 * sum(errors) / len(errors))
                if errors else None}
