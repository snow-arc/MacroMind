from functools import partial

import open_clip
import timm
import torch

from macromind_ai.backbones.tuned import (TunedTower, read_patches,
                                          split_last)

SPECS = {
    "effnet_b3": ("timm", "efficientnet_b3.ra2_in1k", {}),
    "dinov2_b14": ("timm", "vit_base_patch14_dinov2.lvd142m",
                   {"img_size": 224}),
    "siglip_b16": ("clip", "ViT-B-16-SigLIP", "webli"),
    "clip_l14": ("clip", "ViT-L-14", "laion2b_s32b_b82k"),
    "siglip2_so400m": ("vision", "ViT-SO400M-14-SigLIP2", "webli"),
    "siglip2_food": ("tuned", "ViT-SO400M-14-SigLIP2", "webli"),
}


def _timm(arch, kwargs):
    model = timm.create_model(arch, pretrained=True, num_classes=0,
                              **kwargs)
    data_cfg = timm.data.resolve_data_config({}, model=model)
    if "img_size" in kwargs:
        size = kwargs["img_size"]
        data_cfg["input_size"] = (3, size, size)
    return model, timm.data.create_transform(**data_cfg), model.forward


def _clip(arch, weights):
    model, _, transform = open_clip.create_model_and_transforms(
        arch, pretrained=weights)
    return model, transform, model.encode_image


def _vision(arch, weights, half):
    model, transform, _ = _clip(arch, weights)
    vision = model.visual.half() if half else model.visual
    return vision, transform, vision


def _tuned(arch, weights, tail, half):
    vision, transform, _ = _vision(arch, weights, half)
    tower = TunedTower(vision, torch.load(tail, map_location="cpu"))
    return tower, transform, tower


def load_backbone(name, device, tail=None):
    if name not in SPECS:
        raise SystemExit("unknown backbone %r, known: %s"
                         % (name, ", ".join(SPECS)))
    kind, arch, extra = SPECS[name]
    half = device.type == "cuda"
    if kind == "timm":
        model, transform, forward = _timm(arch, extra)
    elif kind == "tuned":
        model, transform, forward = _tuned(arch, extra, tail, half)
    elif kind == "vision":
        model, transform, forward = _vision(arch, extra, half)
    else:
        model, transform, forward = _clip(arch, extra)
    model.to(device).eval()
    return {"name": name, "device": device, "transform": transform,
            "forward": forward, "deep": partial(read_patches, model),
            "pair": getattr(model, "pair", split_last(forward))}
