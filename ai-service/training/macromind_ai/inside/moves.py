import numpy as np

from macromind_ai.inside.parts import ANIMAL, SEEN


def ratio_seen(seen, usual, spec):
    mean, most = usual
    ratio = np.maximum(seen - spec["noise"], 0) / np.maximum(
        mean - spec["noise"], 0.01)
    ratio[ratio < spec["gone"]] = 0
    more = (seen + spec["noise"]) / (mean + spec["noise"])
    return np.where(mean >= spec["shown"], ratio, np.where(
        seen > most, np.maximum(more, 1), 1))


def ratio_alone(seen, usual, spec):
    return np.clip(seen / np.maximum(usual[0], 0.01), spec["gone"], 1)


def added_parts(seen, usual, spec, parts):
    mean, most = usual
    found = np.zeros(len(SEEN))
    places = [SEEN.index(part) for part in parts]
    enough = np.maximum(most, mean + spec["extra"])
    found[places] = np.where(seen >= enough, seen - mean, 0)[places]
    return found


def right_kind(kept, seen, spec):
    meat, hen = SEEN.index("meat"), SEEN.index("chicken")
    both = seen[meat] + seen[hen]
    if both < spec["kind_seen"]:
        return kept
    kept, whole = kept.copy(), kept[meat] + kept[hen]
    lamb = seen[meat] >= spec["kind"] * both
    kept[meat], kept[hen] = (whole, 0) if lamb else (0, whole)
    return kept


def kind_of_meat(seen):
    share, animal = np.ones(len(SEEN)), np.asarray(seen)[ANIMAL]
    share[ANIMAL] = animal / max(animal.sum(), 1e-9)
    return share
