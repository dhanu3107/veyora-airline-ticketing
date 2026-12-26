"""Sample itineraries for any airport pair, shaped by real geography.

Airlines, hubs and airports are real; flight numbers, times, fares and availability are invented
for this portfolio prototype. Results are deterministic: the same search gives the same offers.
"""
import hashlib
from datetime import date, datetime, timedelta, timezone
from math import asin, cos, radians, sin, sqrt
from zoneinfo import ZoneInfo

import airportsdata

AIRPORTS = airportsdata.load("IATA")

# code -> (airline, main hub, other home airports). An airline flies nonstop only to or from one of
# these; every other pair connects through its main hub.
HUB_CARRIERS = {
    "QR": ("Qatar Airways", "DOH", ()), "EK": ("Emirates", "DXB", ()), "EY": ("Etihad Airways", "AUH", ()),
    "SQ": ("Singapore Airlines", "SIN", ()), "TK": ("Turkish Airlines", "IST", ()),
    "WY": ("Oman Air", "MCT", ()), "GF": ("Gulf Air", "BAH", ()), "LH": ("Lufthansa", "FRA", ("MUC",)),
    "BA": ("British Airways", "LHR", ()), "KL": ("KLM", "AMS", ()), "AF": ("Air France", "CDG", ()),
    "CX": ("Cathay Pacific", "HKG", ()), "ET": ("Ethiopian Airlines", "ADD", ()),
    "UA": ("United Airlines", "ORD", ("EWR", "SFO", "IAH", "DEN", "IAD")),
    "AC": ("Air Canada", "YYZ", ("YVR", "YUL")), "JL": ("Japan Airlines", "HND", ("NRT",)),
    "QF": ("Qantas", "SYD", ("MEL", "BNE")), "LA": ("LATAM Airlines", "GRU", ("SCL", "LIM")),
}
# Airlines offered only nonstop on short and medium routes to or from their home airports.
SHORT_HAUL_CARRIERS = {
    "AA": ("American Airlines", ("DFW", "ORD", "MIA", "JFK", "CLT", "PHX", "LAX")),
    "DL": ("Delta Air Lines", ("ATL", "DTW", "MSP", "SLC", "JFK", "BOS", "SEA")),
    "AV": ("Avianca", ("BOG",)), "G3": ("GOL", ("GRU", "CGH", "BSB")), "TG": ("Thai Airways", ("BKK",)),
    "AI": ("Air India", ("DEL", "BOM")), "KQ": ("Kenya Airways", ("NBO",)), "MS": ("EgyptAir", ("CAI",)),
    "NZ": ("Air New Zealand", ("AKL",)), "VA": ("Virgin Australia", ("BNE", "SYD", "MEL")),
    "IB": ("Iberia", ("MAD",)), "AZ": ("ITA Airways", ("FCO",)), "LX": ("Swiss", ("ZRH",)),
    "OS": ("Austrian Airlines", ("VIE",)), "SK": ("SAS", ("CPH",)), "TP": ("TAP Air Portugal", ("LIS",)),
}
# A secondary hub does not reach everywhere: these go via the main hub instead.
NO_NONSTOP = {("LH", "MUC", "CMB")}
# Airlines that do not serve a country at all.
NOT_SERVING = {"IL": {"QR", "WY", "GF"}}

MAX_OFFERS = 7
_MAJOR_HUBS = ("QR", "EK", "TK", "SQ", "LH", "BA")  # listed first when their routing is sensible
MAX_DETOUR = 1.5          # via-hub distance / great-circle distance
MAX_NONSTOP_KM = 15_500
REGIONAL_NONSTOP_KM = 5_500
NO_CONNECTION_UNDER_KM = 900


def distance_km(a: str, b: str) -> float:
    p, q = AIRPORTS[a], AIRPORTS[b]
    lat1, lat2 = radians(p["lat"]), radians(q["lat"])
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin(radians(q["lon"] - p["lon"]) / 2) ** 2
    return 12_742 * asin(sqrt(h))


def _number(*parts: object) -> int:
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:6], "big")


def _block_minutes(km: float) -> int:
    return int(round((km / 800 * 60 + 35) / 5) * 5)


