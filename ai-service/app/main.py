import os

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from macromind_ai.feedback.review import read_queue
from macromind_ai.infer.fetch import download_image
from review_routes import router
from state import STATIC, service
from weight_routes import router as weight_router

app = FastAPI(title="MacroMind AI")
app.mount("/static", StaticFiles(directory=STATIC), name="static")
app.include_router(router)
app.include_router(weight_router)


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
    service.retrain()
    return stats()


@app.get("/stats")
def stats():
    return dict(service.stats(), role="admin",
                queued=len(read_queue(service.cfg["share"])))
