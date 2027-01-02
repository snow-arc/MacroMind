import numpy as np
import support

from macromind_ai.inside.firm import firm_parts, is_filled
from macromind_ai.inside.parts import PARTS, SEEN

SPEC = support.SETTINGS_ALL["crop"]
LEAST = support.SETTINGS_ALL["inside"]["firm"]


def test_a_little_meat_everywhere_is_no_meat():
    seen = np.full(len(SEEN), 0.05)
    seen[PARTS.index("vegetables")] = 0.25
    greens = np.full(256, 1 + PARTS.index("vegetables"))
    firm = firm_parts(seen, greens, LEAST)
    assert firm[PARTS.index("meat")] == firm[PARTS.index("egg")] == 0
    assert abs(firm.sum() - 1) < 1e-9
    greens[:80] = 1 + PARTS.index("meat")
    assert firm_parts(seen, greens, LEAST)[PARTS.index("meat")] > 0.2
    assert firm_parts(None, greens, LEAST) is None
    assert (firm_parts(seen, np.zeros(256, int), LEAST) == seen).all()


def test_a_small_bowl_does_not_fill_the_photo():
    cells = np.zeros(256, int)
    cells[:40] = 3
    assert not is_filled({"chance": 0.99, "cells": cells}, SPEC)
    assert is_filled({"chance": 0.99, "cells": np.ones(256)}, SPEC)
    assert is_filled({"chance": 0.99, "cells": None}, SPEC)
    assert not is_filled({"chance": 0.5, "cells": np.ones(256)}, SPEC)


if __name__ == "__main__":
    support.run(globals())
