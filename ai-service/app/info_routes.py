from fastapi import APIRouter

from state import service

router = APIRouter()


@router.get("/health")
def health():
    reader = service.reader
    return {"status": "ok", "device": reader.bundle["device"].type,
            "foods": len(reader.model["classes"])}


@router.get("/foods")
def foods():
    naming = service.reader.naming
    return [dict(naming.about(label), **naming.dishes.get(label, {}))
            for label in service.reader.model["classes"]]
