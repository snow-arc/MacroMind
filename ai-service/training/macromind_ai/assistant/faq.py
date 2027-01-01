from macromind_ai.assistant.arabic import forms


def best_answer(items, table):
    said = {form for word in items for form in forms(word)}
    said |= {" ".join(pair) for pair in zip(items, items[1:])}
    scored = [(len(said.intersection(row["words"])), -place, row["say"])
              for place, row in enumerate(table)]
    most = max(scored)
    return most[2] if most[0] else None
