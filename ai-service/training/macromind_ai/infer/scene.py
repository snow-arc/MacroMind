from macromind_ai.infer.alone import cut_alone, cut_rest
from macromind_ai.infer.boxes import area, free_share, tables
from macromind_ai.infer.choose import is_clear
from macromind_ai.infer.closer import closer_boxes
from macromind_ai.infer.crop import is_own, raw_boxes
from macromind_ai.infer.faint import (clear_foods, faint_boxes,
                                      is_shared_plate)
from macromind_ai.infer.foods import cut_foods, find_foods
from macromind_ai.infer.predictor import embed_foods, top_k
from macromind_ai.infer.quarters import all_boxes, quarter_boxes
from macromind_ai.inside.eye import look_inside
from macromind_ai.inside.firm import is_filled


def _named(eyes, image, job, cuts):
    cfg, named = job
    seen = embed_foods(eyes["bundle"], image, cfg, cuts)
    look_inside(eyes["inside"], seen["foods"])
    for food in seen["foods"]:
        food["top"] = top_k(eyes["model"], food, cfg, named)
        food["label"] = food["top"][0]["label"]
    return seen


def _hides_a_table(seen, cfg):
    foods = seen["foods"]
    large = max(foods, key=lambda f: area(f["box"]))
    return len(foods) <= cfg["crop"]["dishes"] \
        and area(large["box"]) >= cfg["crop"]["large"] \
        and not is_clear(large, cfg["app"])


def _first_look(eyes, image, job, raw):
    spec, finder = job[0]["crop"], eyes["detector"]
    boxes = find_foods(finder, image, raw)
    seen = _named(eyes, image, job, cut_foods(boxes, image, spec))
    if not is_own(finder):
        return seen
    if not boxes and not is_filled(seen["foods"][0], spec):
        boxes = closer_boxes(finder, image)
    elif _hides_a_table(seen, job[0]):
        small = quarter_boxes(finder, image)
        if len(small) < spec["dishes"]:
            return seen
        large = max((f["box"] + [f["score"]] for f in seen["foods"]),
                    key=area)
        boxes = [large] + small
    else:
        return seen
    return _named(eyes, image, job, cut_foods(
        boxes, image, spec)) if boxes else seen


def _second_look(eyes, image, job, looks):
    (cfg, _), (raw, foods) = job, looks
    boxes = faint_boxes(all_boxes(eyes["detector"], image, raw) if raw
                        else [], foods, cfg)
    if not boxes:
        return []
    around = boxes + [food["box"] for food in foods]
    more = clear_foods(_named(eyes, image, job, (boxes, [cut_alone(
        image, around, place, cfg["crop"]["margin"])
        for place in range(len(boxes))]))["foods"], foods, cfg)
    for food in foods:
        food["shared"] = is_shared_plate(food, more, cfg)
    return more


def read_scene(eyes, image, job):
    cfg, raw = job[0], raw_boxes(eyes["detector"], image)
    seen = _first_look(eyes, image, job, raw)
    foods = seen["foods"]
    foods += _second_look(eyes, image, job, (raw, foods))
    boxes = [food["box"] for food in foods]
    for place, food in enumerate(list(foods)):
        if is_clear(food, cfg["app"]) or not (
                food.get("shared") or place in tables(boxes, cfg["crop"])):
            continue
        rest = cut_rest(image, boxes, place, cfg["crop"]["margin"])
        found = _named(eyes, image, job, (
            [[*boxes[place], food["score"]]], [rest]))["foods"][0]
        foods[place] = dict(found, free=free_share(boxes, place),
                            shared=True)
    return seen
