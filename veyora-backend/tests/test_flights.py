import json

import pytest

from tests.conftest import future_date, search


def test_health_is_public(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "sqlite", "data_mode": "DEMO_PORTFOLIO", "duffel_configured": False}


def test_demo_search_munich_colombo(client):
    r = search(client)
    assert r.status_code == 200
    data = r.json()
    assert data["data_mode"] == "DEMO_PORTFOLIO" and data["count"] == 6
    prices = [o["final_price"] for o in data["offers"]]
    assert prices == sorted(prices)
    assert prices[0] == 632.00  # 612.00 wholesale + 20 EUR flat service fee
    assert all(o["stops"] == 1 and o["is_student"] for o in data["offers"])
    assert {"1\u00d735kg Checked + 7kg Cabin", "1\u00d740kg Checked + 7kg Cabin"} <= {o["baggage"] for o in data["offers"]}
    assert {o["airline"] for o in data["offers"]} >= {"Oman Air", "Qatar Airways", "Emirates"}


def test_wholesale_price_is_not_public(client):
    for offer in search(client).json()["offers"]:
        assert not {"fare", "service_fee", "base_price"} & offer.keys()


def test_passengers_scale_the_price(client):
    two = search(client, adults=2).json()["offers"][0]["final_price"]
    assert two == round(612.00 * 2 + 20, 2)


@pytest.mark.parametrize("origin,destination", [("MUC", "CMB"), ("FRA", "CMB"), ("BER", "CMB"), ("CMB", "MUC")])
def test_itineraries_are_internally_consistent(client, origin, destination):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from app.services.demo_catalogue import _ZONES

    def at(text, airport):
        return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(_ZONES[airport]))

    offers = search(client, origin=origin, destination=destination).json()["offers"]
    assert len(offers) == 6
    for o in offers:
        first, second = o["segments"]
        assert first["origin"] == origin and second["destination"] == destination
        total = at(o["arrive_time"], destination) - at(o["depart_time"], origin)
        assert total.total_seconds() / 60 == o["duration_minutes"]
        wait = at(second["depart_time"], second["origin"]) - at(first["arrive_time"], first["destination"])
        assert wait.total_seconds() / 60 == o["layovers"][0]["duration_minutes"]
        assert o["flight_numbers"] == [first["flight_number"], second["flight_number"]]


GLOBAL_ROUTES = [
    ("LHR", "SIN"), ("JFK", "DXB"), ("YYZ", "FRA"), ("SYD", "LHR"), ("GRU", "JNB"), ("NRT", "LAX"),
    ("JFK", "LAX"), ("LHR", "CDG"), ("DEL", "BOM"), ("AKL", "SCL"), ("NBO", "BOM"), ("KEF", "PER"),
]


@pytest.mark.parametrize("origin,destination", GLOBAL_ROUTES)
def test_any_worldwide_pair_gets_consistent_offers(client, origin, destination):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from app.services.route_generator import AIRPORTS

    def at(text, airport):
        return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(AIRPORTS[airport]["tz"]))

    offers = search(client, origin=origin, destination=destination).json()["offers"]
    assert 2 <= len(offers) <= 7
    assert len({o["airline_code"] for o in offers}) == len(offers)
    for o in offers:
        segs = o["segments"]
        assert segs[0]["origin"] == origin and segs[-1]["destination"] == destination
        total = at(o["arrive_time"], destination) - at(o["depart_time"], origin)
        assert total.total_seconds() / 60 == o["duration_minutes"]
        assert o["checked_kg"] in (35, 40) and o["is_student"] and o["final_price"] > 50


def test_generated_offers_are_geographically_plausible(client):
    def offers(a, b):
        return search(client, origin=a, destination=b).json()["offers"]

    hubs = {o["layovers"][0]["airport"] for o in offers("LHR", "SIN") if o["layovers"]}
    assert {"DOH", "DXB"} <= hubs
    assert any(o["airline"] == "Emirates" and o["stops"] == 0 for o in offers("JFK", "DXB"))
    assert all(o["stops"] == 0 for o in offers("LHR", "CDG"))          # too short to connect
    assert "DOH" not in {o["hub"] for o in offers("JFK", "LAX")}       # no detour via the Gulf
    short, long = offers("LHR", "CDG")[0], offers("LHR", "SYD")[0]
    assert short["duration_minutes"] < 150 < 1100 < long["duration_minutes"]
    assert short["final_price"] < long["final_price"]


def test_generation_is_repeatable_and_unknown_codes_return_nothing(client):
    def keys(data):
        return [(o["airline_code"], o["depart_time"], o["final_price"]) for o in data["offers"]]

    assert keys(search(client, origin="LHR", destination="SIN").json()) == keys(search(client, origin="LHR", destination="SIN").json())
    r = search(client, origin="LHR", destination="QQQ")
    assert r.status_code == 200 and r.json()["count"] == 0


def test_student_baggage_filter(client):
    offers = search(client, baggage_filter="student").json()["offers"]
    assert len(offers) == 6 and all(o["checked_kg"] >= 35 for o in offers)


@pytest.mark.parametrize("params", [
    {"origin": "MUNICH"}, {"origin": "M1C"}, {"destination": "MUC"}, {"adults": 0}, {"adults": 7},
    {"departure_date": "2020-01-01"}, {"departure_date": "not-a-date"}, {"baggage_filter": "HEAVY"},
])
def test_invalid_search_is_rejected(client, params):
    r = search(client, **params)
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["code"] == "validation_error" and err["fields"]


