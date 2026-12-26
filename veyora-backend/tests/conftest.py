"""Test setup. Real secrets are never used: every value below is a throw-away test value."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Importing app.main builds the module-level app, so valid settings must exist first.
os.environ.update({
    "ADMIN_USERNAME": "test-admin",
    "ADMIN_PASSWORD": "test-admin-password-123",
    "JWT_SECRET_KEY": "test-jwt-secret-key-that-is-longer-than-32-characters",
    "DUFFEL_API_TOKEN": "",
    "DATABASE_URL": f"sqlite:///{Path(tempfile.mkdtemp(prefix='veyora-test-')) / 'import-time.db'}",
    "ALLOWED_ORIGINS": "http://localhost:3000",
})

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402

ADMIN_USER = "test-admin"
ADMIN_PASS = "test-admin-password-123"


def make_settings(tmp_path, **overrides) -> Settings:
    values = dict(
        admin_username=ADMIN_USER, admin_password=ADMIN_PASS,
        jwt_secret_key="test-jwt-secret-key-that-is-longer-than-32-characters",
        database_url=f"sqlite:///{tmp_path / 'test.db'}", allowed_origins="http://localhost:3000",
    )
    values.update(overrides)
    return Settings(_env_file=None, **values)


@pytest.fixture
def settings(tmp_path):
    return make_settings(tmp_path)


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as c:
        yield c


@pytest.fixture
def admin_headers(client):
    r = client.post("/api/v1/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def future_date(days: int = 30) -> str:
    from datetime import date, timedelta
    return (date.today() + timedelta(days=days)).isoformat()


def search(client, **params):
    base = {"origin": "MUC", "destination": "CMB", "departure_date": future_date(), "adults": 1}
    base.update(params)
    return client.get("/api/v1/flights/search", params=base)


def booking_body(offer_token: str, **overrides) -> dict:
    body = {
        "offer_token": offer_token, "passenger_name": "Test Passenger", "email": "test@example.com",
        "whatsapp": "+49 000 0000099", "dsgvo_consent": True,
    }
    body.update(overrides)
    return body
