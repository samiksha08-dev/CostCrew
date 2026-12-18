from uuid import UUID, uuid4

import pytest

from backend.app.domain.expense_share import ExpenseShare


def test_expense_share_generates_uuid_by_default() -> None:
    share = ExpenseShare(expense_id=uuid4(), participant_id=uuid4(), share_paise=0)

    assert isinstance(share.id, UUID)


def test_expense_share_accepts_explicit_values() -> None:
    share_id = UUID("12345678-1234-5678-1234-567812345678")
    expense_id = UUID("22345678-1234-5678-1234-567812345678")
    participant_id = UUID("32345678-1234-5678-1234-567812345678")

    share = ExpenseShare(
        id=share_id,
        expense_id=expense_id,
        participant_id=participant_id,
        share_paise=12550,
    )

    assert share.id == share_id
    assert share.expense_id == expense_id
    assert share.participant_id == participant_id
    assert share.share_paise == 12550


@pytest.mark.parametrize("field_name", ["id", "expense_id", "participant_id"])
def test_expense_share_rejects_invalid_uuid_fields(field_name: str) -> None:
    values = {
        "expense_id": uuid4(),
        "participant_id": uuid4(),
        "share_paise": 100,
    }
    values[field_name] = "not-a-uuid"

    with pytest.raises(ValueError, match=f"{field_name} must be a UUID"):
        ExpenseShare(**values)


def test_expense_share_allows_zero() -> None:
    share = ExpenseShare(expense_id=uuid4(), participant_id=uuid4(), share_paise=0)

    assert share.share_paise == 0


def test_expense_share_allows_positive_amount() -> None:
    share = ExpenseShare(expense_id=uuid4(), participant_id=uuid4(), share_paise=1)

    assert share.share_paise == 1


@pytest.mark.parametrize("amount", [-1, -100])
def test_expense_share_rejects_negative_amount(amount: int) -> None:
    with pytest.raises(ValueError, match="share_paise must not be negative"):
        ExpenseShare(expense_id=uuid4(), participant_id=uuid4(), share_paise=amount)


@pytest.mark.parametrize("amount", [1.5, 100.0, True, False, "100", None])
def test_expense_share_rejects_non_integer_amount(amount: object) -> None:
    with pytest.raises(ValueError, match="share_paise must be an integer"):
        ExpenseShare(
            expense_id=uuid4(), participant_id=uuid4(), share_paise=amount
        )
