import io
import random

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from PIL import Image, ImageOps

from macromind_ai.detect.lists import save_list, save_photo


def _boxes(row, least):
    names = row["name_label"].split("; ")
    wide, tall, out = float(row["width"]), float(row["height"]), []
    for (top, left, high, broad), name in zip(row["objects"]["bbox"], names):
        edges = (max(0.0, left / wide), max(0.0, top / tall),
                 min(1.0, (left + broad) / wide),
                 min(1.0, (top + high) / tall))
        if min(edges[2] - edges[0], edges[3] - edges[1]) > least:
            out.append([name, *(round(edge, 4) for edge in edges)])
    return out


def fetch_list(spec, name, rng):
    setup, rows = spec["fetch"], []
    path = hf_hub_download(setup["repo"], setup["parts"][name],
                           repo_type="dataset")
    for batch in pq.ParquetFile(path).iter_batches(batch_size=50):
        for row in batch.to_pylist():
            boxes = _boxes(row, setup["least"])
            if not boxes or len(boxes) == 1 and rng.random() > setup["alone"]:
                continue
            file = "%s_%05d.jpg" % (name, len(rows))
            save_photo(spec, file, ImageOps.exif_transpose(Image.open(
                io.BytesIO(row["image"]["bytes"]))).convert("RGB"))
            rows.append({"file": file, "foods": boxes})
    return save_list(spec, name, rows)


def fetch_plates(spec):
    rng = random.Random(spec["fetch"]["seed"])
    for name in spec["fetch"]["parts"]:
        yield fetch_list(spec, name, rng)
