import os
from typing import Annotated

from fastapi import APIRouter, FastAPI, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from chat_routes import chat_router
from forms import Again, Name, Photo
from replies import BAD, BIG, GONE, Meal
from state import PREFIX, STATIC, review, service

router = APIRouter(prefix=PREFIX)
app = FastAPI(title="MacroMind", docs_url=None, redoc_url=None,
              openapi_url=None)


@router.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@router.post("/predict", response_model=Meal,
             response_model_exclude_unset=True, responses=BAD | BIG)
def predict(form: Annotated[Photo, Form(media_type="multipart/form-data")]):
    try:
        data = form.read(service.cfg["share"]["max_mb"])
        return service.plates.predict(data, form.raw(), form.foods)
    except ValueError as err:
        raise HTTPException(400, str(err))


@router.post("/estimate", response_model=Meal,
             response_model_exclude_unset=True, responses=BAD | GONE)
def estimate(body: Again):
    try:
        return service.plates.estimate(
            body.token, {"food": body.food, "label": body.label}, body.raw())
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
    except ValueError as err:
        raise HTTPException(400, str(err))


@router.post("/feedback")
def feedback(body: Name):
    try:
        return review.submit(body.token, body.food, body.label)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
    except OverflowError as err:
        raise HTTPException(503, str(err))


@router.get("/stats")
def stats():
    return dict(service.stats(), role="guest")


app.include_router(router)
app.include_router(chat_router(PREFIX))
app.mount(PREFIX + "/static", StaticFiles(directory=STATIC), name="static")
