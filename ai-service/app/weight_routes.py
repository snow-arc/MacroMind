from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from state import service

router = APIRouter()


class Weight(BaseModel):
    token: str = Field(max_length=64)
    grams: float = Field(gt=0, le=service.cfg["weight"]["maximum"])


@router.post("/weight")
def weight(body: Weight):
    try:
        return service.portions.calibrate(service.pending[body.token],
                                          body.grams)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
