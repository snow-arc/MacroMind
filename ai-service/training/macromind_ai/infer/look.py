from macromind_ai.backbones.packed import load_vision
from macromind_ai.infer.choose import one_each, worth_showing
from macromind_ai.infer.closer import closer_boxes
from macromind_ai.infer.crop import load_detector
from macromind_ai.infer.familiar import local_odds
from macromind_ai.infer.foods import find_foods
from macromind_ai.infer.predictor import embed_foods, load_head, top_k
from macromind_ai.inside.eye import load_inside, look_inside

NOT_FOOD = "not_food"


def load_model(cfg, device):
    model = load_head(cfg["app"]["model"], device)
    return dict(model, odds=local_odds(model["classes"], cfg["familiar"]))


def load_eyes(cfg, device):
    return {"bundle": load_vision(cfg, device),
            "detector": load_detector(cfg["crop"], device),
            "inside": load_inside(cfg["inside"]["model"], device),
            "model": load_model(cfg, device)}


def _look(eyes, image, cfg, boxes):
    seen = embed_foods(eyes["bundle"], image, cfg, boxes)
    look_inside(eyes["inside"], seen["foods"])
    return seen


def _find(eyes, image, cfg):
    finder = eyes["detector"]
    boxes = find_foods(finder, image)
    seen = _look(eyes, image, cfg, boxes)
    if finder is None or boxes or "side" not in finder \
            or seen["foods"][0]["chance"] >= cfg["crop"]["filled"]:
        return seen
    boxes = closer_boxes(finder, image)
    return _look(eyes, image, cfg, boxes) if boxes else seen


def see(eyes, image, job, named=()):
    cfg, dishes = job
    seen = _find(eyes, image, cfg)
    for food in seen["foods"]:
        food["top"] = top_k(eyes["model"], food["feature"], cfg, named)
        food["label"] = food["top"][0]["label"]
    foods = [f for f in seen["foods"] if f["label"] != NOT_FOOD
             and f["chance"] >= cfg["inside"]["faint"]]
    return dict(seen, found=seen["foods"], foods=worth_showing(one_each(
        foods, dishes, cfg["crop"]), cfg))
