from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_flight_service
from app.core.config import Settings, get_settings
from app.schemas.flight_schema import ErrorResponse, FlightOffer, FlightSearchParams, FlightSearchResponse
from app.services.duffel_service import FlightSearchService
from app.services.offer_token import issue_offer_token

router = APIRouter(tags=["Flights"])


@router.get(
    "/flights/search",
    response_model=FlightSearchResponse,
    summary="Search flights (final prices only)",
    responses={422: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
def search_flights(
    params: Annotated[FlightSearchParams, Query()],
    service: FlightSearchService = Depends(get_flight_service),
    settings: Settings = Depends(get_settings),
) -> FlightSearchResponse:
    result = service.search(params.origin, params.destination, params.departure_date, params.adults, params.baggage_filter)
    secret = settings.jwt_secret_key.get_secret_value()

    offers = []
    for o in result.offers:
        token = issue_offer_token(secret, {
            "offer_id": o.offer_id, "airline": o.airline, "origin": o.origin, "destination": o.destination,
            "departure_date": params.departure_date.isoformat(), "stops": o.stops, "baggage": o.baggage,
            "base_price": o.base_price, "final_price": o.final_price, "currency": o.currency, "adults": params.adults,
            "flight_numbers": o.flight_numbers,
            "depart_time": o.depart_time, "arrive_time": o.arrive_time,
        })
        offers.append(FlightOffer(
            offer_id=o.offer_id, offer_token=token, airline=o.airline, airline_code=o.airline_code,
            origin=o.origin, destination=o.destination, depart_time=o.depart_time, arrive_time=o.arrive_time,
            duration=o.duration, stops=o.stops, hub=o.hub, baggage=o.baggage, is_student=o.is_student,
            flight_numbers=o.flight_numbers, segments=o.segments, layovers=o.layovers,
            duration_minutes=o.duration_minutes, checked_kg=o.checked_kg,
            final_price=o.final_price, currency=o.currency,
        ))
    return FlightSearchResponse(data_mode=result.data_mode, count=len(offers), offers=offers)
