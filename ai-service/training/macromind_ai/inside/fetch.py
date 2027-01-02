import io
import json
import os

import numpy as np
from PIL import Image, ImageOps


def _save(root, name, row, spec):
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(
        row["image"]["bytes"]))).convert("RGB")
    mask = Image.open(io.BytesIO(row["label"]["bytes"]))
    odd, side = image.size != mask.size, spec["mask"]
    image.thumbnail((spec["photo"], spec["photo"]))
    image.save(os.path.join(root, "photos", name + ".jpg"), quality=85)
    small = np.asarray(mask.resize((side, side), Image.NEAREST), np.uint8)
    Image.fromarray(small).save(os.path.join(root, "masks", name + ".png"))
    return odd


def _shard(path):
    import pyarrow.parquet as pq
    for batch in pq.ParquetFile(path).iter_batches(batch_size=40):
        yield from batch.to_pylist()


def fetch_segments(spec):
    from huggingface_hub import hf_hub_download
    root, rows = spec["root"], []
    for kind in ("photos", "masks"):
        os.makedirs(os.path.join(root, kind), exist_ok=True)
    for split, shards in spec["shards"].items():
        for shard in shards:
            path = hf_hub_download(spec["repo"], shard, repo_type="dataset",
                                   local_dir=os.path.join(root, "raw"))
            for row in _shard(path):
                name = "%s_%05d" % (split[:3], len(rows))
                rows.append({"file": name, "split": split,
                             "odd": _save(root, name, row, spec)})
            os.remove(path)
    with open(os.path.join(root, "rows.json"), "w",
              encoding="utf-8") as fh:
        json.dump(rows, fh)
    return "%d photos with a mask in %s" % (len(rows), root)
