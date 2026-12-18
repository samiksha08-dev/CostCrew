"""Pure Python domain model for a participant's membership in a hangout."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class HangoutParticipant:
    """Membership history linking one participant to one hangout."""

    hangout_id: UUID
    participant_id: UUID
    id: UUID = field(default_factory=uuid4)
    joined_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    left_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, UUID):
            raise ValueError("id must be a UUID")
        if not isinstance(self.hangout_id, UUID):
            raise ValueError("hangout_id must be a UUID")
        if not isinstance(self.participant_id, UUID):
            raise ValueError("participant_id must be a UUID")

        self._validate_utc_timestamp("joined_at", self.joined_at)
        if self.left_at is not None:
            self._validate_utc_timestamp("left_at", self.left_at)
            if self.left_at < self.joined_at:
                raise ValueError("left_at must not be earlier than joined_at")

    @property
    def is_current_member(self) -> bool:
        """Whether the participant is currently a member of the hangout."""
        return self.left_at is None

    def reactivate(self) -> None:
        """Mark this membership current again after the participant rejoins."""
        self.left_at = None

    @staticmethod
    def _validate_utc_timestamp(field_name: str, value: datetime) -> None:
        if (
            not isinstance(value, datetime)
            or value.tzinfo is None
            or value.utcoffset() != timezone.utc.utcoffset(value)
        ):
            raise ValueError(f"{field_name} must be a timezone-aware UTC timestamp")
