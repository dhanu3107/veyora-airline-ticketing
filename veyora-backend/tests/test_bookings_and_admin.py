import re

import pytest

from tests.conftest import ADMIN_PASS, ADMIN_USER, booking_body, search

IBAN = re.compile(r"\b[A-Z]{2}\d{2}[ ]?(?:[A-Z0-9]{4}[ ]?){3,7}[A-Z0-9]{1,4}\b")


def _first_token(client, **kw):
    return search(client, **kw).json()["offers"][0]["offer_token"]


# ----------------------------------------------------------------------------- bookings
def test_booking_happy_path(client):
    r = client.post("/api/v1/bookings", json=booking_body(_first_token(client)))
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["reference_code"] == "VYT-1003"  # VYT-1001/1002 are the seeded demo bookings
    assert data["status"] == "PENDING_PAYMENT" and data["final_price"] == 632.0 and data["route"] == "MUC-CMB"
    pay = data["payment_instructions"]
    assert pay["payment_reference"] == "VYT-1003" and pay["amount"] == 632.0
    assert "DEMO" in pay["beneficiary"] and "iban" not in r.text.lower() and not IBAN.search(r.text)
    second = client.post("/api/v1/bookings", json=booking_body(_first_token(client)))
    assert second.json()["reference_code"] == "VYT-1004"


def test_consent_is_mandatory(client):
    token = _first_token(client)
    assert client.post("/api/v1/bookings", json=booking_body(token, dsgvo_consent=False)).status_code == 422
    body = booking_body(token)
    del body["dsgvo_consent"]
    assert client.post("/api/v1/bookings", json=body).status_code == 422


def test_booking_input_validation(client):
    token = _first_token(client)
    for bad in ({"email": "not-an-email"}, {"whatsapp": "0151 123456"}, {"passenger_name": "X"},
                {"passenger_name": "R2D2 <script>"}, {"unexpected": "field"}):
        r = client.post("/api/v1/bookings", json=booking_body(token, **bad))
        assert r.status_code == 422, bad
        assert "R2D2" not in r.text  # request values are not echoed back


def test_whatsapp_and_name_are_normalised(client, admin_headers):
    token = _first_token(client)
    client.post("/api/v1/bookings", json=booking_body(token, whatsapp="+49 (151) 234-5678", passenger_name="  Anne-Marie   O'Neil "))
    row = client.get("/api/v1/admin/bookings?limit=1", headers=admin_headers).json()["items"][0]
    assert row["whatsapp"] == "+491512345678" and row["customer_name"] == "Anne-Marie O'Neil"


def test_price_cannot_be_tampered_with(client):
    r = client.post("/api/v1/bookings", json=booking_body(_first_token(client), final_price=1))
    assert r.status_code == 422  # unknown field refused
    forged = client.post("/api/v1/bookings", json=booking_body("A" * 120))
    assert forged.status_code == 400 and forged.json()["error"]["code"] == "invalid_offer"
    token = _first_token(client)
    flipped = token[:-6] + ("AAAAAA" if not token.endswith("AAAAAA") else "BBBBBB")
    assert client.post("/api/v1/bookings", json=booking_body(flipped)).status_code == 400


def test_expired_offer_is_gone(tmp_path):
    from fastapi.testclient import TestClient

    from app.main import create_app
    from tests.conftest import make_settings

    with TestClient(create_app(make_settings(tmp_path, offer_token_ttl_minutes=1))) as c:
        token = _first_token(c)
        import time
        real = time.time
        try:
            time.time = lambda: real() + 120  # two minutes later
            r = c.post("/api/v1/bookings", json=booking_body(token))
        finally:
            time.time = real
    assert r.status_code == 410 and r.json()["error"]["code"] == "offer_expired"


def test_booking_rate_limit(client):
    token = _first_token(client)
    codes = [client.post("/api/v1/bookings", json=booking_body(token)).status_code for _ in range(12)]
    assert codes[:10] == [201] * 10 and codes[10] == 429 and "Retry-After" in client.post(
        "/api/v1/bookings", json=booking_body(token)).headers


# ----------------------------------------------------------------------------- admin auth
@pytest.mark.parametrize("method,path", [
    ("get", "/api/v1/admin/bookings"), ("patch", "/api/v1/admin/bookings/1/issue"),
    ("patch", "/api/v1/admin/bookings/1/verify-payment"),
    ("get", "/api/v1/admin/settings"), ("put", "/api/v1/admin/settings"),
])
def test_admin_routes_require_a_token(client, method, path):
    r = getattr(client, method)(path)
    assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"
    assert r.json()["error"]["code"] == "unauthorized"


