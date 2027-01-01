from macromind_ai.assistant.arabic import STOP, tokens
from macromind_ai.assistant.compare_talk import compare
from macromind_ai.assistant.context import settle
from macromind_ai.assistant.desk import Desk
from macromind_ai.assistant.fact_talk import asked_nutrient, values
from macromind_ai.assistant.fit import in_context
from macromind_ai.assistant.idea_talk import choose, ideas
from macromind_ai.assistant.illness import speaks_of_illness
from macromind_ai.assistant.meal_talk import (agree, correct, go_on, skip,
                                              tell)
from macromind_ai.assistant.memory import look_at, restore
from macromind_ai.assistant.negate import group_of
from macromind_ai.assistant.need_talk import need, wants_need
from macromind_ai.assistant.order import chosen
from macromind_ai.assistant.slots import read_slots
from macromind_ai.assistant.small_talk import day, health, simple
from macromind_ai.assistant.tips import find_tip, tip
from macromind_ai.assistant.vague import named_kind

HANDLERS = {
    "tell_food": tell, "tell_amount": tell, "skip": skip, "no": skip,
    "start": go_on, "yes": agree, "choose": choose, "correct": correct,
    "ask_values": values, "ask_compare": compare, "ask_suggestion": ideas,
    "ask_need": need, "tip": tip,
    "ask_day": day, "health": health, "ask_app": simple("app"),
    "greet": simple("greet"), "thanks": simple("thanks"),
    "bye": simple("bye"), "off_topic": simple("off_topic"),
    "unsure": simple("unsure")}


class Assistant:
    def __init__(self, cfg, naming):
        self.desk = Desk(cfg, naming)
        self.spec = cfg["assistant"]["chat"]
        self.sizes = cfg["answers"]["sizes"]

    def intent(self, text, slots, memory):
        if not speaks_of_illness(slots["items"]):
            if wants_need(memory, slots):
                return "ask_need"
            if slots["tip"]:
                return "tip"
        rank = self.desk.intents.rank(text)
        found = settle(rank, slots, memory, self.spec["least"])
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
        slots["foods"] = slots.get("foods") or named_kind(
            self.desk, memory, items)
        limit = next((int(w) for w in items if w.isdigit()
                      and 100 <= int(w) <= 3000), None)
        if memory.offered and limit:
            slots.setdefault("most_kcal", limit)
        slots["place"] = chosen(items, len(memory.offered))
        slots["nutrient"] = asked_nutrient(items)
        slots["tip"] = None if slots.get("told") else find_tip(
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
        out = HANDLERS[intent](self.desk, memory, slots)
        return dict(out, intent=intent, state=memory.model_dump())
