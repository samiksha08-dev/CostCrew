"""Pure Python domain model for one participant's share of an expense."""

from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class ExpenseShare:
    """A persisted paise amount allocated to one participant for an expense."""

    expense_id: UUID
    participant_id: UUID
    share_paise: int
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        for field_name in ("id", "expense_id", "participant_id"):
            if not isinstance(getattr(self, field_name), UUID):
                raise ValueError(f"{field_name} must be a UUID")

        if isinstance(self.share_paise, bool) or not isinstance(self.share_paise, int):
            raise ValueError("share_paise must be an integer")
        if self.share_paise < 0:
            raise ValueError("share_paise must not be negative")
