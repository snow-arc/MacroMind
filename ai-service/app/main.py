import os

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from macromind_ai.config import DEFAULT_CONFIG, load_config
from service import Service

STATIC = os.path.join(os.path.dirname(__file__), "static")
service = Service(load_config(os.environ.get("MACROMIND_CONFIG",
                                             DEFAULT_CONFIG)))
app = FastAPI(title="MacroMind AI")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class Feedback(BaseModel):
    token: str
    label: str


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@app.post("/predict")
def predict(file: UploadFile):
    return service.predict(file.file.read())


@app.post("/feedback")
def feedback(body: Feedback):
    if not body.label.strip():
        raise HTTPException(400, "label is empty")
    try:
        return service.feedback(body.token, body.label)
    except KeyError:
        raise HTTPException(404, "prediction expired, send the photo again")


@app.post("/retrain")
def retrain():
    return service.retrain()


@app.get("/stats")
def stats():
    return service.stats()
