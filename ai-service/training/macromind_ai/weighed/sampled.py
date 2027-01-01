from macromind_ai.data.sources import list_source
from macromind_ai.weighed.record import row


def draw(cfg, kitchen, truth, rng):
    spec = cfg["weighed"][kitchen]
    source = cfg["sources"][spec["source"]]
    photos = list_source(cfg, spec["source"])
    rows = []
    for k in rng.permutation(len(photos))[:spec["most"]]:
        path, dish, _ = photos[k]
        if str(dish) in truth:
            rows.append(row(kitchen, source["root"] + "/" + path,
                            kitchen + str(dish), truth[str(dish)]))
    return rows
