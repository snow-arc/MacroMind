import numpy as np

from macromind_ai.inside.moves import (added_parts, kind_of_meat,
                                       ratio_alone, ratio_seen, right_kind)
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
    extra = habit["gain"] * added_parts(
        joined, usual, spec, _may_add(recipe, habit["parts"], taken))
    extra = np.where(extra >= habit["least"], np.minimum(extra, 1), 0) \
        * kind_of_meat(seen)
    mine = np.where(moves, mine * found, mine)
    if habit["kinds"]:
        mine = right_kind(mine, seen, spec)
    kept = np.append(mine, recipe[len(SEEN):])
    extra = np.append(extra, np.zeros(len(PARTS) - len(SEEN)))
    share = min(extra.sum(), spec["most_added"])
    return kept * (1 - share) / max(kept.sum(), 1e-9), \
        extra * share / max(extra.sum(), 1e-9)
