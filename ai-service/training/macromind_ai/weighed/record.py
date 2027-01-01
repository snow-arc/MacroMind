EMPTY = (None, None, None)


def rounded(value):
    return None if value is None else round(value, 3)


def row(kitchen, path, group, values):
    grams, protein, carbs, fat = values
    return {"file": path, "kitchen": kitchen, "group": group,
            "grams": rounded(grams), "protein": rounded(protein),
            "carbs": rounded(carbs), "fat": rounded(fat)}
