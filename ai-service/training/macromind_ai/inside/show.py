import numpy as np

from macromind_ai.inside.parts import PARTS, read_facts

RICE = {"starch": "rice"}


def full_name(name, beside, spec):
    added = " و".join(_name(part, RICE, spec["names"]) for part in beside)
    return "%s مع %s" % (name, added) if added else name


def _name(part, dish, names):
    starch = dish["starch"] if dish else None
    return names.get(starch, names[part]) if part == "grain" \
        else names[part]


def what_is_inside(estimate, dish, spec):
    found = {part: grams for part, grams in estimate["inside"].items()
             if part in spec["names"] and grams >= 1}
    each = read_facts(spec)[[PARTS.index(part) for part in found], 0]
    protein = np.array(list(found.values())) * each / 100
    real = estimate["protein"] / max(protein.sum(), 1e-9)
    return [{"part": part, "name": _name(part, dish, spec["names"]),
             "grams": round(grams), "protein": round(float(own * real), 1)}
            for (part, grams), own in sorted(
                zip(found.items(), protein), key=lambda row: -row[0][1])]
