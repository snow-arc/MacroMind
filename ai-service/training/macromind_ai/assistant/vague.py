from macromind_ai.assistant.arabic import bare, tokens
from macromind_ai.assistant.negate import group_of


def which_kind(desk, memory, lost, said):
    kinds = desk.say.texts["vague"]
    for name in lost:
        kind = group_of(tokens(name)[1][0])
        if kind in kinds:
            memory.asked, memory.kind = "kind", kind
            return desk.reply(memory, said, desk.say.pick(
                "which_kind", what=desk.say.texts["groups"][kind]),
                choices=[*map(desk.say.show, kinds[kind]),
                         desk.say.texts["buttons"]["skip"]])
    return None


def usual_kind(desk, lost):
    kinds = desk.say.texts["vague"]
    found = [group_of(tokens(name)[1][0]) for name in lost]
    return [kinds[kind][0] for kind in found if kind in kinds]


def named_kind(desk, memory, items):
    if memory.asked != "kind":
        return []
    said = {bare(word) for word in items}
    return [label for label in desk.say.texts["vague"].get(memory.kind, [])
            if said.intersection(map(bare, tokens(
                desk.say.show(label))[1][1:]))][:1]
