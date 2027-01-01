from typing import Annotated, Literal

from pydantic import BaseModel, Field, ValidationError

Label = Annotated[str, Field(max_length=40)]
Asked = Literal["food", "kind", "people", "size", "pieces", "cups", "oil"]
Count = Annotated[float, Field(ge=0, le=20)]


class Given(BaseModel):
    size: Literal["very_small", "small", "normal", "large",
                  "very_large"] | None = None
    cups: float | None = Field(None, ge=0, le=10)
    oil: Literal["low", "normal", "high"] | None = None
    people: int | None = Field(None, ge=1, le=20)


class Wants(BaseModel):
    meal: Literal["breakfast", "lunch", "dinner", "snack"] | None = None
    wish: list[Label] = Field([], max_length=8)
    most_kcal: int | None = Field(None, ge=50, le=10000)
    avoid: list[Label] = Field([], max_length=30)
    include: list[Label] = Field([], max_length=8)
    vegetarian: bool = False


class Offer(BaseModel):
    foods: list[Label] = Field(min_length=1, max_length=8)
    share: float = Field(1.0, gt=0, le=2)


class Memory(BaseModel):
    turn: int = Field(0, ge=0, le=100000)
    asked: Asked | None = None
    foods: list[Label] = Field([], max_length=8)
    kind: Label | None = None
    counts: dict[Label, Count] = Field({}, max_length=8)
    given: Given = Given()
    skipped: list[Asked] = Field([], max_length=6)
    wants: Wants = Wants()
    seen: list[Label] = Field([], max_length=200)
    offered: list[Offer] = Field([], max_length=6)
    about: list[Label] = Field([], max_length=8)
    before: list[Label] = Field([], max_length=8)
    topic: Literal["compare", "day", "values"] | None = None
    careful: bool = False
    done: bool = False


def restore(raw, known):
    try:
        memory = Memory.model_validate(raw or {})
    except ValidationError:
        return Memory()
    for name in ("foods", "seen", "about", "before"):
        setattr(memory, name, [x for x in getattr(memory, name)
                               if x in known])
    memory.counts = {k: v for k, v in memory.counts.items() if k in known}
    memory.offered = [offer for offer in memory.offered
                      if all(x in known for x in offer.foods)]
    return memory


def photo_fields(memory):
    given = memory.given.model_dump(exclude_none=True)
    out = {key: value if isinstance(value, str) else f"{value:g}"
           for key, value in given.items()}
    named = [f"{x}={memory.counts[x]:g}" if x in memory.counts else x
             for x in memory.foods]
    return dict(out, foods=",".join(named)) if named else out
