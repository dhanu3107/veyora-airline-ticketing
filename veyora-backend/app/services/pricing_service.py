"""Dynamic markup engine: wholesale price -> customer price.

Supports two modes, both editable live through the admin settings endpoint:
  * flat    - add a fixed EUR amount to the total
  * percent - add a percentage of the total
"""
from app.core.errors import BadRequestError
from app.repositories.booking_repo import SettingsRepository
from app.schemas.flight_schema import MAX_FLAT_MARKUP, MAX_PERCENT_MARKUP, MarkupType


def apply_markup(base_total: float, markup_type: str, markup_value: float) -> float:
    """Pure function (easy to test): returns the final price rounded to cents."""
    base = float(base_total)
    if markup_type == "percent":
        final = base * (1 + markup_value / 100.0)
    elif markup_type == "flat":
        final = base + markup_value
    else:
        raise BadRequestError(f"Unknown markup type: {markup_type}")
    return round(final, 2)


class PricingService:
    def __init__(self, settings_repo: SettingsRepository):
        self.settings_repo = settings_repo

    def get_markup(self) -> tuple[str, float]:
        m_type = self.settings_repo.get("markup_type", "flat")
        try:
            m_value = float(self.settings_repo.get("markup_value", "20.0"))
        except ValueError:
            m_value = 20.0
        return m_type, m_value

    def final_price(self, base_total: float) -> float:
        m_type, m_value = self.get_markup()
        return apply_markup(base_total, m_type, m_value)

    def update_markup(self, markup_type: MarkupType, markup_value: float) -> None:
        limit = MAX_PERCENT_MARKUP if markup_type == "percent" else MAX_FLAT_MARKUP
        if markup_value < 0 or markup_value > limit:
            raise BadRequestError(f"Markup value must be between 0 and {limit:g}")
        self.settings_repo.set("markup_type", markup_type)
        self.settings_repo.set("markup_value", str(markup_value))
