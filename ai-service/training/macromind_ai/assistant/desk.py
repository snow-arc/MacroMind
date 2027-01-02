from macromind_ai.assistant.foods import name_index
from macromind_ai.assistant.intent import Intents
from macromind_ai.assistant.known import (MACROS, SUMS, Pantry,
                                          read_config)
from macromind_ai.assistant.plan import Plan
from macromind_ai.assistant.say import Say
from macromind_ai.data.names import display


class Desk:
    def __init__(self, cfg, naming):
        self.spec, self.cfg = cfg["assistant"], cfg
        self.pantry = Pantry(cfg, naming.table, naming.dishes)
        tags = read_config(self.spec["tags"], "tags")
        self.index = name_index(
            naming.names, {k: v["aliases"] for k, v in tags.items()},
            read_config(self.spec["aliases"], "aliases"))
        self.index = {key: label for key, label in self.index.items()
                      if label in self.pantry.tags}
        self.intents = Intents(self.spec["intents"], self.index,
                               self.spec["intent"])
        self.say = Say(self.spec["texts"],
                       lambda label: display(naming.names, label))
        self.plan = Plan(cfg, self.pantry)

    def reply(self, memory, *texts, **more):
        return {"text": " ".join(t for t in texts if t), "choices": [],
                "cards": [], "ready": False, **more, "state": memory}

    def care(self, memory, labels):
        banned = set(memory.wants.avoid)
        if memory.wants.vegetarian:
            banned |= {"meat", "chicken", "fish"}
        said = [self.say.warning(sorted(
            banned & set(self.pantry.tags[x]["groups"])), x) for x in labels]
        if memory.careful:
            said.append(self.say.pick("care"))
        return " ".join(text for text in said if text)

    def buttons(self, field):
        table = self.say.texts["buttons"]
        kind = "number" if field in ("pieces", "cups") else field
        shown = [label for label, _ in table.get(kind, [])]
        return [*shown, table["skip"]]

    def card(self, labels, share=1.0, note="", value=None):
        value = value or self.pantry.total(labels, share)
        return {"foods": [{"label": label, "name": self.say.show(label)}
                          for label in labels], "share": share, "note": note,
                **{key: round(value[key], 1 if key in MACROS else None)
                   for key in SUMS}}
