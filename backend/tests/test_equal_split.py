from uuid import uuid4

import pytest

from backend.app.services.equal_split import calculate_equal_shares


def test_equal_split_handles_even_amount() -> None:
    participant_ids = [uuid4(), uuid4()]

    shares = calculate_equal_shares(100, participant_ids)

    assert shares == {participant_ids[0]: 50, participant_ids[1]: 50}


def test_equal_split_distributes_remainder_in_supplied_order() -> None:
    participant_ids = [uuid4(), uuid4(), uuid4()]

    shares = calculate_equal_shares(10000, participant_ids)

    assert list(shares) == participant_ids
    assert [shares[participant_id] for participant_id in participant_ids] == [
        3334,
        3333,
        3333,
    ]


def test_equal_split_handles_one_paisa_across_two_participants() -> None:
    participant_ids = [uuid4(), uuid4()]

    shares = calculate_equal_shares(1, participant_ids)

    assert [shares[participant_id] for participant_id in participant_ids] == [1, 0]


def test_equal_split_distributes_four_way_remainder() -> None:
    participant_ids = [uuid4() for _ in range(4)]

    shares = calculate_equal_shares(10, participant_ids)

    assert [shares[participant_id] for participant_id in participant_ids] == [
        3,
        3,
        2,
        2,
    ]


def test_equal_split_preserves_total_and_limits_share_difference() -> None:
    participant_ids = [uuid4() for _ in range(7)]

    shares = calculate_equal_shares(101, participant_ids)

    assert sum(shares.values()) == 101
    assert max(shares.values()) - min(shares.values()) <= 1


@pytest.mark.parametrize("total_paise", [0, -1, -100])
def test_equal_split_rejects_zero_or_negative_amount(total_paise: int) -> None:
    with pytest.raises(ValueError, match="total_paise must be greater than zero"):
        calculate_equal_shares(total_paise, [uuid4()])


@pytest.mark.parametrize("total_paise", [1.5, 100.0, True, False])
def test_equal_split_rejects_non_integer_amount(total_paise: object) -> None:
    with pytest.raises(ValueError, match="total_paise must be an integer"):
        calculate_equal_shares(total_paise, [uuid4()])


def test_equal_split_rejects_empty_participant_sequence() -> None:
    with pytest.raises(ValueError, match="participant_ids must not be empty"):
        calculate_equal_shares(100, [])


@pytest.mark.parametrize("participant_id", ["not-a-uuid", 123, None])
def test_equal_split_rejects_invalid_participant_ids(participant_id: object) -> None:
    with pytest.raises(ValueError, match="every participant ID must be a UUID"):
        calculate_equal_shares(100, [participant_id])


def test_equal_split_rejects_duplicate_participant_ids() -> None:
    participant_id = uuid4()

    with pytest.raises(ValueError, match="participant_ids must not contain duplicates"):
        calculate_equal_shares(100, [participant_id, participant_id])


@pytest.mark.parametrize("participant_ids", [{uuid4()}, frozenset({uuid4()}), {uuid4(): 1}])
def test_equal_split_rejects_unordered_collections(participant_ids: object) -> None:
    with pytest.raises(ValueError, match="participant_ids must be an ordered sequence"):
        calculate_equal_shares(100, participant_ids)
