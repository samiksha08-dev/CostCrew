"""Business logic for creating an expense and its equal participant shares."""

from collections.abc import Sequence
from datetime import date
from typing import List, Optional, Tuple
from uuid import UUID

from backend.app.domain.expense import Expense
from backend.app.domain.expense_share import ExpenseShare
from backend.app.domain.hangout import Hangout, HangoutStatus
from backend.app.domain.hangout_participant import HangoutParticipant
from backend.app.services.equal_split import calculate_equal_shares


def create_expense_with_equal_shares(
    hangout: Hangout,
    memberships: Sequence[HangoutParticipant],
    paid_by_participant_id: UUID,
    title: str,
    amount_paise: int,
    split_participant_ids: Sequence[UUID],
    expense_date: Optional[date] = None,
) -> Tuple[Expense, List[ExpenseShare]]:
    """Create an expense and its per-participant equal shares without persistence."""
    if not isinstance(hangout, Hangout):
        raise ValueError("hangout must be a Hangout")
    if hangout.status is not HangoutStatus.ACTIVE:
        raise ValueError("expenses can only be added to an active hangout")

    # Calculate first so the amount, ordered sequence, UUIDs, and duplicate split
    # participants are validated by the existing equal-splitting business rule.
    allocations = calculate_equal_shares(amount_paise, split_participant_ids)

    if not isinstance(paid_by_participant_id, UUID):
        raise ValueError("paid_by_participant_id must be a UUID")

    if isinstance(memberships, (set, frozenset, dict)) or not isinstance(
        memberships, Sequence
    ):
        raise ValueError("memberships must be an ordered sequence")

    memberships_by_participant = {}
    for membership in memberships:
        if not isinstance(membership, HangoutParticipant):
            raise ValueError("every membership must be a HangoutParticipant")
        if membership.hangout_id != hangout.id:
            raise ValueError("membership belongs to a different hangout")
        if membership.participant_id in memberships_by_participant:
            raise ValueError("duplicate membership for a participant")
        memberships_by_participant[membership.participant_id] = membership

    payer_membership = memberships_by_participant.get(paid_by_participant_id)
    if payer_membership is None or not payer_membership.is_current_member:
        raise ValueError("payer must be a current member of this hangout")

    for participant_id in allocations:
        membership = memberships_by_participant.get(participant_id)
        if membership is None or not membership.is_current_member:
            raise ValueError(
                "every split participant must be a current member of this hangout"
            )

    expense = Expense(
        hangout_id=hangout.id,
        paid_by_participant_id=paid_by_participant_id,
        title=title,
        amount_paise=amount_paise,
        expense_date=expense_date,
    )
    shares = [
        ExpenseShare(
            expense_id=expense.id,
            participant_id=participant_id,
            share_paise=allocations[participant_id],
        )
        for participant_id in allocations
    ]
    return expense, shares
