from fastapi import APIRouter
from pydantic import BaseModel, Field

from macromind_ai.assistant.memory import Memory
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


def answer(body):
    return service.assistant.reply(
        body.text, body.state.model_dump() if body.state else None,
        body.today.model_dump() if body.today else None)


def chat_router(prefix=""):
    router = APIRouter(prefix=prefix)

    @router.post("/chat", response_model=Talk)
    def chat(body: Said):
        return answer(body)

    return router
