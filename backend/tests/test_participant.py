from datetime import datetime, timezone
from uuid import UUID

import pytest

from backend.app.domain.participant import Participant


def test_participant_uses_sensible_defaults() -> None:
    participant = Participant(display_name="Sam")

    assert isinstance(participant.id, UUID)
    assert participant.email is None
    assert isinstance(participant.created_at, datetime)
    assert participant.created_at.tzinfo is timezone.utc


def test_participant_accepts_email_and_explicit_values() -> None:
    participant_id = UUID("12345678-1234-5678-1234-567812345678")
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    participant = Participant(
        id=participant_id,
        display_name="Ava",
        email="ava@example.com",
        created_at=created_at,
    )

    assert participant.id == participant_id
    assert participant.display_name == "Ava"
    assert participant.email == "ava@example.com"
    assert participant.created_at == created_at


@pytest.mark.parametrize("display_name", ["", "   ", "\t\n"])
def test_participant_rejects_empty_display_name(display_name: str) -> None:
    with pytest.raises(ValueError, match="display_name must not be empty"):
        Participant(display_name=display_name)


def test_participant_trims_display_name() -> None:
    participant = Participant(display_name="  Kai  ")

    assert participant.display_name == "Kai"
