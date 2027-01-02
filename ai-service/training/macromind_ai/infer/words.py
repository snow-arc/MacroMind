import numpy as np

CLASS = "class/"


def without_words(said, classes):
    return [str(name) for name in classes if CLASS + str(name) not in said]


def class_words(said, classes):
    found = [said[CLASS + str(name)] for name in classes
             if CLASS + str(name) in said]
    if not found:
        return None
    usual = np.mean(found, axis=0)
    return np.concatenate([said.get(CLASS + str(name), usual)
                           for name in classes])


def vote(words, view, strength):
    if words is None:
        return 1.0
    score = words @ (view / np.linalg.norm(view))
    return np.exp(strength * (score - score.max()))
