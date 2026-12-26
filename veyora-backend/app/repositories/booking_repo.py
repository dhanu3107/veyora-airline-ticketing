"""Database access only. No business rules and no HTTP code in here.
Works on SQLite and PostgreSQL through SQLAlchemy."""
import secrets
import string
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.models.orm import AppSetting, BookingRequest

STATUS_PENDING = "PENDING_PAYMENT"
STATUS_VERIFIED = "PAYMENT_VERIFIED"
STATUS_ISSUED = "TICKET_ISSUED"
_PNR_ALPHABET = string.ascii_uppercase + "23456789"  # no 0/O/1/I look-alikes


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class SettingsRepository:
    def __init__(self, session: Session):
        self.session = session

    def get(self, key: str, default: str = "") -> str:
        row = self.session.get(AppSetting, key)
        return row.value if row else default

    def set(self, key: str, value: str) -> None:
        row = self.session.get(AppSetting, key)
        if row:
            row.value = str(value)
        else:
            self.session.add(AppSetting(key=key, value=str(value)))
        self.session.commit()

    def ensure_defaults(self, defaults: dict[str, str]) -> None:
        for key, value in defaults.items():
            if self.session.get(AppSetting, key) is None:
                self.session.add(AppSetting(key=key, value=value))
        self.session.commit()


class BookingRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(
        self, *, customer_name: str, email: str, whatsapp: str, offer_id: str, airline: str, route: str,
        departure_date: str, stops: int, baggage: str, base_price: float, final_price: float, currency: str,
    ) -> BookingRequest:
        """Insert a booking and give it a VYT-XXXX reference derived from its own row id.
        Both steps run in one transaction, so two simultaneous bookings can never share a reference."""
        booking = BookingRequest(
            reference_code=f"PENDING-{secrets.token_hex(8)}",  # replaced below, unique meanwhile
            customer_name=customer_name, email=email, whatsapp=whatsapp, offer_id=offer_id, airline=airline,
            route=route, departure_date=departure_date, stops=stops, baggage=baggage,
            base_price=round(base_price, 2), final_price=round(final_price, 2), currency=currency,
            dsgvo_consent=1, status=STATUS_PENDING, pnr_code="", created_at=_now(),
        )
        self.session.add(booking)
        self.session.flush()  # assigns booking.id
        booking.reference_code = f"VYT-{1000 + booking.id}"
        self.session.commit()
        self.session.refresh(booking)
        return booking

    def get(self, booking_id: int) -> BookingRequest:
        booking = self.session.get(BookingRequest, booking_id)
        if booking is None:
            raise NotFoundError("Booking not found")
        return booking

    def find_by_reference(self, reference_code: str) -> BookingRequest | None:
        return self.session.scalar(select(BookingRequest).where(BookingRequest.reference_code == reference_code))

    def verify_payment(self, booking_id: int) -> BookingRequest:
        """Admin confirms that the (demo) bank transfer arrived."""
        booking = self.get(booking_id)
        if booking.status != STATUS_PENDING:
            raise ConflictError("This booking is not waiting for payment verification.", code="already_verified")
        booking.status = STATUS_VERIFIED
        self.session.commit()
        self.session.refresh(booking)
        return booking

    def list(self, status: str | None = None, limit: int = 50, offset: int = 0) -> tuple[list[BookingRequest], int]:
        query = select(BookingRequest)
        count_query = select(func.count()).select_from(BookingRequest)
        if status:
            query = query.where(BookingRequest.status == status)
            count_query = count_query.where(BookingRequest.status == status)
        items = self.session.scalars(query.order_by(BookingRequest.id.desc()).limit(limit).offset(offset)).all()
        return list(items), int(self.session.scalar(count_query) or 0)

    def count(self) -> int:
        return int(self.session.scalar(select(func.count()).select_from(BookingRequest)) or 0)

    def issue_ticket(self, booking_id: int) -> BookingRequest:
        """Mark a payment-verified booking as issued and attach a (demo) 6-character PNR."""
        booking = self.get(booking_id)
        if booking.status == STATUS_ISSUED:
            raise ConflictError("A PNR was already issued for this booking.", code="already_issued")
        if booking.status != STATUS_VERIFIED:
            raise ConflictError("Verify the payment before issuing a PNR.", code="payment_not_verified")
        booking.pnr_code = self._unique_pnr()
        booking.status = STATUS_ISSUED
        self.session.commit()
        self.session.refresh(booking)
        return booking

    def _unique_pnr(self) -> str:
        for _ in range(20):
            pnr = "".join(secrets.choice(_PNR_ALPHABET) for _ in range(6))
            taken = self.session.scalar(select(func.count()).select_from(BookingRequest).where(BookingRequest.pnr_code == pnr))
            if not taken:
                return pnr
        raise ConflictError("Could not generate a unique PNR, please retry.", code="pnr_generation_failed")
