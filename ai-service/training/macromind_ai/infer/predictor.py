import io

import numpy as np
import torch
from PIL import Image, ImageOps
from torch import nn

from macromind_ai.features.extract import SquarePad
from macromind_ai.infer.words import vote
from macromind_ai.runtime import mixed
from macromind_ai.train.head import head_scores

FORMATS = ("JPEG", "PNG", "WEBP", "BMP", "GIF")


def open_image(image_bytes):
    try:
        image = Image.open(io.BytesIO(image_bytes), formats=FORMATS)
        return ImageOps.exif_transpose(image).convert("RGB")
    except Image.DecompressionBombError as err:
        raise ValueError("أبعاد الصورة كبيرة جداً") from err
    except (OSError, SyntaxError, ValueError) as err:
        raise ValueError("هذا الملف ليس صورة") from err


def load_head(path, device):
    saved = torch.load(path, map_location=device)
    weight = saved["state_dict"]["weight"]
    head = nn.Linear(weight.shape[1], weight.shape[0]).to(device)
    head.load_state_dict(saved["state_dict"])
    return {"head": head.eval(), "classes": saved["classes"],
            "stats": (saved["mean"].to(device), saved["std"].to(device)),
            "backbone": saved["backbone"],
            "centres": saved["centres"].cpu().numpy(),
            "usual": saved["usual"].cpu().numpy(),
            "feedback_count": saved.get("feedback_count", 0)}


def embed_crop(bundle, crop, cfg):
    x = bundle["transform"](crop).unsqueeze(0).to(bundle["device"])
    with torch.no_grad(), mixed(bundle["device"], cfg):
        return bundle["forward"](x).float().cpu().numpy()


def embed_foods(bundle, image, cfg, cuts):
    boxes, crops = cuts
    square = SquarePad(bundle["transform"])
    x = torch.stack([bundle["transform"](crop) for crop in crops]
                    + [square(image)])
    with torch.no_grad(), mixed(bundle["device"], cfg):
        dishes, views, patches = bundle["deep"](x.to(bundle["device"]))
    views = views.float().cpu().numpy()
    return {"full": views[-1:], "foods": [
        {"box": box[:4], "score": box[4], "crop": crop,
         "feature": feature[None], "view": view[None], "patches": patch}
        for box, crop, feature, view, patch in zip(
            boxes, crops, dishes.float().cpu().numpy(), views, patches)]}


def top_k(model, food, cfg, named=()):
    scores = head_scores(model, food["feature"], cfg)
    prob = torch.softmax(scores, dim=1).numpy()[0] * model["odds"] * vote(
        model["words"], food["view"][0], cfg["words"]["vote"])
    prob[np.isin(model["classes"], list(named))] *= cfg["familiar"]["told"]
    prob /= prob.sum()
    best = np.argsort(prob)[::-1][:cfg["app"]["top_k"]]
    return [{"label": model["classes"][i], "confidence": float(prob[i]),
             "score": float(scores[0, i]), "usual": float(model["usual"][i])}
            for i in best]
