"""Strict request / response models (everything that crosses the API boundary)."""
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

# ----------------------------------------------------------------------------- shared
MarkupType = Literal["flat", "percent"]
DataMode = Literal["DEMO_PORTFOLIO", "DUFFEL_SANDBOX"]
BaggageFilter = Literal["ALL", "STUDENT"]
BookingStatus = Literal["PENDING_PAYMENT", "PAYMENT_VERIFIED", "TICKET_ISSUED"]

_IATA = re.compile(r"^[A-Za-z]{3}$")
_NAME = re.compile(r"^[^\W\d_]+(?:[ .'\-]+[^\W\d_]+)*\.?$", re.UNICODE)  # letters + space . ' -
_E164 = re.compile(r"^\+[1-9]\d{6,14}$")

MAX_FLAT_MARKUP = 500.0
MAX_PERCENT_MARKUP = 100.0


class ErrorDetail(BaseModel):
    code: str
    message: str
    fields: list[dict] | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


# ----------------------------------------------------------------------------- flights
class FlightSearchParams(BaseModel):
    """Query parameters of GET /api/v1/flights/search."""
    model_config = ConfigDict(extra="forbid")

    origin: str = Field(description="3-letter IATA airport code, e.g. MUC")
    destination: str = Field(description="3-letter IATA airport code, e.g. CMB")
    departure_date: date = Field(description="YYYY-MM-DD, today or later")
    adults: int = Field(1, ge=1, le=6)
    baggage_filter: BaggageFilter = "ALL"

    @field_validator("origin", "destination")
    @classmethod
    def _iata(cls, v: str) -> str:
        if not _IATA.match(v):
            raise ValueError("must be a 3-letter IATA airport code")
        return v.upper()

    @field_validator("baggage_filter", mode="before")
    @classmethod
    def _upper(cls, v):
        return v.upper() if isinstance(v, str) else v

    @field_validator("departure_date")
    @classmethod
    def _not_past(cls, v: date) -> date:
        if v < date.today():
            raise ValueError("departure_date cannot be in the past")
        return v

    @model_validator(mode="after")
    def _different_airports(self) -> "FlightSearchParams":
        if self.origin == self.destination:
            raise ValueError("origin and destination must be different airports")
        return self


class Segment(BaseModel):
    flight_number: str
    origin: str
    destination: str
    depart_time: str
    arrive_time: str
    duration_minutes: int


class Layover(BaseModel):
    airport: str
    duration_minutes: int


class FlightOffer(BaseModel):
    offer_id: str
    offer_token: str = Field(description="Opaque, signed token. Send it back unchanged when creating a booking.")
    airline: str
    airline_code: str
    origin: str
    destination: str
    depart_time: str
    arrive_time: str
    duration: str
    stops: int
    hub: str
    baggage: str
    is_student: bool
    flight_numbers: list[str]
    segments: list[Segment]
    layovers: list[Layover]
    duration_minutes: int
    checked_kg: int | None
    final_price: float = Field(description="Total for all passengers, taxes included")
    currency: str


class FlightSearchResponse(BaseModel):
    data_mode: DataMode
    count: int
    offers: list[FlightOffer]


# ----------------------------------------------------------------------------- bookings
class BookingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    offer_token: str = Field(min_length=20, max_length=4000)
    return_offer_token: str | None = Field(None, min_length=20, max_length=4000, description="Set for a round trip")
    passenger_name: str = Field(min_length=2, max_length=80, description="Full name as in the passport")
    email: EmailStr
    whatsapp: str = Field(description="International format with country code, e.g. +49 151 2345678")
    dsgvo_consent: bool = Field(description="EU DSGVO Art. 6(1)(b) consent. Must be true.")

    @field_validator("passenger_name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = re.sub(r"\s+", " ", v.strip())
        if len(v) < 2 or not _NAME.match(v):
            raise ValueError("must contain letters only (spaces, hyphens and apostrophes are allowed)")
        return v

    @field_validator("whatsapp")
    @classmethod
    def _phone(cls, v: str) -> str:
        cleaned = re.sub(r"[\s\-().]", "", v)
        if not _E164.match(cleaned):
            raise ValueError("must be an international number such as +4915112345678")
        return cleaned

    @field_validator("dsgvo_consent")
    @classmethod
    def _consent(cls, v: bool) -> bool:
        if v is not True:
            raise ValueError("consent is required to create a booking request")
        return v


class PaymentInstructions(BaseModel):
    """Demo payment block. It deliberately has NO bank account fields."""
    method: str
    beneficiary: str
    payment_reference: str
    amount: float
    currency: str
    notice: str


class BookingConfirmation(BaseModel):
    reference_code: str
    status: BookingStatus
    airline: str
    flight_numbers: list[str]
    route: str
    departure_date: str
    baggage: str
    return_date: str | None = None
    return_airline: str | None = None
    return_flight_numbers: list[str] = []
    passengers: int
    final_price: float
    currency: str
    payment_instructions: PaymentInstructions


class TrackRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reference_code: str = Field(max_length=20)
    last_name: str | None = Field(None, max_length=80, description="Needed to reveal the PNR")

    @field_validator("reference_code")
    @classmethod
    def _reference(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.fullmatch(r"VYT-\d{4,10}", v):
            raise ValueError("must look like VYT-1234")
        return v


class TrackResponse(BaseModel):
    reference_code: str
    status: BookingStatus
    airline: str
    route: str
    departure_date: str
    baggage: str
    pnr_code: str | None = Field(None, description="Only returned when the surname matches")
    name_matched: bool | None = None


# ----------------------------------------------------------------------------- admin
class AdminToken(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class BookingAdminView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reference_code: str
    customer_name: str
    email: str
    whatsapp: str
    offer_id: str
    airline: str
    route: str
    departure_date: str
    stops: int
    baggage: str
    base_price: float
    final_price: float
    currency: str
    dsgvo_consent: int
    status: str
    pnr_code: str
    created_at: str


class BookingListResponse(BaseModel):
    items: list[BookingAdminView]
    total: int
    limit: int
    offset: int


class VerifyPaymentResponse(BaseModel):
    id: int
    reference_code: str
    status: BookingStatus


class IssueTicketResponse(BaseModel):
    id: int
    reference_code: str
    status: BookingStatus
    pnr_code: str
    demo_notice: str


class MarkupSettings(BaseModel):
    markup_type: MarkupType
    markup_value: float = Field(ge=0)

    @model_validator(mode="after")
    def _limits(self):
        limit = MAX_PERCENT_MARKUP if self.markup_type == "percent" else MAX_FLAT_MARKUP
        if self.markup_value > limit:
            unit = "%" if self.markup_type == "percent" else "EUR"
            raise ValueError(f"markup_value cannot exceed {limit:g} {unit}")
        return self


class SettingsUpdate(MarkupSettings):
    model_config = ConfigDict(extra="forbid")
    data_mode: DataMode


class SettingsResponse(BaseModel):
    markup_type: MarkupType
    markup_value: float
    data_mode: DataMode
    duffel_configured: bool


# ----------------------------------------------------------------------------- health
class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: str
    data_mode: str
    duffel_configured: bool
