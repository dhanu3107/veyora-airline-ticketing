"""Application settings, loaded from environment variables / a local .env file.

The server refuses to start if a required secret is missing, too weak, or still a placeholder.
Secret values are never printed in error messages.
"""
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import Request
from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]  # the veyora-backend/ folder

# Values copied straight from .env.example must not be accepted as real secrets.
_PLACEHOLDER = re.compile(r"^(replace|changeme|change-me|change_me|your[-_ ]|example|todo)", re.IGNORECASE)


def _reject_placeholder(value: str, name: str) -> str:
    if _PLACEHOLDER.match(value.strip()):
        raise ValueError(f"{name} still contains the placeholder from .env.example")
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,  # never echo secret values inside validation errors
    )

    # --- general ---
    app_env: Literal["development", "production"] = "development"
    enable_docs: bool = True
    seed_demo_data: bool = True

    # --- database: empty = local SQLite file (development only) ---
    database_url: str = ""

    # --- external services ---
    duffel_api_token: str = ""  # must be a duffel_test_ key (sandbox only)
    gemini_api_key: str = ""    # optional, reserved for a later translation feature

    # --- admin + JWT ---
    admin_username: str
    admin_password: SecretStr
    jwt_secret_key: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(60, ge=5, le=1440)
    offer_token_ttl_minutes: int = Field(30, ge=1, le=240)

    # --- CORS ---
    allowed_origins: str = "http://localhost:3000"
    allowed_origin_regex: str = ""  # optional, e.g. for Vercel preview deployments

    # ------------------------------------------------------------------ validators
    @field_validator("admin_username")
    @classmethod
    def _check_admin_username(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("ADMIN_USERNAME must be at least 3 characters")
        return _reject_placeholder(v, "ADMIN_USERNAME")

    @field_validator("admin_password")
    @classmethod
    def _check_admin_password(cls, v: SecretStr) -> SecretStr:
        raw = v.get_secret_value()
        if len(raw) < 8:
            raise ValueError("ADMIN_PASSWORD must be at least 8 characters")
        _reject_placeholder(raw, "ADMIN_PASSWORD")
        return v

    @field_validator("jwt_secret_key")
    @classmethod
    def _check_jwt_secret(cls, v: SecretStr) -> SecretStr:
        raw = v.get_secret_value()
        if len(raw) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
        _reject_placeholder(raw, "JWT_SECRET_KEY")
        return v

    @field_validator("duffel_api_token")
    @classmethod
    def _check_duffel_token(cls, v: str) -> str:
        v = v.strip()
        if not v:
            return v
        if v.startswith("duffel_live_"):
            raise ValueError("DUFFEL_API_TOKEN is a LIVE key. This project only allows duffel_test_ (sandbox) keys")
        if not v.startswith("duffel_test_"):
            raise ValueError("DUFFEL_API_TOKEN must start with duffel_test_")
        return v

    @field_validator("database_url")
    @classmethod
    def _normalise_database_url(cls, v: str) -> str:
        v = v.strip()
        # Supabase / Render hand out postgres:// or postgresql:// - SQLAlchemy needs the driver name.
        if v.startswith("postgres://"):
            v = "postgresql://" + v[len("postgres://"):]
        if v.startswith("postgresql://"):
            v = "postgresql+psycopg://" + v[len("postgresql://"):]
        return v

    @model_validator(mode="after")
    def _check_environment_rules(self) -> "Settings":
        origins = self.cors_origins
        if any(o == "*" for o in origins):
            raise ValueError("ALLOWED_ORIGINS must list explicit origins, '*' is not allowed")
        if self.app_env == "production" and not self.database_url:
            raise ValueError("DATABASE_URL is required when APP_ENV=production (SQLite would lose data on redeploy)")
        return self

    # ------------------------------------------------------------------ helpers
    @property
    def cors_origins(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def resolved_database_url(self) -> str:
        return self.database_url or f"sqlite:///{BASE_DIR / 'veyora_v2.db'}"

    @property
    def database_backend(self) -> str:
        return "postgresql" if self.resolved_database_url.startswith("postgresql") else "sqlite"

    @property
    def duffel_configured(self) -> bool:
        return bool(self.duffel_api_token)


@lru_cache
def load_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # required fields come from the environment


def get_settings(request: Request) -> Settings:
    """FastAPI dependency: the settings the running app was created with."""
    return request.app.state.settings
