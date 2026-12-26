"""Illustrative demo schedules for the Germany <-> Sri Lanka student routes.

Flight numbers, times and fares are sample data for a portfolio prototype, not real timetables.
Arrival times are calculated from leg durations in each airport's own time zone.
"""
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

_ZONES = {
    "MUC": "Europe/Berlin", "FRA": "Europe/Berlin", "BER": "Europe/Berlin", "CMB": "Asia/Colombo",
    "MCT": "Asia/Muscat", "BAH": "Asia/Bahrain", "DOH": "Asia/Qatar", "IST": "Europe/Istanbul",
    "AUH": "Asia/Dubai", "DXB": "Asia/Dubai",
}
GERMAN_AIRPORTS = ("MUC", "FRA", "BER")
_ORIGIN_PRICE_OFFSET = {"MUC": 0.0, "FRA": -14.0, "BER": 12.0}
_ORIGIN_FLIGHT_OFFSET = {"MUC": 0, "FRA": 10, "BER": 20}

# key, airline, code, hub, layover minutes, checked kg, fare EUR (per adult),
# outbound: (flight 1, flight 2, departure, leg 1 min, leg 2 min)
# return:   (flight 1, flight 2, departure, leg 1 min, leg 2 min)
_AIRLINES = [
    ("wy", "Oman Air", "WY", "MCT", 135, 35, 612.00, (124, 371, "21:35", 390, 240), (372, 123, "14:45", 260, 440)),
    ("gf", "Gulf Air", "GF", "BAH", 150, 35, 628.50, (18, 144, "11:25", 340, 285), (145, 17, "02:40", 310, 390)),
    ("qr", "Qatar Airways", "QR", "DOH", 135, 40, 649.00, (58, 654, "15:40", 355, 285), (655, 57, "03:55", 310, 400)),
    ("tk", "Turkish Airlines", "TK", "IST", 165, 40, 665.00, (1636, 730, "18:10", 170, 500), (731, 1635, "06:20", 560, 210)),
    ("ey", "Etihad Airways", "EY", "AUH", 160, 35, 674.00, (6, 264, "10:50", 375, 270), (265, 5, "09:30", 300, 425)),
    ("ek", "Emirates", "EK", "DXB", 170, 35, 689.00, (50, 650, "14:25", 370, 260), (651, 49, "04:10", 285, 420)),
]


def _local(moment: datetime, airport: str) -> str:
    return moment.astimezone(ZoneInfo(_ZONES[airport])).strftime("%Y-%m-%d %H:%M")


def demo_itineraries(origin: str, destination: str, departure_date: date, adults: int) -> list[dict]:
    """Offers for a supported route, or an empty list."""
    if origin in GERMAN_AIRPORTS and destination == "CMB":
        german, outbound = origin, True
    elif origin == "CMB" and destination in GERMAN_AIRPORTS:
        german, outbound = destination, False
    else:
        return []

    offers = []
    for key, airline, code, hub, layover, kg, fare, out_leg, back_leg in _AIRLINES:
        first, second, dep, leg1, leg2 = out_leg if outbound else back_leg
        shift = _ORIGIN_FLIGHT_OFFSET[german]
        clock = datetime.strptime(dep, "%H:%M").time()
        start = datetime.combine(departure_date, clock, ZoneInfo(_ZONES[origin])).astimezone(timezone.utc)
        hub_in = start + timedelta(minutes=leg1)
        hub_out = hub_in + timedelta(minutes=layover)
        end = hub_out + timedelta(minutes=leg2)
        offers.append(dict(
            offer_id=f"vey_demo_{key}_{origin}_{destination}", airline=airline, airline_code=code,
            segments=[
                dict(flight_number=f"{code} {first + shift}", origin=origin, destination=hub,
                     depart_time=_local(start, origin), arrive_time=_local(hub_in, hub), duration_minutes=leg1),
                dict(flight_number=f"{code} {second}", origin=hub, destination=destination,
                     depart_time=_local(hub_out, hub), arrive_time=_local(end, destination), duration_minutes=leg2),
            ],
            layovers=[dict(airport=hub, duration_minutes=layover)],
            duration_minutes=leg1 + layover + leg2,
            baggage=f"1\u00d7{kg}kg Checked + 7kg Cabin", checked_kg=kg, is_student=True,
            currency="EUR", base_price=round((fare + _ORIGIN_PRICE_OFFSET[german]) * adults, 2),
        ))
    return offers
