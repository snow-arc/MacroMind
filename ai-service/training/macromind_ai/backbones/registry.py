import open_clip
import timm

SPECS = {
    "effnet_b3": ("timm", "efficientnet_b3.ra2_in1k", {}),
    "dinov2_b14": ("timm", "vit_base_patch14_dinov2.lvd142m",
                   {"img_size": 224}),
    "siglip_b16": ("clip", "ViT-B-16-SigLIP", "webli"),
    "clip_l14": ("clip", "ViT-L-14", "laion2b_s32b_b82k"),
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


def load_backbone(name, device):
    if name not in SPECS:
        raise SystemExit("unknown backbone %r, known: %s"
                         % (name, ", ".join(SPECS)))
    kind, arch, extra = SPECS[name]
    if kind == "timm":
        model, transform, forward = _timm(arch, extra)
    else:
        model, transform, forward = _clip(arch, extra)
    model.to(device).eval()
    return {"name": name, "device": device, "transform": transform,
            "forward": forward}
