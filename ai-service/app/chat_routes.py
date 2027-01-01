from fastapi import APIRouter
from pydantic import BaseModel, Field

from macromind_ai.assistant.memory import Memory, Pictured
from replies import Talk
from state import service


class Today(BaseModel):
    kcal: float = Field(0, ge=0, le=50000)
    protein: float = Field(0, ge=0, le=5000)
    carbs: float = Field(0, ge=0, le=5000)
    fat: float = Field(0, ge=0, le=5000)
    goal_kcal: float | None = Field(None, gt=0, le=50000)


class Said(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    state: Memory | None = Field(None, description="state of the last "
                                 "reply, null for a new talk")
    today: Today | None = Field(None, description="what the user has eaten "
                                "today, kept by the caller")
    photo: Pictured | None = Field(None, description="the last reply of "
                                   "/predict or /estimate: labels of its "
                                   "foods and the values of one person")


def answer(body):
    return service.assistant.reply(body.text, *(
        part.model_dump() if part else None
        for part in (body.state, body.today, body.photo)))


def chat_router(prefix=""):
    router = APIRouter(prefix=prefix)

    @router.post("/chat", response_model=Talk)
    def chat(body: Said):
        return answer(body)

    return router
