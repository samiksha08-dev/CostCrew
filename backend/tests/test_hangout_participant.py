from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest

from backend.app.domain.hangout_participant import HangoutParticipant


def test_membership_uses_default_values() -> None:
    membership = HangoutParticipant(hangout_id=uuid4(), participant_id=uuid4())

    assert isinstance(membership.id, UUID)
    assert membership.joined_at.tzinfo is timezone.utc
    assert membership.left_at is None
    assert membership.is_current_member


def test_membership_accepts_explicit_uuid_values() -> None:
    membership_id = UUID("12345678-1234-5678-1234-567812345678")
    hangout_id = UUID("22345678-1234-5678-1234-567812345678")
    participant_id = UUID("32345678-1234-5678-1234-567812345678")
    joined_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    membership = HangoutParticipant(
        id=membership_id,
        hangout_id=hangout_id,
        participant_id=participant_id,
        joined_at=joined_at,
    )

    assert membership.id == membership_id
    assert membership.hangout_id == hangout_id
    assert membership.participant_id == participant_id
    assert membership.joined_at == joined_at


@pytest.mark.parametrize("field_name", ["id", "hangout_id", "participant_id"])
def test_membership_rejects_invalid_ids(field_name: str) -> None:
    values = {"hangout_id": uuid4(), "participant_id": uuid4()}
    values[field_name] = "not-a-uuid"

    with pytest.raises(ValueError, match=f"{field_name} must be a UUID"):
        HangoutParticipant(**values)


def test_left_membership_is_not_current() -> None:
    joined_at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    left_at = datetime(2026, 1, 2, tzinfo=timezone.utc)

    membership = HangoutParticipant(
        hangout_id=uuid4(),
        participant_id=uuid4(),
        joined_at=joined_at,
        left_at=left_at,
    )

    assert membership.left_at == left_at
    assert not membership.is_current_member


def test_reactivation_clears_left_at() -> None:
    membership = HangoutParticipant(
        hangout_id=uuid4(),
        participant_id=uuid4(),
        joined_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        left_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
    )

    membership.reactivate()

    assert membership.left_at is None
    assert membership.is_current_member


@pytest.mark.parametrize("field_name", ["joined_at", "left_at"])
def test_membership_rejects_naive_timestamps(field_name: str) -> None:
    with pytest.raises(ValueError, match=f"{field_name} must be a timezone-aware UTC timestamp"):
        HangoutParticipant(
            hangout_id=uuid4(),
            participant_id=uuid4(),
            **{field_name: datetime(2026, 1, 1)},
        )


def test_left_at_cannot_precede_joined_at() -> None:
    joined_at = datetime(2026, 1, 2, tzinfo=timezone.utc)
    left_at = joined_at - timedelta(seconds=1)

    with pytest.raises(ValueError, match="left_at must not be earlier than joined_at"):
        HangoutParticipant(
            hangout_id=uuid4(),
            participant_id=uuid4(),
            joined_at=joined_at,
            left_at=left_at,
        )
