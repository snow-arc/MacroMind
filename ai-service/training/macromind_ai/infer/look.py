from macromind_ai.backbones.packed import load_vision
from macromind_ai.infer.choose import one_each, worth_showing
from macromind_ai.infer.crop import load_detector
from macromind_ai.infer.familiar import local_odds
from macromind_ai.infer.predictor import load_head
from macromind_ai.infer.scene import read_scene
from macromind_ai.infer.words import class_words
from macromind_ai.inside.eye import load_inside
from macromind_ai.meal.said import load_said

NOT_FOOD = "not_food"


def load_model(cfg, device):
    model = load_head(cfg["app"]["model"], device)
    return dict(model, odds=local_odds(model["classes"], cfg["familiar"]),
                words=class_words(load_said(cfg["words"]["file"]),
                                  model["classes"]))


def load_eyes(cfg, device):
    return {"bundle": load_vision(cfg, device),
            "detector": load_detector(cfg["crop"], device),
            "inside": load_inside(cfg["inside"]["model"], device),
            "model": load_model(cfg, device)}


def see(eyes, image, job, named=()):
    cfg, dishes = job
    seen = read_scene(eyes, image, (cfg, named))
    foods = [f for f in seen["foods"] if f["label"] != NOT_FOOD
             and f["chance"] >= cfg["inside"]["faint"]]
    return dict(seen, found=seen["foods"], foods=worth_showing(one_each(
        foods, dishes, cfg), cfg))
