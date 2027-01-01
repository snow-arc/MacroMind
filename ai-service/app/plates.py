from threading import Lock

from macromind_ai.nutrition.answer_input import read_answers
from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.named import (count_pieces, read_named,
                                          share_answers)
from macromind_ai.nutrition.questions import meal_questions, questions
from macromind_ai.nutrition.total import add_up
from pending import Pending
from reader import NOT_FOOD, Reader

KEPT = 1024


class Plates:
    def __init__(self, cfg):
        self.spec = cfg["answers"]
        self.reader = Reader(cfg)
        self.pending = Pending(cfg["app"]["pending"])
        self.turn, self.change = Lock(), Lock()

    def predict(self, image_bytes, raw, told=None):
        answers = read_answers(raw, self.spec)
        named = read_named(told, self.reader.model["classes"],
                           self.spec["limits"]["pieces"])
        with self.turn:
            foods = self.reader.look(image_bytes, named)
        for food in foods:
            food["crop"].thumbnail((KEPT, KEPT))
        item = {"foods": foods, "people": answers.pop("people", None)}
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
                self.reader.weigh(food)
                food["gone"] = food["label"] == NOT_FOOD
            item["people"] = answers.pop("people", None)
            food["answers"] = answers
            return dict(self.reply(item), token=token)

    def reply(self, item):
        foods = [self.show(place, food, item["people"])
                 for place, food in enumerate(item["foods"])
                 if not food.get("gone")]
        return {"foods": foods, "people": item["people"],
                "total": add_up([f["estimate"] for f in foods],
                                item["people"] or 1),
                "questions": meal_questions(self.spec) if foods else []}

    def show(self, place, food, people):
        answers = dict(food["answers"], **(
            {"people": people} if people else {}))
        estimate, used = adjust(food["photo"], food["dish"], answers,
                                self.spec)
        return {"id": place, "box": food["box"], "label": food["label"],
                "name": self.reader.naming.show(food["label"]),
                "confident": food["sure"], "known": food["known"],
                "predictions": food["top"],
                "estimate": dict(estimate, pieces=count_pieces(
                    estimate["grams"], food["dish"])),
                "used_answers": used,
                "questions": questions(food["dish"], self.spec)}
