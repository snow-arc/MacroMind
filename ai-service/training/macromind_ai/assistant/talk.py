from macromind_ai.assistant.after_photo import read_after
from macromind_ai.assistant.arabic import STOP, tokens
from macromind_ai.assistant.beside import gives_amount, points_at, remove
from macromind_ai.assistant.changes import answers_now, changes_of, removals
from macromind_ai.assistant.compare_talk import compare
from macromind_ai.assistant.context import settle
from macromind_ai.assistant.desk import Desk
from macromind_ai.assistant.fact_talk import asked_nutrient, values
from macromind_ai.assistant.fit import in_context
from macromind_ai.assistant.idea_talk import choose, ideas
from macromind_ai.assistant.illness import speaks_of_illness
from macromind_ai.assistant.inside_talk import inside
from macromind_ai.assistant.inside_words import asks_inside
from macromind_ai.assistant.meal_talk import (agree, correct, go_on, skip,
                                              tell)
from macromind_ai.assistant.memory import look_at, restore
from macromind_ai.assistant.negate import group_of
from macromind_ai.assistant.need_talk import need, wants_need
from macromind_ai.assistant.order import chosen
from macromind_ai.assistant.part_talk import asked_part, part_of
from macromind_ai.assistant.photo_talk import about_photo, photo_topic
from macromind_ai.assistant.slots import read_slots
from macromind_ai.assistant.small_talk import day, health, simple
from macromind_ai.assistant.tips import find_tip, tip
from macromind_ai.assistant.vague import named_kind

HANDLERS = {
    "tell_food": tell, "tell_amount": tell, "skip": skip, "no": skip,
    "start": go_on, "yes": agree, "choose": choose, "correct": correct,
    "ask_values": values, "ask_compare": compare, "ask_suggestion": ideas,
    "ask_need": need, "tip": tip, "about_photo": about_photo,
    "remove": remove, "ask_inside": inside, "ask_part": part_of,
    "ask_day": day, "health": health, "ask_app": simple("app"),
    "greet": simple("greet"), "thanks": simple("thanks"),
    "bye": simple("bye"), "off_topic": simple("off_topic"),
    "unsure": simple("unsure")}


SWAP = frozenset("بديل بدل بدال بدائل بدايل".split())


def after_photo(memory, slots):
    if slots.get("gone"):
        return "remove"
    if slots["photo_topic"]:
        return "about_photo"
    fixing = memory.pictured and memory.asked == "food"
    if points_at(memory, slots) or fixing and slots.get("foods"):
        return "correct"
    told = slots.get("eaten") or slots.get("without")
    return "tell_amount" if memory.pictured and told else None


class Assistant:
    def __init__(self, cfg, naming):
        self.desk = Desk(cfg, naming)
        self.spec = cfg["assistant"]["chat"]
        self.sizes = cfg["answers"]["sizes"]

    def intent(self, text, slots, memory):
        if not speaks_of_illness(slots["items"]):
            if wants_need(memory, slots):
                return "ask_need"
            if asks_inside(slots["items"], memory, slots):
                return "ask_inside"
            if slots["part"]:
                return "ask_part"
            special = after_photo(memory, slots)
            if special:
                return special
            if slots["tip"]:
                return "tip"
        rank = self.desk.intents.rank(text)
        found = settle(rank, slots, memory, self.spec["least"])
        if found == "ask_values" and gives_amount(memory, slots):
            return "tell_food"
        if not memory.offered:
            return found
        if slots["place"] is not None or found == "yes":
            return "choose"
        return "ask_suggestion" if found in ("no", "skip") else found

    def read(self, text, memory, today):
        items = tokens(text)[1] or [STOP]
        slots = in_context(read_slots(text, self.desk.index), memory.asked,
                           items, self.sizes)
        if memory.offered and items[0] == "لا" and items[1:2] != [STOP]:
            slots["denied"] = slots.get("foods", []) + [
                g for g in map(group_of, items[1:2]) if g]
        if memory.pictured:
            slots = read_after(" ".join(items), slots, memory.pictured.foods)
        slots["photo_topic"] = photo_topic(items, memory)
        slots["foods"] = slots.get("foods") or named_kind(
            self.desk, memory, items)
        limit = next((int(w) for w in items if w.isdigit()
                      and 100 <= int(w) <= 3000), None)
        if memory.offered and limit:
            slots.setdefault("most_kcal", limit)
        slots["place"] = chosen(items, len(memory.offered))
        if SWAP.intersection(items) and not (slots.get("told")
                                             and slots["foods"]):
            slots["avoid"] = slots.get("avoid", []) + slots.pop("foods", [])
        return self.questions(slots, items, memory, today)

    def questions(self, slots, items, memory, today):
        ate = slots.get("told") and slots["foods"]
        slots["nutrient"] = asked_nutrient(items)
        slots["part"] = None if slots.get("told") or slots["nutrient"] \
            else asked_part(items, memory, slots)
        slots["tip"] = None if ate else find_tip(
            items, self.desk.say.texts["tips"])
        goal = (today or {}).get("goal_kcal")
        slots["left"] = goal - (today.get("kcal") or 0) if goal else None
        return dict(slots, items=items, today=today)

    def reply(self, text, state=None, today=None, photo=None):
        text = text[:self.spec["longest"]].encode(
            "utf-8", "ignore").decode()
        memory = restore(state, self.desk.pantry.tags)
        if photo:
            look_at(memory, photo, self.desk.pantry.tags)
        slots = self.read(text, memory, today)
        intent = self.intent(text, slots, memory)
        memory.turn = (memory.turn + 1) % 1000
        if intent not in ("ask_day", "ask_compare", "ask_values"):
            memory.topic = None
        before = answers_now(memory)
        if memory.pictured and intent != "correct":
            memory.asked = None
        out = HANDLERS[intent](self.desk, memory, slots)
        renamed, gone = out.pop("renamed", None), out.pop("gone", [])
        changes = changes_of(memory, before, renamed) + removals(gone) \
            if memory.pictured else []
        return dict(out, intent=intent, changes=changes,
                    state=memory.model_dump())
