import os

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.infer.fetch import download_image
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
def predict(file: UploadFile | None = File(None),
            url: str | None = Form(None)):
    if file is None and not url:
        raise HTTPException(400, "أرسل صورة أو رابط صورة")
    try:
        data = file.file.read() if file else download_image(url, service.cfg)
        return service.predict(data)
    except ValueError as err:
        raise HTTPException(400, str(err))


@app.post("/feedback")
def feedback(body: Feedback):
    if not body.label.strip():
        raise HTTPException(400, "اسم الطبق فارغ")
    try:
        return service.feedback(body.token, body.label)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")


@app.post("/retrain")
def retrain():
    return service.retrain()


@app.get("/stats")
def stats():
    return service.stats()
