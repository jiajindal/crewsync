from fastapi import APIRouter, Response

from app.services.health import database_is_available

router = APIRouter(tags=["health"])


@router.get("/health")
def get_health(response: Response):
    if database_is_available():
        return {"status": "ok", "database": "ok"}

    response.status_code = 503
    return {"status": "degraded", "database": "unavailable"}