from macromind_ai.infer.boxes import area, shared
from macromind_ai.infer.choose import is_clear
from macromind_ai.infer.tidy import apart


def _covered(box, foods, cfg):
    spec = cfg["crop"]
    return any(shared(box, food["box"]) >= spec["same"] and (
        is_clear(food, cfg["app"]) or area(box) > spec["inner"] * area(
            food["box"])) for food in foods)


def faint_boxes(raw, foods, cfg):
    spec = cfg["crop"]
    return [box for box in apart(raw, spec["faint"], spec)
            if area(box) >= spec["crumb"]
            and not _covered(box, foods, cfg)][:spec["most"]]


def clear_foods(named, foods, cfg):
    kept = []
    for food in sorted(named, key=lambda f: -f["top"][0]["confidence"]):
        if food["top"][0]["confidence"] >= cfg["crop"]["told"] \
                and is_clear(food, cfg["app"]) \
                and food["chance"] >= cfg["inside"]["food"] \
                and not _covered(food["box"], foods + kept, cfg):
            kept.append(food)
    return kept


def is_shared_plate(food, more, cfg):
    spec = cfg["crop"]
    inside = [area(other["box"]) for other in more if shared(
        other["box"], food["box"]) >= spec["nested"]]
    return not is_clear(food, cfg["app"]) and len(inside) >= spec["parts"] \
        and sum(inside) >= spec["cover"] * area(food["box"])
