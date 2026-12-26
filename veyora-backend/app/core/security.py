"""Admin authentication: password check + short-lived JWT bearer tokens."""
import hmac
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.core.config import Settings, get_settings
from app.core.errors import UnauthorizedError

ISSUER = "veyora-backend"
AUDIENCE = "veyora-admin"

# auto_error=False so a missing token produces our own consistent error format.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/admin/login", auto_error=False)


def verify_admin_credentials(settings: Settings, username: str, password: str) -> bool:
    """Constant-time comparison of both fields (always evaluates both)."""
    user_ok = hmac.compare_digest(username.encode("utf-8"), settings.admin_username.encode("utf-8"))
    pass_ok = hmac.compare_digest(password.encode("utf-8"), settings.admin_password.get_secret_value().encode("utf-8"))
    return user_ok and pass_ok


def create_access_token(settings: Settings) -> tuple[str, int]:
    """Returns (jwt, seconds_until_expiry)."""
    now = datetime.now(timezone.utc)
    expires_in = settings.access_token_expire_minutes * 60
    claims = {
        "sub": settings.admin_username,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(seconds=expires_in),
    }
    token = jwt.encode(claims, settings.jwt_secret_key.get_secret_value(), algorithm=settings.jwt_algorithm)
    return token, expires_in


def require_admin(token: str | None = Depends(oauth2_scheme), settings: Settings = Depends(get_settings)) -> str:
    """Dependency that protects every admin endpoint. Returns the admin username."""
    if not token:
        raise UnauthorizedError("Authentication required")
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            audience=AUDIENCE,
            issuer=ISSUER,
            options={"require": ["exp", "iat", "sub", "aud", "iss"]},
        )
    except jwt.ExpiredSignatureError:
        raise UnauthorizedError("Session expired. Please log in again.", code="token_expired")
    except jwt.PyJWTError:
        raise UnauthorizedError("Invalid authentication token")
    if not hmac.compare_digest(str(claims.get("sub", "")).encode("utf-8"), settings.admin_username.encode("utf-8")):
        raise UnauthorizedError("Invalid authentication token")
    return claims["sub"]
