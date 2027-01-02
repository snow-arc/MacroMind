from macromind_ai.detect.alike import main_kind
from macromind_ai.detect.pieces import find_pieces, load_counter
from macromind_ai.infer.crop import window
from macromind_ai.meal.counted import at_least, by_pieces, side_share
from macromind_ai.meal.said import heaped, load_said, told_sizes
from macromind_ai.meal.sizes import best_count


class Pieces:
    def __init__(self, cfg, device):
        self.spec, self.margin = cfg["pieces"], cfg["crop"]["margin"]
        self.counter = load_counter(self.spec, device)
        self.said = load_said(cfg["words"]["file"])

    def _groups(self, crop):
        boxes = find_pieces(self.counter, crop)
        groups = {len(boxes): boxes} if boxes else {}
        if 2 <= len(boxes) <= self.spec["few"]:
            main = main_kind(crop, boxes, self.spec)
            groups[len(main)] = main
        return groups

    def weigh(self, food, dish, photo):
        food["counted"] = []
        if self.counter is None or not (dish["unit"] or dish["bit"]):
            return None
        groups = self._groups(food["crop"])
        if not groups:
            return None
        guess = photo["grams"] * side_share(food["rank"], self.spec)
        told = told_sizes(self.said, food["label"], food["view"][0],
                          self.spec)
        count, size = best_count((guess, told), dish, groups, self.spec)
        if dish["whole"] and size >= dish["whole"]:
            return at_least(photo, size)
        food["counted"] = groups[count]
        heap = heaped(self.said, food, count, self.spec)
        return by_pieces(dict(photo, pieces=count, heap=heap), size,
                         self.spec)

    def spots(self, food):
        left, top, right, low = window(food["box"], self.margin)
        return [[left + (right - left) * (piece[0] + piece[2]) / 2,
                 top + (low - top) * (piece[1] + piece[3]) / 2]
                for piece in food.get("counted", [])]