def _local(moment: datetime, code: str) -> str:
    return moment.astimezone(ZoneInfo(AIRPORTS[code]["tz"])).strftime("%Y-%m-%d %H:%M")


def _choose(origin: str, destination: str) -> list[tuple[str, str, str | None]]:
    """(airline code, airline name, hub or None for nonstop), most sensible first."""
    direct_km = distance_km(origin, destination)
    ends = {origin, destination}
    banned = set().union(*(NOT_SERVING.get(AIRPORTS[code]["country"], set()) for code in ends))
    nonstop: list[tuple[str, str, str | None]] = []
    connections = []
    for code, (name, hub, others) in HUB_CARRIERS.items():
        if code in banned:
            continue
        flies_direct = (ends & {hub, *others} and direct_km <= MAX_NONSTOP_KM
                        and not any((code, a, b) in NO_NONSTOP for a, b in ((origin, destination), (destination, origin))))
        if flies_direct:
            nonstop.append((code, name, None))
        elif hub not in ends:
            detour = (distance_km(origin, hub) + distance_km(hub, destination)) / direct_km
            connections.append((detour, code, name, hub))

    if direct_km <= REGIONAL_NONSTOP_KM:
        local = [(code, name) for code, (name, homes) in SHORT_HAUL_CARRIERS.items() if ends & set(homes)]
        local.sort(key=lambda a: _number(origin, destination, a[0]))
        nonstop += [(code, name, None) for code, name in local[:3]]

    connections.sort()
    good = [c for c in connections if c[0] <= MAX_DETOUR and direct_km >= NO_CONNECTION_UNDER_KM]
    good.sort(key=lambda c: (c[1] not in _MAJOR_HUBS, c[0]))
    if len(good) + len(nonstop) < 2 and (direct_km >= NO_CONNECTION_UNDER_KM or not nonstop):  # unusual pairs: fall back to the least roundabout hubs
        good = connections[:3]
    return (nonstop + [(code, name, hub) for _, code, name, hub in good])[:MAX_OFFERS]


def generate_itineraries(origin: str, destination: str, departure_date: date, adults: int) -> list[dict]:
    """Offers for any pair of known airports; an empty list for an unknown code."""
    if origin == destination or origin not in AIRPORTS or destination not in AIRPORTS:
        return []

    offers = []
    for code, airline, hub in _choose(origin, destination):
        seed = _number(origin, destination, code)
        clock = datetime.strptime(f"{(6 + seed % 18):02d}:{(seed >> 8) % 12 * 5:02d}", "%H:%M").time()
        moment = datetime.combine(departure_date, clock, ZoneInfo(AIRPORTS[origin]["tz"])).astimezone(timezone.utc)
        start, segments, layovers, km, total = moment, [], [], 0.0, 0
        stops = [origin, hub, destination] if hub else [origin, destination]
        for index, (a, b) in enumerate(zip(stops, stops[1:])):
            if index:
                wait = 90 + _number(code, a, origin, destination) % 25 * 5
                layovers.append(dict(airport=a, duration_minutes=wait))
                moment += timedelta(minutes=wait)
                total += wait
            leg_km = distance_km(a, b)
            minutes = _block_minutes(leg_km)
            landing = moment + timedelta(minutes=minutes)
            segments.append(dict(
                flight_number=f"{code} {10 + _number(code, a, b) % 980}", origin=a, destination=b,
                depart_time=_local(moment, a), arrive_time=_local(landing, b), duration_minutes=minutes,
            ))
            moment = landing
            km += leg_km
            total += minutes

        kg = 40 if seed % 3 == 0 else 35
        fare = (75 + 0.066 * km) * (0.90 + seed % 21 / 100) * (0.94 + _number(code, start.date()) % 13 / 100)
        if hub is None:
            fare *= 1.08  # nonstop premium
        offers.append(dict(
            offer_id=f"vey_demo_{code.lower()}_{origin}_{destination}", airline=airline, airline_code=code,
            segments=segments, layovers=layovers, duration_minutes=total,
            baggage=f"1\u00d7{kg}kg Checked + 7kg Cabin", checked_kg=kg, is_student=True,
            currency="EUR", base_price=round(round(fare * 2) / 2 * adults, 2),
        ))
    return offers
