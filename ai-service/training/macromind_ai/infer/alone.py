from macromind_ai.infer.crop import cut, window

GREY = (127, 127, 127)


def _pixels(box, size):
    return [round(v * s) for v, s in zip(box[:4], size * 2)]


def _touch(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) \
        and min(a[3], b[3]) > max(a[1], b[1])


def cut_rest(image, boxes, place, margin):
    image = image.copy()
    for other in boxes[:place] + boxes[place + 1:]:
        image.paste(GREY, _pixels(other, image.size))
    return cut(image, boxes[place][:4], margin)


def cut_alone(image, boxes, place, margin):
    box = boxes[place]
    around = window(box, margin)
    beside = [other for k, other in enumerate(boxes)
              if k != place and _touch(around, other)]
    if not beside:
        return cut(image, box[:4], margin)
    edges = _pixels(box, image.size)
    inside, image = image.crop(edges), image.copy()
    for other in beside:
        image.paste(GREY, _pixels(other, image.size))
    image.paste(inside, edges[:2])
    return cut(image, box[:4], margin)
