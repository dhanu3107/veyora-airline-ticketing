from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_settings_repo
from app.core.config import Settings, get_settings
from app.repositories.booking_repo import SettingsRepository
from app.schemas.flight_schema import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Liveness + database check (public)")
def health(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    repo: SettingsRepository = Depends(get_settings_repo),
):
    try:
        db.execute(text("SELECT 1"))
        mode, status_text, code = repo.get("data_mode", "DEMO_PORTFOLIO"), "ok", 200
    except Exception:
        mode, status_text, code = "unknown", "degraded", 503
    body = HealthResponse(
        status=status_text, database=settings.database_backend, data_mode=mode,
        duffel_configured=settings.duffel_configured,
    )
    return JSONResponse(body.model_dump(), status_code=code)
