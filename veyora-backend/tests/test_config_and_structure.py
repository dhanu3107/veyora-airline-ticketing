import re
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from tests.conftest import make_settings

ROOT = Path(__file__).resolve().parents[1]


def test_live_duffel_key_is_rejected(tmp_path):
    with pytest.raises(ValidationError) as exc:
        make_settings(tmp_path, duffel_api_token="duffel_live_not_a_real_key")
    assert "LIVE key" in str(exc.value)
    assert "not_a_real_key" not in str(exc.value)  # secret values are never echoed


def test_only_test_keys_accepted(tmp_path):
    assert make_settings(tmp_path, duffel_api_token="duffel_test_abc123").duffel_configured
    with pytest.raises(ValidationError):
        make_settings(tmp_path, duffel_api_token="some_other_token")


@pytest.mark.parametrize("field,value", [
    ("jwt_secret_key", "too-short"),
    ("jwt_secret_key", "REPLACE_WITH_A_LONG_RANDOM_SECRET_0123456789"),
    ("admin_password", "short"),
    ("admin_password", "REPLACE_WITH_A_STRONG_PASSWORD"),
])
def test_weak_or_placeholder_secrets_are_rejected(tmp_path, field, value):
    with pytest.raises(ValidationError) as exc:
        make_settings(tmp_path, **{field: value})
    assert value not in str(exc.value)


def test_missing_required_secrets_fail_fast(monkeypatch):
    from app.core.config import Settings
    for name in ("ADMIN_USERNAME", "ADMIN_PASSWORD", "JWT_SECRET_KEY"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None)
    missing = {e["loc"][0] for e in exc.value.errors()}
    assert missing == {"admin_username", "admin_password", "jwt_secret_key"}


def test_production_requires_database_url_and_explicit_origins(tmp_path):
    with pytest.raises(ValidationError):
        make_settings(tmp_path, app_env="production", database_url="")
    with pytest.raises(ValidationError):
        make_settings(tmp_path, allowed_origins="*")


def test_postgres_urls_are_normalised(tmp_path):
    s = make_settings(tmp_path, database_url="postgresql://u:p@db.example.com:5432/postgres")
    assert s.resolved_database_url.startswith("postgresql+psycopg://")
    assert s.database_backend == "postgresql"
    assert make_settings(tmp_path, database_url="postgres://u:p@h/db").database_url.startswith("postgresql+psycopg://")


def test_default_is_local_sqlite(tmp_path):
    s = make_settings(tmp_path, database_url="")
    assert s.database_backend == "sqlite" and s.resolved_database_url.endswith("veyora_v2.db")


def test_backend_has_no_streamlit_dependency():
    import app.main  # noqa: F401
    assert "streamlit" not in sys.modules
    for path in (ROOT / "app").rglob("*.py"):
        assert not re.search(r"^\s*(import|from)\s+streamlit", path.read_text(), re.M), path


def test_source_contains_no_bank_account_or_secrets():
    iban = re.compile(r"\b[A-Z]{2}\d{2}[ ]?(?:[A-Z0-9]{4}[ ]?){3,7}[A-Z0-9]{1,4}\b")
    token_like = re.compile(r"duffel_(?:test|live)_[A-Za-z0-9]{16,}")  # a real-looking key, not the bare prefix
    for path in list((ROOT / "app").rglob("*.py")) + [ROOT / ".env.example", ROOT / "requirements.txt"]:
        text = path.read_text()
        assert not iban.search(text), f"IBAN-like text in {path}"
        assert not token_like.search(text), f"API-key-like text in {path}"
