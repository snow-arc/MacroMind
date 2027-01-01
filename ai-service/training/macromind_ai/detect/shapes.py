from macromind_ai.infer.foods import area


def overlap(a, b):
    return area([max(a[0], b[0]), max(a[1], b[1]),
                 min(a[2], b[2]), min(a[3], b[3])])


def union(boxes):
    return [edge(b[k] for b in boxes) for k, edge in enumerate((
        min, min, max, max))]


def _near(a, b):
    gap_x = max(a[0], b[0]) - min(a[2], b[2])
    gap_y = max(a[1], b[1]) - min(a[3], b[3])
    size = min(a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1])
    return max(gap_x, gap_y) < 0.35 * size


def clusters(boxes):
    groups = []
    for box in boxes:
        hit = [g for g in groups if any(_near(box, b) for b in g)]
        groups = [g for g in groups if g not in hit] + [
            [box] + [b for g in hit for b in g]]
    return groups


def cut_out(image, boxes, cut):
    wide, tall = cut[2] - cut[0], cut[3] - cut[1]
    inside = [[round(min(1, max(0, v)), 4) for v in (
        (b[0] - cut[0]) / wide, (b[1] - cut[1]) / tall,
        (b[2] - cut[0]) / wide, (b[3] - cut[1]) / tall)] for b in boxes]
    return image.crop([round(v) for v in cut]), inside
