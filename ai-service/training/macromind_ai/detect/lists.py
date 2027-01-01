import json
import os


def read_plates(spec, names):
    rows = []
    for name in names:
        with open(os.path.join(spec["plates"], name + ".json"),
                  encoding="utf-8") as fh:
            rows += json.load(fh)
    return rows


def save_photo(spec, name, image):
    folder = os.path.join(spec["plates"], "photos")
    os.makedirs(folder, exist_ok=True)
    image.thumbnail((spec["side"], spec["side"]))
    image.save(os.path.join(folder, name), quality=82)


def save_list(spec, name, rows):
    path = os.path.join(spec["plates"], name + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False)
    return "%s: %d photos, %d foods" % (path, len(rows), sum(
        len(row["foods"]) for row in rows))
