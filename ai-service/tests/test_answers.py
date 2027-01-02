import math

from support import ALL, DISHES, NUMBERS, PHOTO, SPEC, run, subsets

from macromind_ai.nutrition.answers import adjust, solve


def test_each_single_answer():
    mixed = DISHES["mixed"]
    base = adjust(PHOTO, mixed, {}, SPEC)[0]
    assert base["grams"] == 400 and base["kcal"] == 455
    assert adjust(PHOTO, mixed, {}, SPEC)[1] == []
    for name in ALL:
        out, used = adjust(PHOTO, mixed, {name: ALL[name]}, SPEC)
        assert used == [name], (name, used)
        assert out != base, name
    out = adjust(PHOTO, mixed, {"people": 1}, SPEC)[0]
    for key in ("grams", "kcal", "protein", "carbs", "fat"):
        assert out[key] == base[key], key


def test_all_32_combinations():
    order = list(ALL)
    for kind, row in DISHES.items():
        for answers in subsets():
            out, used = adjust(PHOTO, row, answers, SPEC)
            assert used == [n for n in order if n in used], (kind, used)
            assert set(used) <= set(answers), (kind, used)
            assert out["low"] <= out["grams"] <= out["high"]
            must = set(answers) - {"pieces", "cups"}
            assert must <= set(used), (kind, used)
            if kind in ("mixed", "egg", "fish"):
                assert used == [n for n in order if n in answers]


def test_skipped_answers():
    cases = [("plain", "pieces", 3.0), ("plain", "cups", 2.0),
             ("none", "pieces", 0.0), ("none", "cups", 0.0),
             ("meat", "cups", 2.0), ("unit", "cups", 0.0)]
    for kind, name, value in cases:
        row = DISHES[kind]
        out = adjust(PHOTO, row, {name: value}, SPEC)
        assert out == (adjust(PHOTO, row, {}, SPEC)[0], []), (kind, name)


def test_zero_is_an_answer():
    unit, mixed = DISHES["unit"], DISHES["mixed"]
    state, used = solve(PHOTO, unit, {"pieces": 0.0}, SPEC)
    assert used == ["pieces"]
    assert state["grams"] == SPEC["minimum"] and state["protein"] < 1e-3
    state, used = solve(PHOTO, mixed, {"cups": 0.0}, SPEC)
    assert used == ["cups"] and state["carbs"] < PHOTO["carbs"]
    bare = dict(PHOTO, carbs=1.0, inside={})
    state, used = solve(bare, mixed, {"cups": 0.0}, SPEC)
    assert used == ["cups"] and state["carbs"] == 1.0
    state, used = solve(bare, mixed, {"cups": 0.5}, SPEC)
    assert used == ["cups"] and state["carbs"] > 1.0


def test_finite_positive_not_mutated():
    photo, row = dict(PHOTO), DISHES["mixed"]
    answers, keep = dict(ALL), dict(row)
    out = adjust(photo, row, answers, SPEC)[0]
    assert (photo, row, answers) == (PHOTO, keep, ALL)
    for key in NUMBERS:
        assert math.isfinite(out[key]) and out[key] >= 0
    assert all(grams >= 0 for grams in out["inside"].values())
    state = solve(PHOTO, row, ALL, SPEC)[0]
    macro = 4 * state["protein"] + 4 * state["carbs"] + 9 * state["fat"]
    assert out["kcal"] == round(macro)


run(globals())
