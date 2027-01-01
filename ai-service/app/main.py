import os
from typing import Annotated

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from chat_routes import chat_router
from forms import Again, PhotoOrLink
from info_routes import router as info_router
from learn_routes import router as learn_router
from macromind_ai.infer.fetch import download_image
from replies import BAD, BIG, GONE, Meal
from review_routes import router as review_router
from state import STATIC, service
from weight_routes import router as weight_router

app = FastAPI(title="MacroMind AI", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC), name="static")
for router in (info_router, chat_router()):
    app.include_router(router)
if not os.environ.get("MACROMIND_API_ONLY"):
    for router in (learn_router, review_router, weight_router):
        app.include_router(router)


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@app.post("/predict", response_model=Meal, response_model_exclude_unset=True,
          responses=BAD | BIG)
def predict(form: Annotated[PhotoOrLink,
                            Form(media_type="multipart/form-data")]):
    if form.file is None and not form.url:
        raise HTTPException(400, "أرسل صورة أو رابط صورة")
    try:
        data = form.read(service.cfg["app"]["max_mb"]) if form.file \
            else download_image(form.url, service.cfg)
        return service.plates.predict(data, form.raw(), form.foods)
    except ValueError as err:
        raise HTTPException(400, str(err))


@app.post("/estimate", response_model=Meal,
          response_model_exclude_unset=True, responses=BAD | GONE)
def estimate(body: Again):
    try:
        return service.plates.estimate(
            body.token, {"food": body.food, "label": body.label}, body.raw())
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
    except ValueError as err:
        raise HTTPException(400, str(err))
