from macromind_ai.data.names import display, load_names, resolve_label
from macromind_ai.nutrition.dishes import load_dishes
from macromind_ai.nutrition.lookup import for_dish, load_table


class Naming:
    def __init__(self, cfg):
        self.names = load_names(cfg)
        self.table = load_table(cfg)
        self.dishes = load_dishes(cfg)

    def show(self, label):
        return display(self.names, label)

    def about(self, label):
        return {"label": label, "name": self.show(label),
                "nutrition": for_dish(self.table, label)}

    def resolve(self, text):
        return self.about(resolve_label(self.names, text))

    def usual(self, label):
        return self.table.get(label, {}).get("per100")
