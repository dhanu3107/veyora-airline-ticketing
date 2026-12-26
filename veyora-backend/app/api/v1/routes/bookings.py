import logging

from fastapi import APIRouter, Depends, Request, status

from app.api.deps import client_ip, get_booking_repo
from app.core.config import Settings, get_settings
from app.core.errors import BadRequestError, NotFoundError
from app.repositories.booking_repo import STATUS_ISSUED, BookingRepository
from app.schemas.flight_schema import (
    BookingConfirmation, BookingCreate, ErrorResponse, PaymentInstructions, TrackRequest, TrackResponse,
)
from app.services.offer_token import read_offer_token

logger = logging.getLogger("veyora.bookings")
router = APIRouter(tags=["Bookings"])

DEMO_NOTICE = (
    "Demo / portfolio project: no payment is requested or accepted here and no real ticket is issued. "
    "In a real service, bank-transfer details would appear in this block."
)


def _joined(legs: list[dict], key: str, separator: str) -> str:
    """One value if every leg agrees, otherwise all of them."""
    values = [str(leg[key]) for leg in legs]
    return values[0] if len(set(values)) == 1 else separator.join(values)


def _check_return(outbound: dict, back: dict) -> None:
    fits = (
        (back["origin"], back["destination"]) == (outbound["destination"], outbound["origin"])
        and back["adults"] == outbound["adults"]
        and back["currency"] == outbound["currency"]
        and back["depart_time"] > outbound["arrive_time"]  # both are local times at the destination
    )
    if not fits:
        raise BadRequestError(
            "The return flight does not match the outbound flight. Please search again.", code="invalid_return"
        )


@router.post(
    "/bookings",
    response_model=BookingConfirmation,
    status_code=status.HTTP_201_CREATED,
    summary="Create a booking request (requires EU DSGVO consent)",
    responses={400: {"model": ErrorResponse}, 410: {"model": ErrorResponse}, 422: {"model": ErrorResponse},
               429: {"model": ErrorResponse}},
)
def create_booking(
    body: BookingCreate,
    request: Request,
    repo: BookingRepository = Depends(get_booking_repo),
    settings: Settings = Depends(get_settings),
) -> BookingConfirmation:
    request.app.state.booking_limiter.hit(client_ip(request))

    # Prices come from the signed tokens - never from the client.
    def read(token: str) -> dict:
        return read_offer_token(settings.jwt_secret_key.get_secret_value(), token, settings.offer_token_ttl_minutes * 60)

    offer = read(body.offer_token)
    back = read(body.return_offer_token) if body.return_offer_token else None
    if back:
        _check_return(offer, back)
    legs = [offer, back] if back else [offer]
    base = sum(leg["base_price"] for leg in legs)
    final = sum(leg["final_price"] for leg in legs)

    booking = repo.create(
        customer_name=body.passenger_name, email=str(body.email), whatsapp=body.whatsapp,
        offer_id=_joined(legs, "offer_id", " + "), airline=_joined(legs, "airline", " / "),
        route=f"{offer['origin']}-{offer['destination']}" + (f"-{back['destination']}" if back else ""),
        departure_date=_joined(legs, "departure_date", " / "), stops=max(leg["stops"] for leg in legs),
        baggage=_joined(legs, "baggage", " / "), base_price=base, final_price=final, currency=offer["currency"],
    )
    logger.info("Booking request created: %s", booking.reference_code)  # reference only, no personal data

    return BookingConfirmation(
        reference_code=booking.reference_code, status=booking.status, airline=offer["airline"], route=booking.route,
        flight_numbers=offer["flight_numbers"], departure_date=offer["departure_date"], baggage=booking.baggage,
        return_date=back["departure_date"] if back else None, return_airline=back["airline"] if back else None,
        return_flight_numbers=back["flight_numbers"] if back else [],
        passengers=offer["adults"],
        final_price=booking.final_price, currency=booking.currency,
        payment_instructions=PaymentInstructions(
            method="SEPA or Wise / SWIFT bank transfer (demo only)",
            beneficiary="DEMO ONLY - no real account exists",
            payment_reference=booking.reference_code,
            amount=booking.final_price,
            currency=booking.currency,
            notice=DEMO_NOTICE,
        ),
    )


def _surname_matches(full_name: str, last_name: str) -> bool:
    given = " ".join(last_name.split()).casefold()
    words = " ".join(full_name.split()).casefold().split(" ")
    # Accept one-word and multi-word surnames ("Silva", "de Silva").
    return bool(given) and any(given == " ".join(words[i:]) for i in range(1, len(words)) or [0])


@router.post(
    "/bookings/track",
    response_model=TrackResponse,
    summary="Public status check by reference (surname also needed to see the PNR)",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def track_booking(
    body: TrackRequest,
    request: Request,
    repo: BookingRepository = Depends(get_booking_repo),
) -> TrackResponse:
    request.app.state.track_limiter.hit(client_ip(request))
    booking = repo.find_by_reference(body.reference_code)
    if booking is None:
        raise NotFoundError("No booking request was found with this reference.")
    # References are sequential, so nothing personal is returned here.
    matched = _surname_matches(booking.customer_name, body.last_name) if body.last_name else None
    return TrackResponse(
        reference_code=booking.reference_code, status=booking.status, airline=booking.airline, route=booking.route,
        departure_date=booking.departure_date, baggage=booking.baggage, name_matched=matched,
        pnr_code=booking.pnr_code if matched and booking.status == STATUS_ISSUED else None,
    )
