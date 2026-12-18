"""Pure Python domain model for an expense in a CostCrew hangout."""

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Expense:
    """A recorded amount paid by one participant for a hangout."""

    hangout_id: UUID
    paid_by_participant_id: UUID
    title: str
    amount_paise: int
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    expense_date: Optional[date] = None

    def __post_init__(self) -> None:
        for field_name in ("id", "hangout_id", "paid_by_participant_id"):
            if not isinstance(getattr(self, field_name), UUID):
                raise ValueError(f"{field_name} must be a UUID")

        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("title must not be empty")
        self.title = self.title.strip()

        if isinstance(self.amount_paise, bool) or not isinstance(self.amount_paise, int):
            raise ValueError("amount_paise must be an integer")
        if self.amount_paise <= 0:
            raise ValueError("amount_paise must be greater than zero")

        self._validate_utc_timestamp("created_at", self.created_at)

        if self.expense_date is not None and (
            not isinstance(self.expense_date, date)
            or isinstance(self.expense_date, datetime)
        ):
            raise ValueError("expense_date must be a date")

    @staticmethod
    def _validate_utc_timestamp(field_name: str, value: datetime) -> None:
        if (
            not isinstance(value, datetime)
            or value.tzinfo is None
            or value.utcoffset() != timezone.utc.utcoffset(value)
        ):
            raise ValueError(f"{field_name} must be a timezone-aware UTC timestamp")
