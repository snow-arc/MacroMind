import os
import tomllib

from macromind_ai.config import CONFIG_DIR


def plain(value):
    return f"{value:g}" if isinstance(value, float) else str(value)


class Say:
    def __init__(self, name, show):
        with open(os.path.join(CONFIG_DIR, name), "rb") as fh:
            self.texts = tomllib.load(fh)
        self.show = show

    def pick(self, key, turn=0, **values):
        said = self.texts["says"][key]
        text = said if isinstance(said, str) else said[turn % len(said)]
        return text.format(**{k: plain(v) for k, v in values.items()})

    def foods(self, labels):
        return " و".join(self.show(label) for label in labels)

    def warning(self, groups, label):
        shown = [self.texts["groups"][g] for g in groups
                 if g in self.texts["groups"]]
        return self.pick("has", name=self.show(label),
                         what=" و".join(shown)) if shown else ""

    def answer(self, field, value):
        if field in ("people", "eaten"):
            table, shown = self.texts["shown"][field], f"{value:g}"
            more = table["many" if value > 10 else "more"]
            return table.get(shown, more).format(value=shown)
        shown = self.texts["shown"][field]
        return shown[value] if isinstance(shown, dict) else shown.format(
            value=plain(value))


def ask(say, item, dish):
    texts, field = say.texts["ask"], item["field"]
    if field == "pieces":
        return texts["unit"].format(unit=dish["unit"]["ar"]) \
            if dish["unit"] else texts[dish["protein"]]
    if field == "cups":
        return texts["cups"].format(
            starch=say.texts["starch"][dish["starch"]])
    if field == "size" and not dish:
        return texts["size_unknown"]
    return texts[field].format(
        grams=plain(dish["portion_g"]) if dish else "")
