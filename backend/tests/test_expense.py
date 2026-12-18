from datetime import date, datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest

from backend.app.domain.expense import Expense


def test_expense_uses_default_values() -> None:
    expense = Expense(
        hangout_id=uuid4(),
        paid_by_participant_id=uuid4(),
        title="Coffee",
        amount_paise=12500,
    )

    assert isinstance(expense.id, UUID)
    assert expense.created_at.tzinfo is timezone.utc
    assert expense.expense_date is None


def test_expense_accepts_explicit_values() -> None:
    expense_id = UUID("12345678-1234-5678-1234-567812345678")
    hangout_id = UUID("22345678-1234-5678-1234-567812345678")
    payer_id = UUID("32345678-1234-5678-1234-567812345678")
    created_at = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)

    expense = Expense(
        id=expense_id,
        hangout_id=hangout_id,
        paid_by_participant_id=payer_id,
        title="  Brunch  ",
        amount_paise=98765,
        created_at=created_at,
        expense_date=date(2026, 1, 1),
    )

    assert expense.id == expense_id
    assert expense.hangout_id == hangout_id
    assert expense.paid_by_participant_id == payer_id
    assert expense.title == "Brunch"
    assert expense.amount_paise == 98765
    assert expense.created_at == created_at
    assert expense.expense_date == date(2026, 1, 1)


@pytest.mark.parametrize(
    "field_name", ["id", "hangout_id", "paid_by_participant_id"]
)
def test_expense_rejects_invalid_uuid_fields(field_name: str) -> None:
    values = {
        "hangout_id": uuid4(),
        "paid_by_participant_id": uuid4(),
        "title": "Coffee",
        "amount_paise": 100,
    }
    values[field_name] = "not-a-uuid"

    with pytest.raises(ValueError, match=f"{field_name} must be a UUID"):
        Expense(**values)


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_expense_rejects_empty_or_whitespace_title(title: str) -> None:
    with pytest.raises(ValueError, match="title must not be empty"):
        Expense(
            hangout_id=uuid4(),
            paid_by_participant_id=uuid4(),
            title=title,
            amount_paise=100,
        )


def test_expense_trims_title() -> None:
    expense = Expense(
        hangout_id=uuid4(),
        paid_by_participant_id=uuid4(),
        title="  Taxi fare  ",
        amount_paise=100,
    )

    assert expense.title == "Taxi fare"


@pytest.mark.parametrize("amount", [0, -1, -100])
def test_expense_rejects_zero_or_negative_amount(amount: int) -> None:
    with pytest.raises(ValueError, match="amount_paise must be greater than zero"):
        Expense(
            hangout_id=uuid4(),
            paid_by_participant_id=uuid4(),
            title="Coffee",
            amount_paise=amount,
        )


@pytest.mark.parametrize("amount", [1.5, 100.0, True, False])
def test_expense_rejects_non_integer_amount(amount: object) -> None:
    with pytest.raises(ValueError, match="amount_paise must be an integer"):
        Expense(
            hangout_id=uuid4(),
            paid_by_participant_id=uuid4(),
            title="Coffee",
            amount_paise=amount,
        )


@pytest.mark.parametrize(
    "created_at",
    [
        datetime(2026, 1, 1),
        datetime(2026, 1, 1, tzinfo=timezone(timedelta(hours=5, minutes=30))),
    ],
)
def test_expense_rejects_non_utc_created_at(created_at: datetime) -> None:
    with pytest.raises(
        ValueError, match="created_at must be a timezone-aware UTC timestamp"
    ):
        Expense(
            hangout_id=uuid4(),
            paid_by_participant_id=uuid4(),
            title="Coffee",
            amount_paise=100,
            created_at=created_at,
        )


@pytest.mark.parametrize("expense_date", ["2026-01-01", datetime(2026, 1, 1)])
def test_expense_rejects_invalid_expense_date(expense_date: object) -> None:
    with pytest.raises(ValueError, match="expense_date must be a date"):
        Expense(
            hangout_id=uuid4(),
            paid_by_participant_id=uuid4(),
            title="Coffee",
            amount_paise=100,
            expense_date=expense_date,
        )
