import numpy as np


def nearness(model, feature, label):
    centre = model["centres"][model["classes"].index(label)]
    return float(feature[0] @ centre / np.linalg.norm(feature[0]))
