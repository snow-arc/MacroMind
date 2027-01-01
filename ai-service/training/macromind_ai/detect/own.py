import collections
import os
import random

from PIL import Image, ImageOps

from macromind_ai.data.sources import list_source
from macromind_ai.detect.lists import save_list, save_photo
from macromind_ai.infer.crop import load_detector
from macromind_ai.infer.dino import find_food
from macromind_ai.infer.foods import split_foods


def _picked(cfg, rng):
    for source, each in cfg["detector"]["own"]["each"].items():
        groups = collections.defaultdict(list)
        for file, label, split in list_source(cfg, source):
            if split != "test":
                groups[label].append(file)
        for label, files in sorted(groups.items()):
            for file in rng.sample(sorted(files), min(each, len(files))):
                yield label, os.path.join(cfg["sources"][source]["root"],
                                          file)


def label_own(cfg, device):
    spec, rows = cfg["detector"], []
    teacher = load_detector(dict(cfg["crop"], enabled=True,
                                 model=spec["own"]["teacher"]), device)
    for label, path in _picked(cfg, random.Random(spec["own"]["seed"])):
        try:
            image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        except OSError:
            continue
        boxes = split_foods(find_food(teacher, image), cfg["crop"])
        if boxes:
            file = "own_%05d.jpg" % len(rows)
            save_photo(spec, file, image)
            rows.append({"file": file, "foods": [
                [label, *(round(edge, 4) for edge in box)] for box in boxes]})
    return save_list(spec, "own", rows)
