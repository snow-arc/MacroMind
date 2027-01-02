from pydantic import BaseModel, Field

from macromind_ai.assistant.memory import Memory


class Values(BaseModel):
    grams: float
    kcal: int
    protein: float
    carbs: float
    fat: float


class Estimate(Values):
    low: int = Field(description="lower end of the likely weight, grams")
    high: int = Field(description="upper end of the likely weight, grams")


class Portion(Estimate):
    pieces: float | None = Field(None, description="about how many pieces "
                                 "that is, for foods that are counted")


class Total(Estimate):
    per_person: Values = Field(description="what one person ate: the total "
                               "divided by people, times eaten")


class Per100(BaseModel):
    kcal: float
    protein: float
    fat: float
    carbs: float


class Nutrition(BaseModel):
    kind: str = Field(description="exact, recipe, published or proxy")
    per100: Per100
    serving_g: int = Field(description="usual portion of one person")


class Guess(BaseModel):
    label: str
    name: str = Field(description="Arabic name")
    confidence: float = Field(description="0 to 1")
    nutrition: Nutrition | None


class Choice(BaseModel):
    value: str
    label: str


class Question(BaseModel):
    field: str = Field(description="size, pieces, cups, oil or people")
    text: str = Field(description="Arabic question, ready to show")
    choices: list[Choice] | None = None
    min: float | None = None
    max: float | None = None
    step: float | None = None
    start: float | None = Field(None, description="what the service thinks: "
                                "show it as a guess and step from it")


class Part(BaseModel):
    part: str = Field(description="grain, bread, pasta, potato, meat, "
                      "chicken, fish, egg, dairy, legumes, vegetables, "
                      "fruit, nuts, sweets, sauce, drink, sugar or oil")
    name: str = Field(description="Arabic name")
    grams: int
    protein: float = Field(description="protein that comes from this part, "
                           "grams")


class Where(BaseModel):
    box: list[float] = Field(description="the part of the photo this map "
                             "covers: left, top, right, bottom, 0 to 1")
    side: int = Field(description="rows and columns of the map")
    cells: list[str] = Field(description="what is seen at each place, row "
                             "by row: a part of `inside`, or empty")


class Food(BaseModel):
    id: int = Field(description="send it back as food in /estimate")
    box: list[float] = Field(description="left, top, right, bottom as "
                             "shares of the photo, 0 to 1")
    boxes: list[list[float]] = Field(description="every place of this food, "
                                     "more than one when pieces lie apart")
    spots: list[list[float]] = Field(description="middle of every piece the "
                                     "service counted: left, top")
    label: str
    name: str
    confident: bool = Field(description="false: ask the user for the name")
    known: bool = Field(description="false: not one of the known dishes, "
                        "values come from the photo alone")
    predictions: list[Guess]
    estimate: Portion
    inside: list[Part] = Field(description="what the food is made of: the "
                               "known recipe, changed by what is seen in "
                               "the photo and by the answers")
    where: list[Where] = Field(description="maps to colour the ingredients "
                               "on the photo, optional to use")
    used_answers: list[str]
    questions: list[Question]


class Meal(BaseModel):
    token: str = Field(description="names this photo in /estimate")
    foods: list[Food]
    people: int | None
    eaten: float | None
    family: bool = Field(description="true: looks like more than one person "
                         "eats from it, ask for people first")
    total: Total | None = Field(description="null when no food was found")
    questions: list[Question]


class Named(BaseModel):
    label: str
    name: str


class Card(Values):
    foods: list[Named]
    share: float = Field(description="part of the usual portion")
    note: str


class Change(BaseModel):
    old: str = Field(description="label of the food in the photo")
    label: str = Field(description="its right label, the same when only the "
                       "amount changed")
    answers: dict[str, str] = Field(description="fields of /estimate: people, "
                                    "eaten, size, pieces, cups, oil, grams")


class Talk(BaseModel):
    text: str = Field(description="Arabic reply, ready to show")
    choices: list[str] = Field(description="buttons, each one is sent back "
                               "as text")
    cards: list[Card]
    intent: str
    ready: bool = Field(description="true: ask for the photo now")
    photo: dict[str, str] = Field({}, description="fields to send with the "
                                  "photo to /predict")
    goal_kcal: int | None = Field(None, description="calories a day, when "
                                  "the user asked how much to eat")
    changes: list[Change] = Field([], description="what the user corrected "
                                  "in the photo: send each one to /estimate")
    state: Memory = Field(description="send it back with the next text")


class Problem(BaseModel):
    detail: str = Field(description="Arabic text, ready to show")


BAD = {400: {"model": Problem, "description": "bad photo or answer"}}
GONE = {404: {"model": Problem, "description": "unknown or expired token"}}
BIG = {413: {"model": Problem, "description": "photo too large"}}
