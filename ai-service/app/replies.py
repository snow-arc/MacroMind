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
    per_person: Values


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


class Food(BaseModel):
    id: int = Field(description="send it back as food in /estimate")
    box: list[float] = Field(description="left, top, right, bottom as "
                             "shares of the photo, 0 to 1")
    label: str
    name: str
    confident: bool = Field(description="false: ask the user for the name")
    known: bool = Field(description="false: not one of the known dishes, "
                        "values come from the photo alone")
    predictions: list[Guess]
    estimate: Portion
    used_answers: list[str]
    questions: list[Question]


class Meal(BaseModel):
    token: str = Field(description="names this photo in /estimate")
    foods: list[Food]
    people: int | None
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
    old: str = Field(description="label of the food to rename")
    label: str = Field(description="its right label, for /estimate")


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
    change: Change | None = Field(None, description="the user corrected the "
                                  "name of the food")
    state: Memory = Field(description="send it back with the next text")


class Problem(BaseModel):
    detail: str = Field(description="Arabic text, ready to show")


BAD = {400: {"model": Problem, "description": "bad photo or answer"}}
GONE = {404: {"model": Problem, "description": "unknown or expired token"}}
BIG = {413: {"model": Problem, "description": "photo too large"}}
