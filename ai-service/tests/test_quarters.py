import numpy as np
import support
from PIL import Image
from test_faint import LEFT

from macromind_ai.infer import closer, quarters

CFG = support.SETTINGS_ALL


def test_pieces_cut_by_a_quarter_do_not_count():
    closer.find_boxes = lambda finder, image, drinks: [
        [0.2, 0.2, 0.5, 0.5, 0.8], [0.6, 0.3, 1.0, 0.6, 0.8]]
    got = quarters.quarter_boxes({"spec": CFG["crop"]},
                                 Image.new("RGB", (100, 100)))
    assert all(box[2] - box[0] < 0.2 or box[2] > 0.99 for box in got)
    assert len(got) == 6 and np.allclose(sorted(got)[0][:2], [0.12, 0.12])


def test_only_a_crowded_photo_is_looked_at_in_quarters():
    kept = quarters.inside
    quarters.inside = lambda finder, image, view: [[*LEFT, 0.5]]
    finder = {"spec": CFG["crop"]}
    dots = [[0.05 * k, 0.0, 0.05 * k + 0.04, 0.05, 0.3] for k in range(20)]
    few = dots[:CFG["crop"]["many"] - 1]
    assert quarters.all_boxes(finder, None, few) == few
    assert len(quarters.all_boxes(finder, None, dots)) > len(dots)
    quarters.inside = kept


if __name__ == "__main__":
    support.run(globals())
