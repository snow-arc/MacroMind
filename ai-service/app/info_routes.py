from fastapi import APIRouter

from state import service

router = APIRouter()


@router.get("/health")
def health():
    reader = service.reader
    return {"status": "ok", "device": reader.device.type,
            "foods": len(reader.eyes["model"]["classes"])}


@router.get("/foods")
def foods():
    naming = service.reader.naming
    return [dict(naming.about(label), **naming.dishes.get(label, {}))
            for label in service.reader.eyes["model"]["classes"]]
