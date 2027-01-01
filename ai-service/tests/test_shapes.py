from PIL import Image
from support import run

from macromind_ai.detect.pieces import single
from macromind_ai.detect.shapes import clusters, cut_out, overlap, union


def test_boxes_that_touch_are_one_group():
    near = [[0, 0, 10, 10], [11, 0, 21, 10]]
    groups = clusters([*near, [60, 60, 70, 70]])
    assert sorted(map(len, groups)) == [1, 2]
    assert union(near) == [0, 0, 21, 10]
    assert overlap([0, 0, 4, 4], [2, 2, 6, 6]) == 4


def test_cut_out_keeps_the_places():
    image, boxes = cut_out(Image.new("RGB", (100, 50)), [[20, 10, 40, 30]],
                           [10, 0, 60, 50])
    assert image.size == (50, 50) and boxes == [[0.2, 0.2, 0.6, 0.6]]


def test_a_box_around_all_pieces_is_dropped():
    pieces = [[0.0, 0.0, 0.3, 0.3, 0.9], [0.4, 0.0, 0.7, 0.3, 0.9],
              [0.0, 0.4, 0.3, 0.7, 0.9]]
    assert single([*pieces, [0.0, 0.0, 0.7, 0.7, 0.8]]) == pieces


run(globals())
