from typing import Annotated, Literal

from pydantic import BaseModel, Field, ValidationError

Label = Annotated[str, Field(max_length=40)]
Asked = Literal["food", "kind", "people", "size", "pieces", "cups", "oil",
                "sex", "age", "height", "weight", "move"]
Meal = Literal["breakfast", "lunch", "dinner", "snack"]
Count = Annotated[float, Field(ge=0, le=20)]
Grams = Annotated[float, Field(gt=0, le=5000)]


class Given(BaseModel):
    size: Literal["very_small", "small", "normal", "large",
                  "very_large"] | None = None
    cups: float | None = Field(None, ge=0, le=10)
    oil: Literal["low", "normal", "high"] | None = None
    people: int | None = Field(None, ge=1, le=20)
    eaten: float | None = Field(None, gt=0, le=4)


class Wants(BaseModel):
    meal: Meal | None = None
    wish: list[Label] = Field([], max_length=8)
    most_kcal: int | None = Field(None, ge=50, le=10000)
    avoid: list[Label] = Field([], max_length=30)
    include: list[Label] = Field([], max_length=8)
    vegetarian: bool = False


class Offer(BaseModel):
    foods: list[Label] = Field(min_length=1, max_length=8)
    share: float = Field(1.0, gt=0, le=2)


class Need(BaseModel):
    sex: Literal["m", "f"] | None = None
    age: float | None = Field(None, ge=10, le=100)
    height: float | None = Field(None, ge=120, le=220)
    weight: float | None = Field(None, ge=30, le=250)
    move: Literal["low", "light", "medium", "high"] | None = None


class SeenPart(BaseModel):
    part: str = Field("", max_length=20)
    name: str = Field(max_length=40)
    grams: float = Field(0, ge=0, le=50000)
    protein: float = Field(0, ge=0, le=5000)


class Pictured(BaseModel):
    foods: list[Label] = Field([], max_length=8)
    kcal: float = Field(0, ge=0, le=50000)
    protein: float = Field(0, ge=0, le=5000)
    carbs: float = Field(0, ge=0, le=5000)
    fat: float = Field(0, ge=0, le=5000)
    guess: int | None = Field(None, ge=1, le=20)
    inside: list[SeenPart] = Field([], max_length=24)


class Memory(BaseModel):
    turn: int = Field(0, ge=0, le=100000)
    asked: Asked | None = None
    foods: list[Label] = Field([], max_length=8)
    kind: Label | None = None
    meal: Meal | None = None
    counts: dict[Label, Count] = Field({}, max_length=8)
    weights: dict[Label, Grams] = Field({}, max_length=8)
    given: Given = Given()
    skipped: list[Asked] = Field([], max_length=6)
    wants: Wants = Wants()
    seen: list[Label] = Field([], max_length=200)
    offered: list[Offer] = Field([], max_length=6)
    about: list[Label] = Field([], max_length=8)
    before: list[Label] = Field([], max_length=8)
    topic: Literal["compare", "day", "values"] | None = None
    careful: bool = False
    unsafe: bool = False
    done: bool = False
    pictured: Pictured | None = None
    need: Need = Need()
    need_open: bool = False


def restore(raw, known):
    try:
        memory = Memory.model_validate(raw or {})
    except ValidationError:
        return Memory()
    for name in ("foods", "seen", "about", "before"):
        setattr(memory, name, [x for x in getattr(memory, name)
                               if x in known])
    memory.counts = {k: v for k, v in memory.counts.items() if k in known}
    memory.weights = {k: v for k, v in memory.weights.items() if k in known}
    memory.offered = [offer for offer in memory.offered
                      if all(x in known for x in offer.foods)]
    return memory


def new_meal(memory):
    memory.foods, memory.given = [], Given()
    memory.counts, memory.weights = {}, {}
    memory.skipped, memory.meal, memory.pictured = [], None, None


def look_at(memory, photo, known):
    foods = [x for x in photo["foods"] if x in known]
    fixing = memory.asked == "food" and foods == memory.foods
    memory.pictured = Pictured(**dict(photo, foods=foods))
    if foods != memory.foods:
        memory.foods, memory.about = list(foods), list(foods)
        memory.given = Given()
        memory.counts, memory.weights = {}, {}
    memory.asked, memory.done = "food" if fixing else None, True


def photo_fields(memory):
    given = memory.given.model_dump(exclude_none=True)
    out = {key: value if isinstance(value, str) else f"{value:g}"
           for key, value in given.items()}
    if memory.foods and memory.foods[0] in memory.weights:
        out["grams"] = f"{memory.weights[memory.foods[0]]:g}"
    named = [f"{x}={memory.counts[x]:g}" if x in memory.counts else x
             for x in memory.foods]
    return dict(out, foods=",".join(named)) if named else out
