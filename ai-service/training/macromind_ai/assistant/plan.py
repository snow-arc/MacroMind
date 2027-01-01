from macromind_ai.assistant.known import MACROS
from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.questions import meal_questions, questions


class Plan:
    def __init__(self, cfg, pantry):
        told = cfg["answers"]["trust"]
        self.spec = dict(cfg["answers"], trust=dict(
            dict.fromkeys(told, 1.0), oil=told["oil"]))
        self.chat, self.pantry = cfg["assistant"]["chat"], pantry

    def dish(self, memory):
        return self.pantry.dishes.get(memory.foods[0]) \
            if memory.foods else None

    def fits(self, field, label):
        if label is None:
            return field in ("people", "size")
        dish = self.pantry.dishes[label]
        if field == "people":
            return not dish["unit"]
        fat = self.pantry.table[label]["per100"]["fat"]
        sweet = {"sugar", "fruit", "nuts"} & self.pantry.groups([label])
        return field != "oil" or (fat >= self.chat["oily"]
                                  and not sweet and not dish["unit"])

    def next(self, memory):
        main = memory.foods[0] if memory.foods else None
        if not main and "food" not in memory.skipped:
            return {"field": "food"}
        given = memory.given.model_dump(exclude_none=True)
        done = {*given, *memory.skipped} - {"food"}
        if main in memory.counts:
            done.add("pieces")
        if main in memory.weights:
            done |= {"size", "pieces", "cups"}
        items = {q["field"]: q for q in [*meal_questions(self.spec),
                 *questions(self.dish(memory), self.spec)]}
        wanted = [f for f in self.chat["order"] if f in items
                  and f not in done and self.fits(f, main)]
        full = len(done) >= self.chat["most_questions"]
        return items[wanted[0]] if wanted and not full else None

    def guess(self, memory):
        total = dict.fromkeys(("grams", "kcal", *MACROS), 0.0)
        given = memory.given.model_dump(exclude_none=True)
        people = given.pop("people", 1)
        if "cups" in given:
            given["cups"] /= people
        for place, label in enumerate(memory.foods):
            answers = {} if place else dict(given)
            if label in memory.counts:
                answers["pieces"] = memory.counts[label] / people
            if label in memory.weights:
                answers["grams"] = memory.weights[label] / people
            found, _ = adjust(self.pantry.values(label),
                              self.pantry.dishes[label], answers, self.spec)
            total = {key: total[key] + found[key] for key in total}
        return total
