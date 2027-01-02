import random

from macromind_ai.assistant.taste import meal_of, score

MEATS = {"meat", "chicken", "fish"}
PLAIN = {"gluten"}


def candidates(pantry, meal):
    for idea in pantry.ideas:
        if not meal or idea["meal"] == meal:
            yield idea["foods"], idea["note"]
    for label, tags in pantry.tags.items():
        if tags["home"] and (not meal or meal in tags["meals"]):
            if set(tags["groups"]) - PLAIN or meal == "snack":
                yield [label], ""
            if meal != "snack" and tags["goes_with"]:
                yield [label, *tags["goes_with"][:2]], ""


def allowed(pantry, labels, wants, least):
    banned = set(wants.get("avoid", [])) | set(wants.get("seen", []))
    if wants.get("vegetarian"):
        banned |= MEATS
    parts = pantry.groups(labels) | set(labels)
    return len(set(wants.get("include", [])) & parts) >= least \
        and not banned & parts


def fitting(pantry, labels, wants, spec):
    limit = wants.get("most_kcal") or spec["most_kcal"]
    small = wants.get("meal") == "snack" or "sweet" in wants.get("wish", [])
    least = 0 if small else spec["least_protein"]
    for share in spec["shares"]:
        value = pantry.total(labels, share)
        if value["kcal"] <= limit and value["protein"] >= least:
            return share, value
    return None, None


def suggest(pantry, wants, spec, seed):
    asked, out = len(set(wants.get("include", []))), []
    for least in range(asked, min(asked, 1) - 1, -1):
        used = {label for idea in out for label in idea["foods"]}
        out += [idea for idea in _ideas(pantry, wants, spec, (seed, least))
                if not used & set(idea["foods"])]
    return out[:spec["count"]]


def _ideas(pantry, wants, spec, job):
    rng, found = random.Random(job[0]), []
    for labels, note in candidates(pantry, meal_of(wants)):
        if not allowed(pantry, labels, wants, job[1]):
            continue
        share, value = fitting(pantry, labels, wants, spec)
        if share:
            worth = score(pantry, (labels, value), wants, spec)
            found.append((worth + rng.random() * spec["variety"],
                          labels, share, note))
    picked, used = [], set()
    for _, labels, share, note in sorted(found, key=lambda f: -f[0]):
        if not used & set(labels) and len(picked) < spec["count"]:
            picked.append({"foods": labels, "share": share, "note": note})
            used |= set(labels)
    return picked
