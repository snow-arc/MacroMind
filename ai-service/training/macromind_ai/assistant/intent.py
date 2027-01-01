import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import HashingVectorizer

from macromind_ai.assistant.arabic import STOP, tokens
from macromind_ai.assistant.foods import find_foods
from macromind_ai.assistant.slots import read_slots

FOOD = "xfoodx"
KEYS = ("foods", "unknown_foods", "count", "cups", "people", "plates", "size",
        "oil", "meal", "wish", "avoid", "most_kcal", "vegetarian")


def masked(text, index):
    items = tokens(text)[1]
    for food in reversed(find_foods(items, index)):
        items[food["place"]:food["end"]] = [FOOD]
    return " ".join(items)


def marks(text, index):
    got = read_slots(text, index)
    count = sum(word != STOP for word in tokens(text)[1])
    return [*(key in got for key in KEYS), len(got.get("foods", [])) > 1,
            count <= 1, count <= 3, count > 7, "؟" in text or "?" in text]


def features(texts, index, spec):
    hidden = [masked(text, index) for text in texts]
    parts = [HashingVectorizer(
        analyzer=analyzer, ngram_range=tuple(span), lowercase=False,
        token_pattern=r"(?u)\S+", n_features=spec["size"],
        alternate_sign=False, norm="l2").transform(hidden)
        for analyzer, span in (("char_wb", spec["letters"]),
                               ("word", spec["words"]))]
    known = np.array([marks(text, index) for text in texts], float)
    return hstack([*parts, csr_matrix(known * spec["marks"])]).tocsr()


class Intents:
    def __init__(self, path, index, spec):
        self.spec, self.index = spec, index
        with np.load(path, allow_pickle=False) as saved:
            self.labels = saved["labels"].tolist()
            self.weight = saved["weight"].astype(np.float32)

    def rank(self, text):
        x = features([text[:self.spec["longest"]]], self.index, self.spec)
        score = (x @ self.weight)[0] * self.spec["sharp"]
        odds = np.exp(score - score.max())
        odds /= odds.sum()
        return [(self.labels[k], float(odds[k])) for k in np.argsort(-odds)]
