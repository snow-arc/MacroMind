def choices(field, text, values, labels):
    return {"field": field, "text": text,
            "choices": [{"value": v, "label": labels[v]} for v in values]}


def number(field, text, limit):
    whole = field == "people"
    return {"field": field, "text": text, "max": limit,
            "min": 1 if whole else 0, "step": 1 if whole else 0.5}
