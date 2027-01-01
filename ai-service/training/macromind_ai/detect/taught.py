import os

from PIL import Image, ImageOps

from macromind_ai.detect.lists import save_list, save_photo
from macromind_ai.detect.pieces import single
from macromind_ai.detect.shapes import cut_out, union
from macromind_ai.infer.crop import load_detector, window
from macromind_ai.infer.dino import find_scored
from macromind_ai.infer.foods import area
from macromind_ai.nutrition.dishes import load_dishes
from macromind_ai.weighed.manifest import load


def _agreed(boxes, told, spec):
    for limit in spec["limits"]:
        found = single([b for b in boxes if b[4] >= limit])
        size = sorted(map(area, found))
        if found and abs(len(found) - told) <= spec["apart"] * told \
                and size[-1] < spec["uneven"] * size[0]:
            return [box[:4] for box in found]
    return None


def _word(label, dish):
    unit = dish["unit"]["en"]
    return label.replace("_", " ") if unit in ("piece", "slice",
                                               "sandwich") else unit


def label_taught(cfg, device):
    spec, rows = cfg["pieces"]["taught"], []
    finder = load_detector(dict(cfg["crop"], model=spec["model"],
                                **spec["sizes"]), device)
    dishes = load_dishes(cfg)
    for row in load(cfg, cfg["weighed"]["manifest"]):
        dish = dishes.get(row["label"])
        if not row["pieces"] or not dish or not dish["unit"]:
            continue
        image = ImageOps.exif_transpose(Image.open(os.path.join(
            cfg["weighed"]["root"], row["file"]))).convert("RGB")
        found = _agreed(find_scored(finder, image, _word(
            row["label"], dish) + "."), float(row["pieces"]), spec)
        if found:
            size = image.size * 2
            cut = [v * s for v, s in zip(window(union(found),
                                                spec["margin"]), size)]
            image, boxes = cut_out(image, [[v * s for v, s in zip(
                box, size)] for box in found], cut)
            file = "taught_%05d.jpg" % len(rows)
            save_photo(cfg["detector"], file, image)
            rows.append({"file": file, "foods": [
                [row["label"], *box] for box in boxes]})
    return save_list(cfg["detector"], "taught", rows)
