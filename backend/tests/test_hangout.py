from datetime import date, datetime, timezone
from uuid import UUID

import pytest

from backend.app.domain.hangout import Hangout, HangoutStatus


def test_hangout_uses_default_values() -> None:
    hangout = Hangout(title="Weekend brunch")

    assert isinstance(hangout.id, UUID)
    assert hangout.planned_date is None
    assert hangout.status is HangoutStatus.ACTIVE
    assert hangout.cover_image_ref is None
    assert hangout.created_at.tzinfo is timezone.utc
    assert hangout.updated_at.tzinfo is timezone.utc


def test_hangout_accepts_explicit_values() -> None:
    hangout_id = UUID("12345678-1234-5678-1234-567812345678")
    created_at = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    updated_at = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)

    hangout = Hangout(
        id=hangout_id,
        title="Road trip",
        planned_date=date(2026, 2, 14),
        status=HangoutStatus.SETTLED,
        cover_image_ref="covers/road-trip.jpg",
        created_at=created_at,
        updated_at=updated_at,
    )

    assert hangout.id == hangout_id
    assert hangout.title == "Road trip"
    assert hangout.planned_date == date(2026, 2, 14)
    assert hangout.status is HangoutStatus.SETTLED
    assert hangout.cover_image_ref == "covers/road-trip.jpg"
    assert hangout.created_at == created_at
    assert hangout.updated_at == updated_at


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_hangout_rejects_empty_or_whitespace_title(title: str) -> None:
    with pytest.raises(ValueError, match="title must not be empty"):
        Hangout(title=title)


def test_hangout_trims_title() -> None:
    assert Hangout(title="  Movie night  ").title == "Movie night"


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (HangoutStatus.ACTIVE, HangoutStatus.ACTIVE),
        (HangoutStatus.SETTLED, HangoutStatus.SETTLED),
    ],
)
def test_hangout_accepts_each_status(
    status: HangoutStatus, expected: HangoutStatus
) -> None:
    assert Hangout(title="Plan", status=status).status is expected


@pytest.mark.parametrize("field_name", ["created_at", "updated_at"])
def test_hangout_rejects_naive_timestamps(field_name: str) -> None:
    with pytest.raises(ValueError, match=f"{field_name} must be a timezone-aware UTC timestamp"):
        Hangout(title="Plan", **{field_name: datetime(2026, 1, 1)})
