ORDER = {"اول": 0, "ثاني": 1, "تاني": 1, "ثالث": 2, "تالت": 2, "اخير": -1}


def chosen(items, count):
    for word in items:
        bare = word.removeprefix("ال").removesuffix("ه")
        if (bare != word or len(items) == 1) and bare in ORDER \
                and ORDER[bare] < count:
            return ORDER[bare]
    return None
