from support import DISHES, SETTINGS, SPEC, run

from macromind_ai.config import load_config
from macromind_ai.nutrition.dishes import load_dishes
from macromind_ai.nutrition.questions import meal_questions, questions

WANT = {"mixed": ["size", "pieces", "cups", "oil"],
        "meat": ["size", "pieces", "oil"],
        "egg": ["size", "pieces", "cups", "oil"],
        "fish": ["size", "pieces", "cups", "oil"],
        "unit": ["pieces", "oil"],
        "pasta": ["size", "cups", "oil"],
        "plain": ["size", "oil"], "none": ["size", "oil"]}


def test_fields_and_order():
    for kind, row in DISHES.items():
        found = questions(row, SPEC)
        assert [q["field"] for q in found] == WANT[kind], kind
        for item in found:
            assert "{" not in item["text"] and item["text"].endswith(("؟",
                                                                     ")"))
            assert ("choices" in item) != ("max" in item)
            if "max" in item:
                whole = item["field"] == "people"
                want = (1, 1) if whole else (0, 0.5)
                assert (item["min"], item["step"]) == want


def test_texts_carry_kind_and_weight():
    mixed = questions(DISHES["mixed"], SPEC)
    assert "350" in mixed[0]["text"]
    assert "دجاج" in mixed[1]["text"] and "80" in mixed[1]["text"]
    assert "رز" in mixed[2]["text"] and "158" in mixed[2]["text"]
    unit = questions(DISHES["unit"], SPEC)[0]
    assert "حبة فلافل" in unit["text"] and "17" in unit["text"]
    assert unit["max"] == 20 and unit["step"] == 0.5
    assert mixed[2]["max"] == 10
    assert "(" not in questions(None, SPEC)[0]["text"]


def test_no_oil_question_for_dry_foods():
    dishes = load_dishes(load_config(str(SETTINGS)))
    for name in ("apple", "almonds", "honey", "pita_bread", "cucumber"):
        fields = [q["field"] for q in questions(dishes[name], SPEC)]
        assert "oil" not in fields, name
    for name in ("maqluba", "falafel", "fried_egg", "labneh", "mansaf"):
        fields = [q["field"] for q in questions(dishes[name], SPEC)]
        assert "oil" in fields, name


def test_people_question():
    item = meal_questions(SPEC)[0]
    assert item["field"] == "people" and item["min"] == item["step"] == 1


def test_choice_values():
    found = questions(None, SPEC)
    assert [c["value"] for c in found[0]["choices"]] == list(SPEC["sizes"])
    assert [c["value"] for c in found[-1]["choices"]] == list(SPEC["oils"])


run(globals())
