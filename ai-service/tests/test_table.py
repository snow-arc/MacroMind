import numpy as np
import support

from macromind_ai.infer.boxes import area, free_share, shared, tables
from macromind_ai.infer.tidy import tidy

SPEC = support.SETTINGS_ALL["crop"]


def grid(count, side, score):
    return [[0.02 + k % 5 * 0.19, 0.02 + k // 5 * 0.19, 0.02 + k % 5 * 0.19
             + side, 0.02 + k // 5 * 0.19 + side, score]
            for k in range(count)]


def test_a_table_gives_its_dishes_and_not_one_box():
    bowls, whole = grid(10, 0.12, 0.6), [0.0, 0.0, 1.0, 1.0, 0.9]
    assert tables([whole] + bowls, SPEC) == [0]
    got = tidy([whole] + bowls, SPEC)
    assert len(got) == 11 and np.allclose(got[0], whole)
    assert tables([whole] + bowls[:2], SPEC) == []
    assert len(tidy([whole] + bowls[:2], SPEC)) == 1
    assert len(tidy([whole] + grid(25, 0.12, 0.6), SPEC)) == SPEC["most"] + 1


def test_weak_boxes_count_only_on_a_table():
    weak = grid(10, 0.12, 0.45)[5:]
    assert len(tidy(grid(5, 0.12, 0.6) + weak, SPEC)) == 10
    assert len(tidy(grid(2, 0.12, 0.6) + weak, SPEC)) == 2
    assert tidy([], SPEC) == [] and tidy(weak, SPEC) == []


def test_boxes_share():
    assert area([0.0, 0.0, 0.5, 0.5]) == 0.25
    assert shared([0, 0, 1, 1], [0.2, 0.2, 0.4, 0.4]) == 1
    assert shared([0, 0, 0.1, 0.1], [0.5, 0.5, 1, 1]) == 0
    plates = [[0, 0, 1, 1], [0, 0, 0.5, 1], [0.5, 0, 1, 0.5]]
    assert free_share(plates, 0) == 0.25 and free_share(plates, 1) == 1


if __name__ == "__main__":
    support.run(globals())
