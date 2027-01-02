LOAF = frozenset("رغيف برغيف رغيفين برغيفين ارغفه".split())
BREAD = frozenset(("pita_bread", "brown_bread", "white_bread"))
FILLED = {"falafel": "falafel_sandwich", "labneh": "labneh_sandwich",
          "dajaj_mashwi": "chicken_sandwich",
          "grilled_chicken_breast": "chicken_sandwich"}


def filled_loaves(items, foods):
    loaves = {food["end"] for food in foods if food["label"] in BREAD
              and LOAF.intersection(items[food["place"]:food["end"]])}
    inside = {food["place"] for food in foods if food["place"] in loaves
              and not items[food["place"]].startswith("و")}
    return [dict(food, label=FILLED.get(food["label"], food["label"]))
            if food["place"] in inside else food for food in foods
            if food["label"] not in BREAD or food["end"] not in inside]
