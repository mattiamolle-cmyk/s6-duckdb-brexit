"""Tests for the pure-Python Brexit polling helpers."""

import pytest

from src.polling import aggregate_by_poll_type_and_pollster, validate_share_sums


@pytest.fixture

def four_poll_rows():
    """Four reusable rows covering share sums, groups, and sample sizes."""
    return [
        {
            "poll_id": 1,
            "poll_type": "Online",
            "pollster": "Alpha",
            "samplesize": 100,
            "leave": 0.40,
            "remain": 0.50,
            "undecided": 0.10,
        },
        {
            "poll_id": 2,
            "poll_type": "Online",
            "pollster": "Alpha",
            "samplesize": 300,
            "leave": 0.60,
            "remain": 0.30,
            "undecided": 0.05,
        },
        {
            "poll_id": 3,
            "poll_type": "Online",
            "pollster": "Beta",
            "samplesize": 200,
            "leave": 0.20,
            "remain": 0.70,
            "undecided": 0.10,
        },
        {
            "poll_id": 4,
            "poll_type": "Online",
            "pollster": "Beta",
            "samplesize": -50,
            "leave": 0.30,
            "remain": 0.60,
            "undecided": 0.10,
        },
    ]


def test_share_sum_validation_flags_only_non_summing_row(four_poll_rows):
    # Arrange
    rows = four_poll_rows

    # Act
    is_valid = validate_share_sums(rows)

    # Assert
    assert is_valid == [
        True,   # 0.40 + 0.50 + 0.10 = 1.00 for poll 1.
        False,  # 0.60 + 0.30 + 0.05 = 0.95 for poll 2.
        True,   # 0.20 + 0.70 + 0.10 = 1.00 for poll 3.
        True,   # 0.30 + 0.60 + 0.10 = 1.00 for poll 4; size is checked separately.
    ]


def test_aggregation_groups_and_drops_invalid_shares_and_nonpositive_size(
    four_poll_rows,
):
    # Arrange
    rows = four_poll_rows

    # Act
    aggregates = aggregate_by_poll_type_and_pollster(rows)
    by_group = {
        (row["poll_type"], row["pollster"]): row for row in aggregates
    }

    # Assert
    assert set(by_group) == {
        ("Online", "Alpha"),  # Poll 1 remains; poll 2 has a 0.95 share sum.
        ("Online", "Beta"),   # Poll 3 remains; poll 4 has samplesize -50.
    }

    alpha = by_group[("Online", "Alpha")]
    assert alpha["poll_count"] == 1  # Only valid-share, positive-size poll 1 is counted.
    assert alpha["avg_leave_pct"] == pytest.approx(40.0)  # Poll 1: 0.40 × 100 = 40%.
    assert alpha["avg_remain_pct"] == pytest.approx(50.0)  # Poll 1: 0.50 × 100 = 50%.
    assert alpha["avg_undecided_pct"] == pytest.approx(10.0)  # Poll 1: 0.10 × 100 = 10%.

    beta = by_group[("Online", "Beta")]
    assert beta["poll_count"] == 1  # Poll 3 is included; poll 4's samplesize is negative.
    assert beta["avg_leave_pct"] == pytest.approx(20.0)  # Poll 3: 0.20 × 100 = 20%.
    assert beta["avg_remain_pct"] == pytest.approx(70.0)  # Poll 3: 0.70 × 100 = 70%.
    assert beta["avg_undecided_pct"] == pytest.approx(10.0)  # Poll 3: 0.10 × 100 = 10%.


def test_empty_input_returns_empty_lists():
    # Arrange
    rows = []

    # Act
    validation = validate_share_sums(rows)
    aggregates = aggregate_by_poll_type_and_pollster(rows)

    # Assert
    assert validation == []  # There are no rows to validate.
    assert aggregates == []  # There are no rows to aggregate.


def test_missing_required_keys_raise_clear_value_errors():
    # Arrange
    missing_share = {"leave": 0.4, "undecided": 0.1}  # The remain key is absent.
    missing_group_key = {
        "pollster": "Alpha",
        "samplesize": 100,
        "leave": 0.4,
        "remain": 0.5,
        "undecided": 0.1,
    }  # The poll_type key is absent.

    # Act / Assert
    with pytest.raises(ValueError, match=r"row 0 missing required key 'remain'"):
        validate_share_sums([missing_share])
    with pytest.raises(ValueError, match=r"row 0 missing required key 'poll_type'"):
        aggregate_by_poll_type_and_pollster([missing_group_key])


def test_share_sum_validation_accepts_custom_absolute_tolerance():
    # Arrange
    rows = [{"leave": 0.4, "remain": 0.5, "undecided": 0.0995}]

    # Act
    default_tolerance_result = validate_share_sums(rows)
    custom_tolerance_result = validate_share_sums(rows, tolerance=0.001)

    # Assert
    assert default_tolerance_result == [False]  # 0.9995 is 0.0005 below 1.0, over the 1e-6 default.
    assert custom_tolerance_result == [True]  # Difference 0.0005 is within the requested 0.001.
