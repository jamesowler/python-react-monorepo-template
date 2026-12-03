from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from __PACKAGE_NAME__.api.deps import DbSession
from __PACKAGE_NAME__.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(db: DbSession) -> HealthResponse | JSONResponse:
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        payload = HealthResponse(status="degraded", database="error")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(),
        )
    return HealthResponse(status="ok", database="ok")
