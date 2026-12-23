"""Pure-Python helpers for validating and aggregating Brexit poll rows."""

from collections import defaultdict
from collections.abc import Iterable, Mapping
import math
from typing import Any


_SHARE_KEYS = ("leave", "remain", "undecided")
_AGGREGATION_KEYS = ("poll_type", "pollster", "samplesize")
_DEFAULT_TOLERANCE = 1e-6


def _rows_as_list(rows: Iterable[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Materialize rows once so validation and aggregation see the same data."""
    try:
        return list(rows)
    except TypeError as exc:
        raise ValueError("rows must be an iterable of mappings") from exc


def _require_mapping(row: Any, row_index: int) -> Mapping[str, Any]:
    if not isinstance(row, Mapping):
        raise ValueError(f"row {row_index} must be a mapping")
    return row


def _require_keys(
    row: Mapping[str, Any], row_index: int, keys: Iterable[str]
) -> None:
    for key in keys:
        if key not in row:
            raise ValueError(f"row {row_index} missing required key '{key}'")


def _finite_number(value: Any, row_index: int, key: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"row {row_index} key '{key}' must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"row {row_index} key '{key}' must be finite")
    return number


def validate_share_sums(
    rows: Iterable[Mapping[str, Any]], tolerance: float = _DEFAULT_TOLERANCE
) -> list[bool]:
    """Return whether each row's leave + remain + undecided is near 1.0.

    ``tolerance`` is the maximum absolute difference allowed from 1.0. Results
    preserve input order. Missing share columns and non-numeric/non-finite values
    raise a row-indexed ``ValueError``.
    """
    row_list = _rows_as_list(rows)
    tolerance_value = _finite_number(tolerance, -1, "tolerance")
    if tolerance_value < 0:
        raise ValueError("tolerance must be non-negative")

    valid_rows: list[bool] = []
    for row_index, raw_row in enumerate(row_list):
        row = _require_mapping(raw_row, row_index)
        _require_keys(row, row_index, _SHARE_KEYS)
        share_sum = sum(
            _finite_number(row[key], row_index, key) for key in _SHARE_KEYS
        )
        valid_rows.append(abs(share_sum - 1.0) <= tolerance_value)

    return valid_rows


def aggregate_by_poll_type_and_pollster(
    rows: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Aggregate unweighted mean shares by poll type and pollster.

    Rows are excluded when their share sum is outside the default validation
    tolerance or their sample size is non-positive. Output share averages are
    percentages, and ``poll_count`` counts only included rows. Groups are
    returned in first-seen order.
    """
    row_list = _rows_as_list(rows)
    if not row_list:
        return []

    share_validity = validate_share_sums(row_list)
    groups: dict[tuple[Any, Any], dict[str, Any]] = defaultdict(
        lambda: {
            "leave_total": 0.0,
            "remain_total": 0.0,
            "undecided_total": 0.0,
            "poll_count": 0,
        }
    )

    for row_index, (raw_row, shares_are_valid) in enumerate(
        zip(row_list, share_validity)
    ):
        row = _require_mapping(raw_row, row_index)
        _require_keys(row, row_index, _AGGREGATION_KEYS)
        samplesize = _finite_number(row["samplesize"], row_index, "samplesize")
        if not shares_are_valid or samplesize <= 0:
            continue

        group_key = (row["poll_type"], row["pollster"])
        totals = groups[group_key]
        for share_key in _SHARE_KEYS:
            totals[f"{share_key}_total"] += _finite_number(
                row[share_key], row_index, share_key
            )
        totals["poll_count"] += 1

    result: list[dict[str, Any]] = []
    for (poll_type, pollster), totals in groups.items():
        count = totals["poll_count"]
        if count == 0:
            continue
        result.append(
            {
                "poll_type": poll_type,
                "pollster": pollster,
                "avg_leave_pct": 100.0 * totals["leave_total"] / count,
                "avg_remain_pct": 100.0 * totals["remain_total"] / count,
                "avg_undecided_pct": 100.0 * totals["undecided_total"] / count,
                "poll_count": count,
            }
        )

    return result
