"""Dependency injection: wires sessions -> repositories -> services for each request."""
from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.repositories.booking_repo import BookingRepository, SettingsRepository
from app.services.duffel_service import FlightSearchService
from app.services.pricing_service import PricingService


def get_db(request: Request) -> Iterator[Session]:
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_booking_repo(db: Session = Depends(get_db)) -> BookingRepository:
    return BookingRepository(db)


def get_settings_repo(db: Session = Depends(get_db)) -> SettingsRepository:
    return SettingsRepository(db)


def get_pricing_service(repo: SettingsRepository = Depends(get_settings_repo)) -> PricingService:
    return PricingService(repo)


def get_flight_service(
    settings: Settings = Depends(get_settings),
    repo: SettingsRepository = Depends(get_settings_repo),
    pricing: PricingService = Depends(get_pricing_service),
) -> FlightSearchService:
    return FlightSearchService(settings, repo, pricing)


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"