def test_garbage_and_foreign_tokens_are_rejected(client):
    import jwt
    assert client.get("/api/v1/admin/bookings", headers={"Authorization": "Bearer nonsense"}).status_code == 401
    forged = jwt.encode({"sub": ADMIN_USER, "iss": "veyora-backend", "aud": "veyora-admin", "iat": 1, "exp": 9999999999},
                        "a-different-secret-that-is-long-enough-123456", algorithm="HS256")
    assert client.get("/api/v1/admin/bookings", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_login_and_wrong_password(client):
    bad = client.post("/api/v1/admin/login", data={"username": ADMIN_USER, "password": "wrong-password"})
    assert bad.status_code == 401 and bad.json()["error"]["code"] == "invalid_credentials"
    ok = client.post("/api/v1/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS})
    assert ok.status_code == 200 and ok.json()["token_type"] == "bearer" and ok.json()["expires_in"] == 3600


def test_login_lockout_after_five_failures(client):
    for _ in range(5):
        assert client.post("/api/v1/admin/login", data={"username": ADMIN_USER, "password": "nope-nope-nope"}).status_code == 401
    locked = client.post("/api/v1/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS})
    assert locked.status_code == 429 and "Retry-After" in locked.headers


def test_expired_admin_token(client, settings):
    import jwt
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    expired = jwt.encode(
        {"sub": ADMIN_USER, "iss": "veyora-backend", "aud": "veyora-admin", "iat": now - timedelta(hours=2),
         "exp": now - timedelta(hours=1)},
        settings.jwt_secret_key.get_secret_value(), algorithm="HS256",
    )  # correctly signed, but already expired
    r = client.get("/api/v1/admin/bookings", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401 and r.json()["error"]["code"] == "token_expired"


# ----------------------------------------------------------------------------- admin features
def test_seeded_demo_bookings_are_fake(client, admin_headers):
    data = client.get("/api/v1/admin/bookings", headers=admin_headers).json()
    assert data["total"] == 2
    refs = {b["reference_code"]: b for b in data["items"]}
    assert set(refs) == {"VYT-1001", "VYT-1002"}
    assert refs["VYT-1001"]["status"] == "TICKET_ISSUED" and refs["VYT-1001"]["pnr_code"] == "QR8M2X"
    assert refs["VYT-1002"]["status"] == "PENDING_PAYMENT"
    for b in refs.values():
        assert b["email"].endswith("@example.com") and b["whatsapp"].startswith("+49 000")


def test_list_filter_and_paging(client, admin_headers):
    pending = client.get("/api/v1/admin/bookings?status=PENDING_PAYMENT", headers=admin_headers).json()
    assert pending["total"] == 1 and pending["items"][0]["reference_code"] == "VYT-1002"
    page = client.get("/api/v1/admin/bookings?limit=1&offset=1", headers=admin_headers).json()
    assert len(page["items"]) == 1 and page["total"] == 2
    assert client.get("/api/v1/admin/bookings?limit=0", headers=admin_headers).status_code == 422
    assert client.get("/api/v1/admin/bookings?status=BOGUS", headers=admin_headers).status_code == 422


def test_issue_pnr_flow(client, admin_headers):
    created = client.post("/api/v1/bookings", json=booking_body(_first_token(client))).json()
    listed = client.get("/api/v1/admin/bookings?status=PENDING_PAYMENT", headers=admin_headers).json()["items"]
    booking_id = next(b["id"] for b in listed if b["reference_code"] == created["reference_code"])
    early = client.patch(f"/api/v1/admin/bookings/{booking_id}/issue", headers=admin_headers)
    assert early.status_code == 409 and early.json()["error"]["code"] == "payment_not_verified"
    verified = client.patch(f"/api/v1/admin/bookings/{booking_id}/verify-payment", headers=admin_headers)
    assert verified.json()["status"] == "PAYMENT_VERIFIED"
    assert client.patch(f"/api/v1/admin/bookings/{booking_id}/verify-payment", headers=admin_headers).status_code == 409
    r = client.patch(f"/api/v1/admin/bookings/{booking_id}/issue", headers=admin_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert re.fullmatch(r"[A-Z2-9]{6}", body["pnr_code"]) and body["status"] == "TICKET_ISSUED"
    assert "not a real" in body["demo_notice"]
    again = client.patch(f"/api/v1/admin/bookings/{booking_id}/issue", headers=admin_headers)
    assert again.status_code == 409 and again.json()["error"]["code"] == "already_issued"
    assert client.patch("/api/v1/admin/bookings/9999/issue", headers=admin_headers).status_code == 404


def test_settings_read_update_and_validation(client, admin_headers):
    cur = client.get("/api/v1/admin/settings", headers=admin_headers).json()
    assert cur == {"markup_type": "flat", "markup_value": 20.0, "data_mode": "DEMO_PORTFOLIO", "duffel_configured": False}
    put = lambda **b: client.put("/api/v1/admin/settings", headers=admin_headers,
                                 json={"markup_type": "flat", "markup_value": 25, "data_mode": "DEMO_PORTFOLIO", **b})
    assert put().json()["markup_value"] == 25.0
    assert search(client).json()["offers"][0]["final_price"] == 637.0
    assert put(markup_type="percent", markup_value=150).status_code == 422
    assert put(markup_value=501).status_code == 422
    assert put(markup_value=-1).status_code == 422
    assert put(data_mode="LIVE").status_code == 422
    assert put(extra="x").status_code == 422


# ----------------------------------------------------------------------------- round trip
def test_round_trip_booking(client):
    from tests.conftest import future_date

    out = _first_token(client)
    back = _first_token(client, origin="CMB", destination="MUC", departure_date=future_date(45))
    r = client.post("/api/v1/bookings", json=booking_body(out, return_offer_token=back))
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["route"] == "MUC-CMB-MUC" and data["return_date"] == future_date(45)
    assert "service_fee" not in data and "fare" not in data
    assert data["payment_instructions"]["amount"] == data["final_price"] and len(data["return_flight_numbers"]) == 2


def test_return_leg_must_match_and_follow_outbound(client):
    from tests.conftest import future_date

    out = _first_token(client)
    same_day = _first_token(client, origin="CMB", destination="MUC")  # leaves before the outbound lands
    wrong_way = _first_token(client, departure_date=future_date(45))
    two_adults = _first_token(client, origin="CMB", destination="MUC", departure_date=future_date(45), adults=2)
    for bad in (same_day, wrong_way, two_adults):
        r = client.post("/api/v1/bookings", json=booking_body(out, return_offer_token=bad))
        assert r.status_code == 400 and r.json()["error"]["code"] == "invalid_return", r.text


# ----------------------------------------------------------------------------- tracking
def test_tracking_hides_pnr_without_matching_surname(client):
    def track(**body):
        return client.post("/api/v1/bookings/track", json=body)

    plain = track(reference_code="vyt-1001").json()
    assert plain["status"] == "TICKET_ISSUED" and plain["pnr_code"] is None and plain["name_matched"] is None
    assert not {"customer_name", "email", "whatsapp", "final_price"} & set(plain)
    wrong = track(reference_code="VYT-1001", last_name="Nobody").json()
    assert wrong["pnr_code"] is None and wrong["name_matched"] is False
    assert track(reference_code="VYT-1001", last_name="one").json()["pnr_code"] == "QR8M2X"
    assert track(reference_code="VYT-9999").status_code == 404
    assert track(reference_code="1001").status_code == 422


def test_tracking_is_rate_limited(client):
    codes = [client.post("/api/v1/bookings/track", json={"reference_code": "VYT-1001"}).status_code for _ in range(21)]
    assert codes[-1] == 429


# ----------------------------------------------------------------------------- platform
def test_cors_allows_only_configured_origin(client):
    ok = client.options("/api/v1/flights/search", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:3000"
    bad = client.options("/api/v1/flights/search", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in bad.headers


def test_consistent_errors_and_security_headers(client):
    r = client.get("/api/v1/nope")
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"
    assert r.headers["x-content-type-options"] == "nosniff"
    assert client.post("/api/v1/flights/search").status_code == 405


def test_openapi_lists_every_documented_endpoint(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/api/v1/flights/search", "/api/v1/bookings", "/api/v1/admin/login", "/api/v1/admin/bookings",
            "/api/v1/admin/bookings/{booking_id}/issue", "/api/v1/admin/settings", "/api/v1/health"} <= set(paths)
