import uuid
from collections import OrderedDict


class Pending:
    def __init__(self, limit):
        self.limit = limit
        self.items = OrderedDict()

    def keep(self, item):
        token = uuid.uuid4().hex
        self.items[token] = item
        while len(self.items) > self.limit:
            self.items.popitem(last=False)
        return token

    def food(self, token, place):
        foods = self.items[token]["foods"]
        if place >= len(foods):
            raise KeyError(place)
        return foods[place]

    def take(self, token, place):
        food = self.food(token, place)
        if food.get("answered"):
            raise KeyError(token)
        food["answered"] = True
        return food
