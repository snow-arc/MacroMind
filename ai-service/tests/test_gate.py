import numpy as np
import support

from macromind_ai.inside.eye import look_inside
from macromind_ai.inside.gate import fit_gate, food_chance, is_food, unit
from macromind_ai.inside.rules import CLASSES, read_rules

SPEC = support.SETTINGS_ALL["inside"]["gate"]


def clouds(seed):
    rng = np.random.default_rng(seed)
    first, second = np.zeros(32), np.zeros(32)
    first[0], second[1] = 6, 6
    return rng.normal(size=(300, 32)) + first, \
        rng.normal(size=(900, 32)) + second


def test_food_and_other_things_are_told_apart():
    food, other = clouds(1)
    gate = fit_gate([(food[:200], True, 0.6), (food[200:], True, 0.4),
                     (other, False, 1.0)], SPEC)
    food, other = clouds(2)
    assert (food_chance(gate, food) >= 0.5).mean() > 0.98
    assert (food_chance(gate, other) >= 0.5).mean() < 0.02
    near, far = food_chance(gate, food[:5]), food_chance(gate, 9 * food[:5])
    assert np.allclose(near, far) and np.allclose(
        np.linalg.norm(unit(food), axis=1), 1)


def test_without_the_model_nothing_is_refused():
    foods = [{"patches": 0, "view": np.zeros((1, 4))} for _ in range(3)]
    look_inside(None, foods)
    assert all(food["chance"] == 1 and food["seen"] is None
               and "patches" not in food for food in foods)


def test_a_sure_name_needs_less_proof():
    spec = support.SETTINGS_ALL["inside"]
    cases = ((True, True, 0.3, 1.0, True), (False, True, 0.3, 0.5, False),
             (False, True, 0.6, 0.5, True), (False, True, 0.6, 0.3, False),
             (False, False, 0.6, 0.5, False), (False, False, 0.9, 0.3, True))
    for sure, known, chance, score, want in cases:
        assert is_food({"sure": sure, "known": known, "chance": chance,
                        "top": [{"score": score, "usual": 1.0}]},
                       spec) == want


def test_what_a_dish_may_hold():
    names = ["falafel", "maqluba", "kunafah", "pineapple", "tea", "unknown"]
    allowed, main = read_rules(support.SETTINGS_ALL, names)
    may = [{c for c, yes in zip(CLASSES, row) if yes} for row in allowed]
    assert "meat" not in may[0] and "legumes" in may[0]
    assert {"meat", "chicken", "grain"} <= may[1]
    assert "sweets" in may[2] and "meat" not in may[2]
    assert [CLASSES[k] if k >= 0 else None for k in main] == [
        "legumes", None, "sweets", "fruit", "drink", None]
    assert may[5] == set(CLASSES)


if __name__ == "__main__":
    support.run(globals())
