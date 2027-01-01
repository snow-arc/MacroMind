from fastapi import APIRouter, HTTPException

from forms import Weight
from state import service

router = APIRouter()


@router.post("/weight")
def weight(body: Weight):
    try:
        food = service.plates.pending.food(body.token, body.food)
        return service.reader.meals.calibrate(food, body.grams)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
