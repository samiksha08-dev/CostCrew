"""Pure Python domain model for a person taking part in CostCrew."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Participant:
    """A person who can participate in hangouts without a user account."""

    display_name: str
    id: UUID = field(default_factory=uuid4)
    email: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not isinstance(self.display_name, str) or not self.display_name.strip():
            raise ValueError("display_name must not be empty")
        self.display_name = self.display_name.strip()
