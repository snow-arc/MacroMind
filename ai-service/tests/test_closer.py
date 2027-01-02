import numpy as np
import support
import torch
from PIL import Image

from macromind_ai.infer import closer, crop, foods

SPEC = support.SETTINGS_ALL["crop"]


def finder(image, drinks=False):
    page = np.asarray(image.convert("L")) > 128
    rows, columns = page.any(1).nonzero()[0], page.any(0).nonzero()[0]
    if not len(rows):
        return [[0.0, 0.0, 1.0, 1.0, 0.0]]
    tall, wide = page.shape
    box = [columns[0] / wide, rows[0] / tall, (columns[-1] + 1) / wide,
           (rows[-1] + 1) / tall]
    share = (box[2] - box[0]) * (box[3] - box[1])
    return [[*box, min(0.9, 0.3 + 2 * share)]]


def looked(box):
    page = np.zeros((400, 600), np.uint8)
    page[box[1]:box[3], box[0]:box[2]] = 255
    image = Image.fromarray(page).convert("RGB")
    detector = {"side": 640, "spec": SPEC}
    for module in (closer, crop):
        module.find_boxes = lambda _, seen, drinks: finder(seen)
    return foods.own_boxes(detector, image), closer.closer_boxes(
        detector, image)


def test_a_small_food_is_found_by_looking_closer():
    first, second = looked((60, 300, 120, 360))
    assert first == [] and len(second) == 1
    assert np.allclose(second[0][:4], [0.1, 0.75, 0.2, 0.9], atol=0.01)
    assert second[0][4] >= SPEC["own_threshold"]


def test_nothing_is_made_up_where_nothing_is_seen():
    first, second = looked((0, 0, 0, 0))
    assert first == [] and second == []


def test_boxes_stay_inside_the_photo():
    for box in ((0, 0, 40, 40), (560, 360, 600, 400), (280, 0, 330, 40)):
        _, second = looked(box)
        found = torch.tensor(second)
        assert len(found) == 1 and (found[:, :4] >= 0).all() \
            and (found[:, :4] <= 1).all()


if __name__ == "__main__":
    support.run(globals())
