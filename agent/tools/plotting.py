"""
Visualization tools.

Plotting is a capability available to the reasoning model.
The plotting layer does not decide what should be plotted;
the model supplies the requested variables and annotations.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional


def create_time_series_figure(
    data: Any,
    x: str,
    y: List[str],
    output_path: str,
    title: Optional[str] = None,
    x_label: Optional[str] = None,
    y_label: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Create a time-series figure from tabular data.

    Returns metadata describing the generated figure.
    """

    import matplotlib

    matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    if isinstance(data, dict):
        columns = data
    elif isinstance(data, list):
        columns = {}

        for row in data:
            if not isinstance(row, dict):
                continue

            for key, value in row.items():
                columns.setdefault(key, []).append(value)
    else:
        raise TypeError(
            "data must be a dictionary of columns "
            "or a list of records"
        )

    if x not in columns:
        raise ValueError(
            f"X variable '{x}' was not found."
        )

    fig, ax = plt.subplots(figsize=(10, 6))

    x_values = columns[x]

    plotted = []

    for variable in y:
        if variable not in columns:
            continue

        ax.plot(
            x_values,
            columns[variable],
            label=variable,
        )

        plotted.append(variable)

    if not plotted:
        plt.close(fig)

        raise ValueError(
            "None of the requested Y variables were found."
        )

    if title:
        ax.set_title(title)

    ax.set_xlabel(
        x_label or x
    )

    if y_label:
        ax.set_ylabel(y_label)

    ax.grid(True, alpha=0.25)
    ax.legend()

    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)

    return {
        "type": "figure",
        "figure": str(output),
        "plot_type": "time_series",
        "x": x,
        "y": plotted,
        "title": title,
    }
