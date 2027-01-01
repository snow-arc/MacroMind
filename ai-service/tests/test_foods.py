import support

from macromind_ai.infer.foods import split_foods

SPEC = support.SETTINGS_ALL["crop"]


def boxes(*rows):
    return [[v / 100 for v in row] for row in rows]


def test_nested_boxes_are_one_food():
    found = split_foods(boxes((42, 14, 97, 74), (47, 13, 91, 63)), SPEC)
    assert len(found) == 1
    assert [round(v, 2) for v in found[0]] == [0.42, 0.13, 0.97, 0.74]


def test_two_plates_stay_apart():
    found = split_foods(boxes((42, 14, 97, 74), (11, 42, 39, 74),
                              (47, 13, 91, 63)), SPEC)
    assert len(found) == 2
    assert found[0][0] == 0.42


def test_crumbs_and_crowds():
    assert split_foods([], SPEC) == []
    crumb = split_foods(boxes((10, 10, 90, 90), (95, 95, 97, 97)), SPEC)
    assert len(crumb) == 1
    row = [(k * 10, 10, k * 10 + 8, 30) for k in range(9)]
    assert len(split_foods(boxes(*row), SPEC)) == SPEC["most"]


support.run(globals())
