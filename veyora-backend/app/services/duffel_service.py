"""Flight data: built-in demo catalogue (DEMO_PORTFOLIO) or the Duffel API in TEST mode (DUFFEL_SANDBOX).

Demo mode never touches the network. Sandbox mode only works with a duffel_test_ key (enforced
in settings). This module only searches - it never creates Duffel orders or payments.
"""
import logging
import re
from dataclasses import dataclass
from datetime import date, datetime

import requests

from app.core.config import Settings
from app.core.errors import BadRequestError, ServiceUnavailableError, UpstreamError, UpstreamTimeoutError
from app.repositories.booking_repo import SettingsRepository
from app.services.demo_catalogue import demo_itineraries
from app.services.route_generator import generate_itineraries
from app.services.pricing_service import PricingService

logger = logging.getLogger("veyora.flights")

DUFFEL_URL = "https://api.duffel.com/air/offer_requests?return_offers=true"
DUFFEL_TIMEOUT = (5, 30)  # connect, read (seconds)
MAX_SANDBOX_OFFERS = 15


@dataclass(frozen=True)
class Offer:
    """Internal offer. `base_price` is the airline fare for all passengers (taxes included)."""
    offer_id: str
    airline: str
    airline_code: str
    origin: str
    destination: str
    segments: list[dict]
    layovers: list[dict]
    duration_minutes: int
    baggage: str
    checked_kg: int | None
    is_student: bool
    base_price: float
    final_price: float  # customer price after markup
    currency: str

    @property
    def depart_time(self) -> str:
        return self.segments[0]["depart_time"]

    @property
    def arrive_time(self) -> str:
        return self.segments[-1]["arrive_time"]

    @property
    def stops(self) -> int:
        return len(self.segments) - 1

    @property
    def flight_numbers(self) -> list[str]:
        return [seg["flight_number"] for seg in self.segments]

    @property
    def hub(self) -> str:
        return self.layovers[0]["airport"] if self.layovers else "Direct"

    @property
    def duration(self) -> str:
        return format_minutes(self.duration_minutes)


@dataclass(frozen=True)
class SearchResult:
    data_mode: str
    offers: list[Offer]


def format_minutes(total: int) -> str:
    hours, minutes = divmod(total, 60)
    return f"{hours}h {minutes:02d}m"


