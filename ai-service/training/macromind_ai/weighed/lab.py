import collections

from macromind_ai.data.items import ITEM_READERS
from macromind_ai.weighed.record import EMPTY, row


def _portions(source, split):
    photos = collections.defaultdict(list)
    for item in ITEM_READERS[source["layout"]](source):
        photos[(item["split"], item["file"])].append(item)
    portions = collections.defaultdict(list)
    for (found, path), items in photos.items():
        if found == split and len(items) == 1:
            portions[(items[0]["food"], items[0]["grams"])].append(path)
    return portions


def read(cfg, rng):
    spec = cfg["weighed"]["lab"]
    source = cfg["sources"][spec["source"]]
    rows = []
    portions = _portions(source, spec["split"])
    for (food, grams), photos in sorted(portions.items()):
        for k in rng.permutation(len(photos))[:spec["views"]]:
            rows.append(row("lab", source["root"] + "/" + photos[k],
                            "%s|%.1f" % (food, grams), (grams, *EMPTY)))
    return rows
