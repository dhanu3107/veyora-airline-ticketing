"""First-run data: default settings and two obviously FAKE academic demo bookings."""
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.repositories.booking_repo import STATUS_ISSUED, BookingRepository, SettingsRepository

DEFAULT_SETTINGS = {
    "markup_type": "flat",
    "markup_value": "20.0",
    "data_mode": "DEMO_PORTFOLIO",
}

# Fake people, example.com e-mails and 000 phone numbers - never real customer data.
_DEMO_BOOKINGS = [
    dict(customer_name="Demo Student One", email="demo.student1@example.com", whatsapp="+49 000 0000001",
         offer_id="off_demo_qr_01", airline="Qatar Airways", route="MUC-CMB", departure_date="2026-12-18",
         stops=1, baggage="40kg Student Baggage", base_price=645.00, final_price=665.00, currency="EUR"),
    dict(customer_name="Demo Student Two", email="demo.student2@example.com", whatsapp="+49 000 0000002",
         offer_id="off_demo_ek_02", airline="Emirates", route="MUC-CMB", departure_date="2026-12-22",
         stops=1, baggage="35kg Checked + 7kg Cabin", base_price=685.00, final_price=705.00, currency="EUR"),
]


def seed_database(session_factory: sessionmaker[Session], settings: Settings) -> None:
    with session_factory() as session:
        SettingsRepository(session).ensure_defaults(DEFAULT_SETTINGS)
        repo = BookingRepository(session)
        if settings.seed_demo_data and repo.count() == 0:
            first = repo.create(**_DEMO_BOOKINGS[0])   # becomes VYT-1001
            repo.create(**_DEMO_BOOKINGS[1])           # becomes VYT-1002 (stays pending)
            first.status = STATUS_ISSUED
            first.pnr_code = "QR8M2X"
            session.commit()