def test_unknown_query_parameter_is_rejected(client):
    r = client.get("/api/v1/flights/search", params={"origin": "MUC", "destination": "CMB",
                                                    "departure_date": future_date(), "hacker": "1"})
    assert r.status_code == 422


def test_lowercase_codes_are_normalised(client):
    r = search(client, origin="muc", destination="cmb")
    assert r.status_code == 200 and r.json()["offers"][0]["origin"] == "MUC"


def test_markup_percent_mode_changes_prices(client, admin_headers):
    r = client.put("/api/v1/admin/settings", headers=admin_headers,
                   json={"markup_type": "percent", "markup_value": 10, "data_mode": "DEMO_PORTFOLIO"})
    assert r.status_code == 200
    assert search(client).json()["offers"][0]["final_price"] == round(612.00 * 1.10, 2)


def test_sandbox_without_key_is_refused(client, admin_headers):
    r = client.put("/api/v1/admin/settings", headers=admin_headers,
                   json={"markup_type": "flat", "markup_value": 20, "data_mode": "DUFFEL_SANDBOX"})
    assert r.status_code == 503 and r.json()["error"]["code"] == "duffel_not_configured"


def test_sandbox_mode_parses_duffel_offers(tmp_path, monkeypatch):
    """Duffel is mocked: no network call, no key needed beyond the test-key format."""
    from fastapi.testclient import TestClient

    from app.main import create_app
    from tests.conftest import make_settings

    class FakeResponse:
        status_code = 201
        text = ""

        def json(self):
            return {"data": {"offers": [{
                "id": "off_0000TEST", "total_amount": "401.30", "total_currency": "EUR", "owner": {"name": "Test Air", "iata_code": "TA"},
                "slices": [{"duration": "PT9H35M", "segments": [
                    {"departing_at": "2027-01-10T08:05:00", "arriving_at": "2027-01-10T10:00:00",
                     "destination": {"iata_code": "DOH"}, "passengers": [{"baggages": [{"type": "checked", "quantity": 2}, {"type": "carry_on", "quantity": 1}]}]},
                    {"departing_at": "2027-01-10T12:00:00", "arriving_at": "2027-01-10T17:40:00", "destination": {"iata_code": "CMB"}},
                ]}],
            }]}}

    calls = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        calls["headers"] = headers
        return FakeResponse()

    monkeypatch.setattr("app.services.duffel_service.requests.post", fake_post)
    settings = make_settings(tmp_path, duffel_api_token="duffel_test_unit_test_token")
    with TestClient(create_app(settings)) as c:
        login = c.post("/api/v1/admin/login", data={"username": "test-admin", "password": "test-admin-password-123"})
        h = {"Authorization": f"Bearer {login.json()['access_token']}"}
        assert c.put("/api/v1/admin/settings", headers=h,
                     json={"markup_type": "flat", "markup_value": 20, "data_mode": "DUFFEL_SANDBOX"}).status_code == 200
        offer = search(c, origin="MUC", destination="CMB").json()["offers"][0]
    assert calls["headers"]["Authorization"] == "Bearer duffel_test_unit_test_token"
    assert offer["final_price"] == 421.30 and offer["duration"] == "9h 35m"
    assert offer["layovers"] == [{"airport": "DOH", "duration_minutes": 120}]
    assert offer["stops"] == 1 and offer["hub"] == "DOH"
    assert offer["baggage"] == "2 checked bags + 1 cabin bag"


def test_duffel_errors_are_translated_not_leaked(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app
    from tests.conftest import make_settings

    class Boom:
        status_code = 500
        text = "SECRET-UPSTREAM-DETAILS"

    monkeypatch.setattr("app.services.duffel_service.requests.post", lambda *a, **k: Boom())
    with TestClient(create_app(make_settings(tmp_path, duffel_api_token="duffel_test_unit_test_token"))) as c:
        login = c.post("/api/v1/admin/login", data={"username": "test-admin", "password": "test-admin-password-123"})
        h = {"Authorization": f"Bearer {login.json()['access_token']}"}
        c.put("/api/v1/admin/settings", headers=h, json={"markup_type": "flat", "markup_value": 20, "data_mode": "DUFFEL_SANDBOX"})
        r = search(c)
    assert r.status_code == 502 and "SECRET-UPSTREAM-DETAILS" not in r.text
    assert json.loads(r.text)["error"]["code"] == "upstream_error"


HUBS = {"QR": {"DOH"}, "EK": {"DXB"}, "EY": {"AUH"}, "SQ": {"SIN"}, "TK": {"IST"}, "WY": {"MCT"},
        "GF": {"BAH"}, "LH": {"FRA", "MUC"}}


@pytest.mark.parametrize("origin,destination", [("MUC", "CMB"), ("LHR", "SIN"), ("TLV", "CMB"), *GLOBAL_ROUTES])
def test_hub_airlines_never_fly_direct_away_from_home(client, origin, destination):
    for o in search(client, origin=origin, destination=destination).json()["offers"]:
        homes = HUBS.get(o["airline_code"])
        if homes and o["stops"] == 0:
            assert homes & {origin, destination}, o["airline"]


def test_tel_aviv_colombo_connects_through_real_hubs(client):
    offers = search(client, origin="TLV", destination="CMB").json()["offers"]
    assert offers and all(o["stops"] == 1 for o in offers)
    via = {o["airline_code"]: o["layovers"][0]["airport"] for o in offers}
    assert via["EK"] == "DXB" and via["TK"] == "IST" and "QR" not in via
