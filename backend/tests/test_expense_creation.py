from datetime import date, datetime, timezone
from uuid import uuid4

import pytest

from backend.app.domain.expense import Expense
from backend.app.domain.expense_share import ExpenseShare
from backend.app.domain.hangout import Hangout, HangoutStatus
from backend.app.domain.hangout_participant import HangoutParticipant
from backend.app.services.expense_creation import create_expense_with_equal_shares


def make_memberships(
    hangout_id, participant_ids, *, left_participant_ids=()
):
    joined_at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [
        HangoutParticipant(
            hangout_id=hangout_id,
            participant_id=participant_id,
            joined_at=joined_at,
            left_at=(
                datetime(2026, 1, 2, tzinfo=timezone.utc)
                if participant_id in left_participant_ids
                else None
            ),
        )
        for participant_id in participant_ids
    ]


def test_creates_expense_with_correct_fields_and_shares() -> None:
    hangout = Hangout(title="Brunch")
    participant_ids = [uuid4(), uuid4(), uuid4()]
    memberships = make_memberships(hangout.id, participant_ids)

    expense, shares = create_expense_with_equal_shares(
        hangout,
        memberships,
        paid_by_participant_id=participant_ids[0],
        title="  Cafe bill  ",
        amount_paise=10000,
        split_participant_ids=participant_ids,
        expense_date=date(2026, 1, 1),
    )

    assert isinstance(expense, Expense)
    assert expense.hangout_id == hangout.id
    assert expense.paid_by_participant_id == participant_ids[0]
    assert expense.title == "Cafe bill"
    assert expense.amount_paise == 10000
    assert expense.expense_date == date(2026, 1, 1)
    assert len(shares) == 3
    assert all(isinstance(share, ExpenseShare) for share in shares)
    assert all(share.expense_id == expense.id for share in shares)
    assert [share.participant_id for share in shares] == participant_ids
    assert [share.share_paise for share in shares] == [3334, 3333, 3333]
    assert sum(share.share_paise for share in shares) == expense.amount_paise


def test_payer_may_be_included_in_the_split() -> None:
    hangout = Hangout(title="Lunch")
    payer_id, other_id = uuid4(), uuid4()
    memberships = make_memberships(hangout.id, [payer_id, other_id])

    expense, shares = create_expense_with_equal_shares(
        hangout, memberships, payer_id, "Lunch", 100, [payer_id, other_id]
    )

    assert expense.paid_by_participant_id == payer_id
    assert [share.participant_id for share in shares] == [payer_id, other_id]


def test_payer_may_be_excluded_from_the_split() -> None:
    hangout = Hangout(title="Lunch")
    payer_id, first_split_id, second_split_id = uuid4(), uuid4(), uuid4()
    memberships = make_memberships(
        hangout.id, [payer_id, first_split_id, second_split_id]
    )

    expense, shares = create_expense_with_equal_shares(
        hangout,
        memberships,
        payer_id,
        "Lunch",
        101,
        [first_split_id, second_split_id],
    )

    assert expense.paid_by_participant_id == payer_id
    assert [share.participant_id for share in shares] == [
        first_split_id,
        second_split_id,
    ]
    assert [share.share_paise for share in shares] == [51, 50]


def test_rejects_inactive_hangout() -> None:
    hangout = Hangout(title="Finished", status=HangoutStatus.SETTLED)
    payer_id = uuid4()

    with pytest.raises(ValueError, match="only be added to an active hangout"):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [payer_id]),
            payer_id,
            "Cost",
            100,
            [payer_id],
        )


def test_rejects_invalid_payer_uuid() -> None:
    hangout = Hangout(title="Plan")
    member_id = uuid4()

    with pytest.raises(
        ValueError, match="paid_by_participant_id must be a UUID"
    ):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [member_id]),
            "invalid-id",
            "Cost",
            100,
            [member_id],
        )


def test_rejects_payer_without_membership() -> None:
    hangout = Hangout(title="Plan")
    unregistered_payer_id, split_member_id = uuid4(), uuid4()

    with pytest.raises(ValueError, match="payer must be a current member of this hangout"):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [split_member_id]),
            unregistered_payer_id,
            "Cost",
            100,
            [split_member_id],
        )


def test_rejects_split_participant_without_membership() -> None:
    hangout = Hangout(title="Plan")
    payer_id, nonmember_id = uuid4(), uuid4()

    with pytest.raises(ValueError, match="every split participant must be a current member"):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [payer_id]),
            payer_id,
            "Cost",
            100,
            [nonmember_id],
        )


def test_rejects_participant_who_left_hangout() -> None:
    hangout = Hangout(title="Plan")
    payer_id, former_member_id = uuid4(), uuid4()
    memberships = make_memberships(
        hangout.id, [payer_id, former_member_id], left_participant_ids=[former_member_id]
    )

    with pytest.raises(ValueError, match="every split participant must be a current member"):
        create_expense_with_equal_shares(
            hangout,
            memberships,
            payer_id,
            "Cost",
            100,
            [former_member_id],
        )


def test_rejects_payer_who_left_hangout() -> None:
    hangout = Hangout(title="Plan")
    former_payer_id, split_id = uuid4(), uuid4()
    memberships = make_memberships(
        hangout.id,
        [former_payer_id, split_id],
        left_participant_ids=[former_payer_id],
    )

    with pytest.raises(ValueError, match="payer must be a current member"):
        create_expense_with_equal_shares(
            hangout, memberships, former_payer_id, "Cost", 100, [split_id]
        )


def test_rejects_membership_from_another_hangout() -> None:
    hangout = Hangout(title="Plan")
    other_hangout = Hangout(title="Other plan")
    payer_id = uuid4()
    memberships = make_memberships(other_hangout.id, [payer_id])

    with pytest.raises(ValueError, match="membership belongs to a different hangout"):
        create_expense_with_equal_shares(
            hangout, memberships, payer_id, "Cost", 100, [payer_id]
        )


def test_rejects_duplicate_membership_records() -> None:
    hangout = Hangout(title="Plan")
    payer_id = uuid4()
    membership = make_memberships(hangout.id, [payer_id])[0]

    with pytest.raises(ValueError, match="duplicate membership for a participant"):
        create_expense_with_equal_shares(
            hangout,
            [membership, membership],
            payer_id,
            "Cost",
            100,
            [payer_id],
        )


@pytest.mark.parametrize("amount_paise", [0, -1, 1.5, True])
def test_rejects_invalid_amount(amount_paise: object) -> None:
    hangout = Hangout(title="Plan")
    payer_id = uuid4()

    with pytest.raises(ValueError):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [payer_id]),
            payer_id,
            "Cost",
            amount_paise,
            [payer_id],
        )


@pytest.mark.parametrize("title", ["", "   "])
def test_rejects_invalid_title(title: str) -> None:
    hangout = Hangout(title="Plan")
    payer_id = uuid4()

    with pytest.raises(ValueError, match="title must not be empty"):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [payer_id]),
            payer_id,
            title,
            100,
            [payer_id],
        )


@pytest.mark.parametrize("split_participant_ids", [[], ["invalid-id"]])
def test_rejects_invalid_split_participants(split_participant_ids: object) -> None:
    hangout = Hangout(title="Plan")
    payer_id = uuid4()

    with pytest.raises(ValueError):
        create_expense_with_equal_shares(
            hangout,
            make_memberships(hangout.id, [payer_id]),
            payer_id,
            "Cost",
            100,
            split_participant_ids,
        )
