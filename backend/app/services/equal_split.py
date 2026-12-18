"""Business logic for distributing an expense equally among participants."""

from collections.abc import Sequence
from typing import Dict
from uuid import UUID


def calculate_equal_shares(
    total_paise: int, participant_ids: Sequence[UUID]
) -> Dict[UUID, int]:
    """Return an equal, whole-paise allocation in the supplied participant order."""
    if isinstance(total_paise, bool) or not isinstance(total_paise, int):
        raise ValueError("total_paise must be an integer")
    if total_paise <= 0:
        raise ValueError("total_paise must be greater than zero")

    if isinstance(participant_ids, (set, frozenset, dict)) or not isinstance(
        participant_ids, Sequence
    ):
        raise ValueError("participant_ids must be an ordered sequence")
    if not participant_ids:
        raise ValueError("participant_ids must not be empty")

    seen: set[UUID] = set()
    for participant_id in participant_ids:
        if not isinstance(participant_id, UUID):
            raise ValueError("every participant ID must be a UUID")
        if participant_id in seen:
            raise ValueError("participant_ids must not contain duplicates")
        seen.add(participant_id)

    base_share, remainder = divmod(total_paise, len(participant_ids))
    return {
        participant_id: base_share + (1 if index < remainder else 0)
        for index, participant_id in enumerate(participant_ids)
    }
