from fastapi import APIRouter

from app.api.v1.routes import admin, bookings, flights, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(flights.router)
api_router.include_router(bookings.router)
api_router.include_router(admin.router)
