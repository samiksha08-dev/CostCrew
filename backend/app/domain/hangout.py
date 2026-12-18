"""Pure Python domain model for a CostCrew hangout."""

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class HangoutStatus(Enum):
    """Lifecycle states supported for a hangout."""

    ACTIVE = "active"
    SETTLED = "settled"


@dataclass
class Hangout:
    """A plan whose costs can be shared by its participants."""

    title: str
    id: UUID = field(default_factory=uuid4)
    planned_date: Optional[date] = None
    status: HangoutStatus = HangoutStatus.ACTIVE
    cover_image_ref: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("title must not be empty")
        self.title = self.title.strip()

        if not isinstance(self.status, HangoutStatus):
            raise ValueError("status must be a HangoutStatus value")

        self._validate_utc_timestamp("created_at", self.created_at)
        self._validate_utc_timestamp("updated_at", self.updated_at)

    @staticmethod
    def _validate_utc_timestamp(field_name: str, value: datetime) -> None:
        if (
            not isinstance(value, datetime)
            or value.tzinfo is None
            or value.utcoffset() != timezone.utc.utcoffset(value)
        ):
            raise ValueError(f"{field_name} must be a timezone-aware UTC timestamp")
