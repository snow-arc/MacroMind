import os

from fastapi import APIRouter, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from state import PREFIX, STATIC, review, service

LIMIT = service.cfg["share"]["max_mb"] * 1024 * 1024
router = APIRouter(prefix=PREFIX)
app = FastAPI(title="MacroMind", docs_url=None, redoc_url=None,
              openapi_url=None)


class Answer(BaseModel):
    token: str = Field(max_length=64)
    label: str = Field(min_length=1, max_length=40, pattern=r"^[\w\s-]+$")


@router.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@router.post("/predict")
def predict(file: UploadFile = File(...)):
    data = file.file.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise HTTPException(413, "الصورة كبيرة جداً")
    try:
        return service.predict(data)
    except ValueError as err:
        raise HTTPException(400, str(err))


@router.post("/feedback")
def feedback(body: Answer):
    try:
        return review.submit(body.token, body.label)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")
    except OverflowError as err:
        raise HTTPException(503, str(err))


@router.get("/stats")
def stats():
    return dict(service.stats(), role="guest")


app.include_router(router)
app.mount(PREFIX + "/static", StaticFiles(directory=STATIC), name="static")