# --------------------------------------------------------------------------- Duffel sandbox
def _iso_minutes(value: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?", value or "")
    if not m:
        return 0
    days, hours, minutes = (int(x) if x else 0 for x in m.groups())
    return (days * 24 + hours) * 60 + minutes


def _baggage_text(segment: dict) -> str:
    """Describe the baggage Duffel reports for the first passenger on the first segment."""
    try:
        bags = segment["passengers"][0].get("baggages", [])
    except (KeyError, IndexError, TypeError):
        bags = []
    checked = sum(b.get("quantity", 0) for b in bags if b.get("type") == "checked")
    cabin = sum(b.get("quantity", 0) for b in bags if b.get("type") == "carry_on")
    if not bags:
        return "Baggage rules: see airline"
    parts = [f"{checked} checked bag{'s' if checked != 1 else ''}" if checked else "No checked bag"]
    if cabin:
        parts.append(f"{cabin} cabin bag{'s' if cabin != 1 else ''}")
    return " + ".join(parts)


def _duffel_segment(seg: dict) -> dict:
    carrier = seg.get("marketing_carrier") or {}
    number = f"{carrier.get('iata_code', '')} {seg.get('marketing_carrier_flight_number', '')}".strip()
    return dict(
        flight_number=number, origin=(seg.get("origin") or {}).get("iata_code", ""),
        destination=seg["destination"]["iata_code"],
        depart_time=seg["departing_at"].replace("T", " ")[:16],
        arrive_time=seg["arriving_at"].replace("T", " ")[:16],
        duration_minutes=_iso_minutes(seg.get("duration", "")),
    )


def _duffel_search(token: str, origin: str, destination: str, departure_date: date, adults: int) -> list[dict]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Duffel-Version": "v2",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {"data": {
        "slices": [{"origin": origin, "destination": destination, "departure_date": departure_date.isoformat()}],
        "passengers": [{"type": "adult"} for _ in range(adults)],
        "cabin_class": "economy",
    }}
    try:
        resp = requests.post(DUFFEL_URL, json=payload, headers=headers, timeout=DUFFEL_TIMEOUT)
    except requests.Timeout:
        raise UpstreamTimeoutError("The flight provider took too long to answer. Please try again.")
    except requests.RequestException:
        logger.exception("Duffel request failed")
        raise UpstreamError("The flight provider could not be reached. Please try again.")
    if resp.status_code in (400, 422):
        logger.warning("Duffel rejected the search: HTTP %s: %s", resp.status_code, resp.text[:500])
        raise BadRequestError("The flight provider does not accept this search. Check the airport codes and date.",
                              code="invalid_search")
    if resp.status_code not in (200, 201):
        # The raw body stays in the server log only - it is not shown to the customer.
        logger.error("Duffel returned HTTP %s: %s", resp.status_code, resp.text[:500])
        raise UpstreamError("The flight provider returned an error. Please try again later.")

    out = []
    cheapest = sorted(resp.json().get("data", {}).get("offers", []), key=lambda o: float(o["total_amount"]))
    for offer in cheapest[:MAX_SANDBOX_OFFERS]:
        slice0 = offer["slices"][0]
        segments = [_duffel_segment(seg) for seg in slice0["segments"]]
        # Both times of a connection are local to the same airport, so the difference is the real layover.
        layovers = [
            dict(airport=before["destination"], duration_minutes=int(
                (datetime.fromisoformat(after["depart_time"]) - datetime.fromisoformat(before["arrive_time"])).total_seconds() // 60
            ))
            for before, after in zip(segments, segments[1:])
        ]
        owner = offer.get("owner", {})
        out.append(dict(
            offer_id=offer["id"], airline=owner.get("name", "Airline"), airline_code=owner.get("iata_code", ""),
            segments=segments, layovers=layovers, duration_minutes=_iso_minutes(slice0.get("duration", "")),
            baggage=_baggage_text(slice0["segments"][0]), checked_kg=None, is_student=False,
            currency=offer["total_currency"], base_price=float(offer["total_amount"]),
        ))
    return out


# --------------------------------------------------------------------------- service
class FlightSearchService:
    def __init__(self, settings: Settings, settings_repo: SettingsRepository, pricing: PricingService):
        self.settings = settings
        self.settings_repo = settings_repo
        self.pricing = pricing

    def current_mode(self) -> str:
        return self.settings_repo.get("data_mode", "DEMO_PORTFOLIO")

    def search(self, origin: str, destination: str, departure_date: date, adults: int, baggage_filter: str) -> SearchResult:
        mode = self.current_mode()
        if mode == "DUFFEL_SANDBOX":
            if not self.settings.duffel_configured:
                raise ServiceUnavailableError(
                    "Sandbox mode is selected but no DUFFEL_API_TOKEN (duffel_test_ key) is configured.",
                    code="duffel_not_configured",
                )
            raw = _duffel_search(self.settings.duffel_api_token, origin, destination, departure_date, adults)
        elif mode == "DEMO_PORTFOLIO":
            # Hand-curated schedules where they exist, geography-based samples everywhere else.
            raw = (demo_itineraries(origin, destination, departure_date, adults)
                   or generate_itineraries(origin, destination, departure_date, adults))
        else:
            raise BadRequestError(f"Unknown data mode: {mode}")

        offers = [
            Offer(origin=origin, destination=destination, final_price=self.pricing.final_price(o["base_price"]), **o)
            for o in raw
        ]
        if baggage_filter == "STUDENT":
            offers = [o for o in offers if o.is_student]
        offers.sort(key=lambda o: o.final_price)
        return SearchResult(data_mode=mode, offers=offers)
