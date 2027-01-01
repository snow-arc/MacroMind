import collections
import csv
import os

from macromind_ai.weighed.record import row


def _item(spec, cells, number):
    try:
        found = [float(cells[spec["cell"] % (number, field)])
                 for field in spec["fields"]]
    except (ValueError, TypeError, KeyError):
        return None
    before, _, eaten, kcal, protein, carbs, fat = found
    name = " %s " % cells[spec["cell"] % (number, "name")].strip().lower()
    if min(found) < 0:
        return None
    if any(drink in name for drink in spec["drinks"]):
        return ()
    if eaten <= 0 or before <= 0 or kcal / eaten > spec["max_density"]:
        return None
    scale = before / eaten
    return (before, protein * scale, carbs * scale, fat * scale)


def _meal(spec, cells):
    foods = [_item(spec, cells, number)
             for number in range(1, spec["items"] + 1)
             if cells.get(spec["cell"] % (number, "name"))]
    if None in foods or not any(foods):
        return None
    return [sum(part) for part in zip(*filter(None, foods))]


def read(cfg, rng):
    spec = cfg["weighed"]["acetada"]
    found = []
    with open(spec["labels"], encoding="utf-8-sig") as fh:
        for cells in csv.DictReader(fh):
            values = _meal(spec, cells)
            if values:
                stem = "%s_%s" % (cells["participant_id"], os.path.splitext(
                    cells["before_filename"])[0])
                found.append((stem, values))
    seen = collections.Counter(stem for stem, _ in found)
    rows = [row("acetada", os.path.join(spec["photos"], stem + ".jpg"),
                stem, values)
            for stem, values in found if seen[stem] == 1]
    return [entry for entry in rows if os.path.isfile(entry["file"])]
