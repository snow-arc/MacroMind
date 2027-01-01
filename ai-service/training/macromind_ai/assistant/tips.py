from macromind_ai.assistant.arabic import forms


def find_tip(items, table):
    said = {form for word in items for form in forms(word)}
    found = [row for row in table
             if all(said.intersection(group) for group in row["need"])]
    best = max(found, key=lambda row: len(row["need"]), default=None)
    return best["say"] if best else None


def tip(desk, memory, slots):
    return desk.reply(memory, slots["tip"],
                      choices=desk.say.texts["buttons"]["start"][1:2])
