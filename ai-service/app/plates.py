from threading import Lock

from macromind_ai.infer.look import NOT_FOOD
from macromind_ai.inside.show import RICE, full_name, what_is_inside
from macromind_ai.inside.where import where_it_is
from macromind_ai.nutrition.answer_input import read_answers
from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.answer_parts import count_meat, with_kind
from macromind_ai.nutrition.named import (count_pieces, guess_people,
                                          read_named, share_answers)
from macromind_ai.nutrition.questions import meal_questions, questions
from macromind_ai.nutrition.total import add_up
from pending import Pending
from reader import Reader

KEPT = 1024
WHOLE = ("people", "eaten")


def edges(box):
    return [round(edge, 4) for edge in box]


class Plates:
    def __init__(self, cfg):
        self.spec, self.inside = cfg["answers"], cfg["inside"]
        self.reader = Reader(cfg)
        self.pending = Pending(cfg["app"]["pending"])
        self.turn, self.change = Lock(), Lock()

    def predict(self, image_bytes, raw, told=None):
        answers = read_answers(raw, self.spec)
        named = read_named(told, self.reader.eyes["model"]["classes"],
                           self.spec["limits"]["pieces"])
        with self.turn:
            foods = self.reader.look(image_bytes, named)
        for part in (part for food in foods for part in food["parts"]):
            part["crop"].thumbnail((KEPT, KEPT))
        item = dict({key: answers.pop(key, None) for key in WHOLE},
                    foods=foods)
        share_answers(foods, named, answers)
        return dict(self.reply(item), token=self.pending.keep(item))

    def estimate(self, token, change, raw):
        answers = read_answers(raw, self.spec)
        with self.change:
            food = self.pending.food(token, change["food"])
            item = self.pending.items[token]
            if change["label"]:
                food["label"] = self.reader.naming.resolve(
                    change["label"])["label"]
                self.reader.scale.weigh(food)
                food["gone"] = food["label"] == NOT_FOOD
            item.update({key: answers.pop(key, None) for key in WHOLE})
            food["answers"] = answers
            return dict(self.reply(item), token=token)

    def reply(self, item):
        kept = [(place, food) for place, food in enumerate(item["foods"])
                if not food.get("gone")]
        foods = [self.show(*one, item["people"]) for one in kept]
        guess = None if item["people"] else guess_people(
            [food for _, food in kept], self.spec)
        return {"foods": foods, "people": item["people"],
                "eaten": item["eaten"], "family": guess is not None,
                "total": add_up([f["estimate"] for f in foods],
                                item["people"] or 1, item["eaten"] or 1),
                "questions": meal_questions(self.spec, guess)
                if foods else []}

    def show(self, place, food, people):
        answers = dict(food["answers"], **(
            {"people": people} if people else {}))
        dish = with_kind(food["dish"], food["photo"]["inside"])
        estimate, used = adjust(food["photo"], dish, answers, self.spec)
        pieces = count_pieces(estimate["grams"], dish, answers.get("pieces"))
        meat = count_meat(food["photo"]["inside"], dish, self.spec)
        beside = food["photo"]["beside"]
        inside = what_is_inside(
            estimate, RICE if "grain" in beside else dish, self.inside)
        return {"id": place, "label": food["label"],
                "box": edges(food["box"]),
                "boxes": [edges(box) for box in food["boxes"]],
                "spots": [edges(spot) for spot in food["spots"]],
                "name": full_name(self.reader.naming.show(food["label"]),
                                  beside, self.inside),
                "confident": food["sure"], "known": food["known"],
                "predictions": [dict(guess, confidence=round(
                    guess["confidence"], 4)) for guess in food["top"]],
                "estimate": dict(estimate, pieces=pieces),
                "inside": inside, "where": where_it_is(
                    food["parts"], inside, self.reader.cfg["crop"]["margin"]),
                "used_answers": used,
                "questions": questions(dish, self.spec, meat
                                       if pieces is None else pieces)}
