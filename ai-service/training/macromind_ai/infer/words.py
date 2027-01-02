import numpy as np

CLASS = "class/"


def class_words(said, classes):
    known = [said.get(CLASS + str(name)) for name in classes]
    if any(words is None for words in known):
        return None
    return np.concatenate(known)


def vote(words, view, strength):
    if words is None:
        return 1.0
    score = words @ (view / np.linalg.norm(view))
    return np.exp(strength * (score - score.max()))
