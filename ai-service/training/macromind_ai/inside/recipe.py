import numpy as np

from macromind_ai.inside.moves import (added_parts, kind_of_meat,
                                       ratio_alone, ratio_seen)
from macromind_ai.inside.parts import ANIMAL, PARTS, SEEN


def together(shares):
    shares = np.array(shares, float)
    shares[..., ANIMAL] = shares[..., ANIMAL].sum(-1, keepdims=True)
    return shares


def usual_range(shares, most):
    shares = together(shares)
    return shares.mean(axis=0), np.percentile(shares, most, axis=0)


def _may_add(recipe, parts, taken):
    meat = {SEEN[place] for place in ANIMAL}
    gone = set(taken) | (meat if meat & set(taken) else set())
    return [part for part, share in zip(SEEN, together(recipe[:len(SEEN)]))
            if part in parts and share == 0 and part not in gone]


def changed(recipe, seen, usual, rules):
    spec, taken, habit = rules
    joined, mine = together(seen), recipe[:len(SEEN)]
    moves = [part in spec["moves"] for part in SEEN]
    ratio = ratio_alone if together(mine)[moves].max() >= spec["alone"] \
        else ratio_seen
    found = np.clip(ratio(joined, usual, spec), *habit["limits"])
    extra = kind_of_meat(seen) * np.minimum(habit["gain"] * added_parts(
        joined, usual, spec, _may_add(recipe, habit["parts"], taken)), 1)
    return np.append(np.where(moves, mine * found, mine),
                     recipe[len(SEEN):]), np.append(
                         extra, np.zeros(len(PARTS) - len(SEEN)))
