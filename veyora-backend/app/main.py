"""FastAPI entry point:  uvicorn app.main:app --reload --port 8000"""
import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.api.v1.router import api_router
from app.core.config import Settings, load_settings
from app.core.errors import register_exception_handlers
from app.core.rate_limit import LoginThrottle, RequestLimiter
from app.db.seed import seed_database
from app.db.session import build_engine, build_session_factory, create_tables

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

DESCRIPTION = """
Backend for **Veyora Airline Ticketing** - an academic / portfolio prototype.

* Flight data is demo data or the Duffel **test** environment. No real tickets are sold.
* Booking requests need EU DSGVO consent and return a demo payment block (no bank details).
* Admin endpoints need a JWT: use **POST /api/v1/admin/login**, or the *Authorize* button above.
"""


class _SecurityHeaders:
    """Adds a few safe default headers to every response."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers += [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"no-referrer"),
                            (b"cache-control", b"no-store")]
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_wrapper)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()

    engine = build_engine(settings)
    session_factory = build_session_factory(engine)
    create_tables(engine)
    seed_database(session_factory, settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield
        engine.dispose()

    app = FastAPI(
        title="Veyora Airline Ticketing API",
        version="1.0.0",
        description=DESCRIPTION,
        lifespan=lifespan,
        docs_url="/docs" if settings.enable_docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.enable_docs else None,
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.login_throttle = LoginThrottle(max_failures=5, lock_seconds=30)
    app.state.booking_limiter = RequestLimiter(max_events=10, window_seconds=60)

    app.state.track_limiter = RequestLimiter(max_events=20, window_seconds=60)

    app.add_middleware(_SecurityHeaders)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_origin_regex=settings.allowed_origin_regex or None,
        allow_credentials=False,  # auth uses the Authorization header, not cookies
        allow_methods=["GET", "POST", "PUT", "PATCH", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
        max_age=600,
    )
    register_exception_handlers(app)
    app.include_router(api_router, prefix="/api/v1")
    return app


def _create_app_or_exit() -> FastAPI:
    try:
        return create_app()
    except ValidationError as exc:
        # Friendly start-up failure: names the problem, never prints secret values.
        print("\nVeyora backend cannot start - fix these settings in veyora-backend/.env :\n", file=sys.stderr)
        for err in exc.errors():
            name = ".".join(str(p) for p in err["loc"]).upper() or "SETTINGS"
            print(f"  - {name}: {err['msg'].removeprefix('Value error, ')}", file=sys.stderr)
        print("\nSee .env.example for the full list.\n", file=sys.stderr)
        raise SystemExit(1)


app = _create_app_or_exit()
