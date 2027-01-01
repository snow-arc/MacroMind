import numpy as np

INNER, SIDE = 0.25, 320
LIGHT = np.array([0.5, 1.0, 1.0])


def _colour(pixels, box):
    left, top, right, low = box[:4]
    wide, tall = (right - left) * INNER, (low - top) * INNER
    size = pixels.shape[1], pixels.shape[0]
    edges = [int(v * s) for v, s in zip(
        (left + wide, top + tall, right - wide, low - tall), size * 2)]
    part = pixels[edges[1]:edges[3] + 1, edges[0]:edges[2] + 1]
    return part.reshape(-1, 3).mean(0) if part.size else np.zeros(3)


def _groups(alike):
    group = np.arange(len(alike))
    for _ in range(len(alike)):
        group = np.array([group[row].min() for row in alike])
    return group


def main_kind(crop, boxes, spec):
    small = crop.convert("LAB")
    small.thumbnail((SIDE, SIDE))
    pixels = np.asarray(small, np.float32)
    colour = np.stack([_colour(pixels, box) for box in boxes])
    size = np.array([(b[2] - b[0]) * (b[3] - b[1]) for b in boxes])
    apart = np.linalg.norm((colour[:, None] - colour[None]) * LIGHT, axis=2)
    close = np.abs(np.log(size[:, None] / size[None])) <= np.log(
        spec["size"])
    group = _groups((apart <= spec["colour"]) & close)
    first = np.bincount(group, size).argmax()
    return [box for box, own in zip(boxes, group) if own == first]
