"""
Generic numerical analysis tools.

These functions deliberately do not interpret engineering meaning.
They calculate reproducible numerical evidence that the reasoning
model can use when deciding what the results mean.
"""

from __future__ import annotations

from math import sqrt
from statistics import mean, median, stdev
from typing import Any, Dict, Iterable, List, Optional


def _numeric_values(values: Iterable[Any]) -> List[float]:
    result = []

    for value in values:
        if value is None:
            continue

        try:
            number = float(value)
        except (TypeError, ValueError):
            continue

        if number != number:  # NaN
            continue

        result.append(number)

    return result


def _percentile(values: List[float], p: float) -> Optional[float]:
    if not values:
        return None

    values = sorted(values)

    if len(values) == 1:
        return values[0]

    position = (len(values) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)

    fraction = position - lower

    return (
        values[lower]
        + fraction * (values[upper] - values[lower])
    )


def summarize_values(values: Iterable[Any]) -> Dict[str, Any]:
    """Return descriptive statistics for one numerical variable."""

    numeric = _numeric_values(values)

    if not numeric:
        return {
            "n": 0,
            "mean": None,
            "std": None,
            "median": None,
            "min": None,
            "max": None,
            "q25": None,
            "q75": None,
        }

    return {
        "n": len(numeric),
        "mean": mean(numeric),
        "std": stdev(numeric) if len(numeric) > 1 else 0.0,
        "median": median(numeric),
        "min": min(numeric),
        "max": max(numeric),
        "q25": _percentile(numeric, 0.25),
        "q75": _percentile(numeric, 0.75),
    }


def calculate_summary_statistics(
    data: Any,
    variables: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Calculate summary statistics.

    Supported input forms:

        [
            {"time": 0.0, "force": 100},
            {"time": 0.1, "force": 120},
        ]

    or:

        {
            "time": [0.0, 0.1],
            "force": [100, 120],
        }

    The function returns structured evidence rather than prose.
    """

    columns: Dict[str, List[Any]] = {}

    if isinstance(data, dict):
        for name, values in data.items():
            if isinstance(values, (list, tuple)):
                columns[str(name)] = list(values)

    elif isinstance(data, list):
        for row in data:
            if not isinstance(row, dict):
                continue

            for name, value in row.items():
                columns.setdefault(str(name), []).append(value)

    if variables:
        columns = {
            name: columns[name]
            for name in variables
            if name in columns
        }

    statistics = {
        name: summarize_values(values)
        for name, values in columns.items()
    }

    return {
        "type": "summary_statistics",
        "variables": list(statistics.keys()),
        "statistics": statistics,
    }
