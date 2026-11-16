import os

import requests
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from macromind_ai.feedback.review import QUEUE_NAME
from state import PREFIX, STATIC, review, service

router = APIRouter(prefix="/review")


class Decision(BaseModel):
    approve: list[str]
    reject: list[str]


@router.get("/")
def page():
    return FileResponse(os.path.join(STATIC, "review.html"))


@router.get("/items")
def items():
    return review.batch()


@router.get("/image/{name}")
def image(name: str):
    if not QUEUE_NAME.fullmatch(name):
        raise HTTPException(404)
    return FileResponse(os.path.join(service.cfg["share"]["queue"], name))


@router.post("/decide")
def decide(body: Decision):
    try:
        return review.decide(body.approve, body.reject)
    except ValueError as err:
        raise HTTPException(400, str(err))


@router.get("/link")
def link():
    try:
        res = requests.get(service.cfg["share"]["tunnel"], timeout=2)
        host = res.json()["hostname"]
    except (requests.RequestException, ValueError, KeyError):
        return {"url": None}
    return {"url": "https://" + host + PREFIX + "/"}
