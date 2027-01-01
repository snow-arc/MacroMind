from fastapi import APIRouter, HTTPException

from forms import Name
from macromind_ai.feedback.review import read_queue
from state import service

router = APIRouter()


def admin_stats():
    return dict(service.stats(), role="admin",
                queued=len(read_queue(service.cfg["share"])))


@router.post("/feedback")
def feedback(body: Name):
    try:
        return service.feedback(body.token, body.food, body.label)
    except KeyError:
        raise HTTPException(404, "انتهت صلاحية هذه الصورة، أرسلها مرة أخرى")


@router.post("/retrain")
def retrain():
    service.retrain()
    return admin_stats()


@router.get("/stats")
def stats():
    return admin_stats()
