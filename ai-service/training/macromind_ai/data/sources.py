import os

from macromind_ai.data.portion_sources import read_nutritionverse

MENA_SPLITS = (("train", "training_exif"), ("test", "testing_exif"))


def _folders(spec):
    entries = []
    root = spec["root"]
    labels = sorted(os.listdir(root)) if os.path.isdir(root) else []
    for cls in labels:
        folder = os.path.join(root, cls)
        if not os.path.isdir(folder):
            continue
        names = [name for name in sorted(os.listdir(folder))
                 if name.lower().endswith((".jpg", ".jpeg", ".png"))]
        for place, name in enumerate(names):
            hidden = "holdout" in spec and place % spec["holdout"] == 0
            entries.append((cls + "/" + name, cls,
                            "test" if hidden else spec["split"]))
    return entries


def _food101(spec):
    entries = []
    for split in ("train", "test"):
        path = os.path.join(spec["root"], "meta", split + ".txt")
        with open(path, encoding="utf-8") as fh:
            for line in fh.read().split():
                entries.append(("images/" + line + ".jpg",
                                line.split("/")[0], split))
    return entries


def _mena150(spec):
    entries = []
    for split, folder in MENA_SPLITS:
        base = os.path.join(spec["root"], folder)
        for cls in sorted(os.listdir(base)):
            for name in sorted(os.listdir(os.path.join(base, cls))):
                if name.lower().endswith((".jpg", ".png")):
                    entries.append((folder + "/" + cls + "/" + name, cls,
                                    split))
    return entries


def _nutrition5k(spec):
    entries = []
    for split, name in spec["splits"].items():
        with open(os.path.join(spec["root"], name), encoding="utf-8") as fh:
            for dish in fh.read().split():
                rel = spec["overhead"] + "/" + dish + "/" + spec["image"]
                if os.path.exists(os.path.join(spec["root"], rel)):
                    entries.append((rel, dish, split))
    return entries


READERS = {
    "folders": _folders,
    "food101": _food101,
    "mena150": _mena150,
    "nutrition5k": _nutrition5k,
    "nutritionverse": read_nutritionverse,
}


def list_source(cfg, name):
    if name not in cfg["sources"]:
        raise SystemExit("unknown source %r" % name)
    spec = cfg["sources"][name]
    return READERS[spec["layout"]](spec)
