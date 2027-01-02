import math

from dish_values import (RECIPES, SPEC, VALUES, fill, looks_usual,
                         per100, view)
from support import run

from macromind_ai.inside.habits import habit_of
from macromind_ai.inside.parts import ANIMAL, SEEN
from macromind_ai.inside.recipe import changed

MEAT = [SEEN.index(part) for part in ("meat", "chicken", "fish")]


def test_meat_seen_or_not():
    for label in ("maqluba", "kabsa", "biryani", "mansaf", "mandi"):
        seen = looks_usual(label)
        bare, full = seen.copy(), seen.copy()
        bare[MEAT] = 0
        full[MEAT] *= 1.6
        least, same, most = (fill(label, one / one.sum())
                             for one in (bare, seen, full))
        assert math.isclose(same["protein"], per100(label)["protein"],
                            abs_tol=0.3), label
        assert least["protein"] < 0.5 * same["protein"] < most["protein"]
        assert not {"meat", "chicken", "fish"} & set(least["inside"]), label


def test_hidden_meat_stays():
    recipe = RECIPES["kousa_mahshi"]
    kept, added = changed(recipe, view(vegetables=0.9), VALUES.usual[
        "kousa_mahshi"], (SPEC, (), habit_of("kousa_mahshi", recipe, SPEC)))
    assert math.isclose(kept[ANIMAL].sum(), recipe[ANIMAL].sum(),
                        abs_tol=0.01) and not added.any()


def test_bread_may_hide_the_meat_but_a_stew_shows_it():
    bare = view(vegetables=0.9)
    for label in ("chicken_curry", "shawarma", "musakhan"):
        told = per100(label)["protein"]
        assert 0.4 * told < fill(label, bare)["protein"] < 0.85 * told, label
    assert "meat" not in fill("khoresh_bamieh", bare)["inside"]


def test_chicken_on_pasta_counts():
    plain = fill("pasta_tomato_sauce", view(pasta=0.7, vegetables=0.2))
    seen = view(pasta=0.5, vegetables=0.1, chicken=0.35)
    topped = fill("pasta_tomato_sauce", seen)
    assert topped["protein"] > plain["protein"] + 3
    assert "chicken" in topped["inside"] and "chicken" not in plain["inside"]
    apart = fill("pasta_tomato_sauce", seen, taken=("chicken",))
    assert math.isclose(apart["protein"], plain["protein"], abs_tol=0.01)
    assert plain["protein"] * 10 < 50


def test_tuna_in_a_salad_is_not_all_tuna():
    seen = view(vegetables=0.78, fish=0.13)
    salad, can = fill("canned_tuna", seen), per100("canned_tuna")
    assert 3 < salad["protein"] < 0.5 * can["protein"]
    assert {"vegetables", "fish"} <= set(salad["inside"])


if __name__ == "__main__":
    run(globals())
