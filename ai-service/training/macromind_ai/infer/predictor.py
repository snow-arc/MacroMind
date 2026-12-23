import io

import numpy as np
import torch
from PIL import Image, ImageOps
from torch import nn

from macromind_ai.features.extract import SquarePad
from macromind_ai.infer.crop import crop_food
from macromind_ai.train.head import predict_head


def open_image(image_bytes):
    try:
        image = Image.open(io.BytesIO(image_bytes))
        return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, SyntaxError) as err:
        raise ValueError("هذا الملف ليس صورة") from err


def load_head(path, device):
    saved = torch.load(path, map_location=device)
    weight = saved["state_dict"]["weight"]
    head = nn.Linear(weight.shape[1], weight.shape[0]).to(device)
    head.load_state_dict(saved["state_dict"])
    return {"head": head.eval(), "classes": saved["classes"],
            "stats": (saved["mean"].to(device), saved["std"].to(device)),
            "backbone": saved["backbone"],
            "feedback_count": saved.get("feedback_count", 0)}


def embed_one(bundle, image_bytes, cfg, detector=None):
    image, _ = crop_food(detector, open_image(image_bytes))
    x = bundle["transform"](image).unsqueeze(0).to(bundle["device"])
    with torch.no_grad(), torch.autocast(bundle["device"].type,
                                         enabled=cfg["device"]["amp"]):
        return bundle["forward"](x).float().cpu().numpy()


def embed_pair(bundle, image_bytes, cfg, detector=None):
    image = open_image(image_bytes)
    food, box = crop_food(detector, image)
    weigh = food if cfg["crop"]["for_weight"] else image
    square = SquarePad(bundle["transform"])
    x = torch.stack([bundle["transform"](food), square(weigh)])
    with torch.no_grad(), torch.autocast(bundle["device"].type,
                                         enabled=cfg["device"]["amp"]):
        dish, plate = bundle["pair"](x.to(bundle["device"]))
    return (dish.float().cpu().numpy(), plate.float().cpu().numpy(), box)


def top_k(model, feature, cfg, k):
    prob = predict_head(model, feature, cfg)[0]
    best = np.argsort(prob)[::-1][:k]
    return [{"label": model["classes"][i], "confidence": float(prob[i])}
            for i in best]
