"""Render the current benchmark CSV as a readable PNG table preview."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_ROOT / "results" / "benchmark_results.csv"
OUTPUT_PATH = PROJECT_ROOT / "documentation" / "screenshots" / "benchmark_results_preview.png"

matplotlib_cache = Path(tempfile.gettempdir()) / "campus-shuttle-matplotlib"
matplotlib_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_cache))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def main() -> Path:
    """Read the saved measurements and render all CSV rows without inventing data."""
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Benchmark CSV was not found: {CSV_PATH}")

    data = pd.read_csv(CSV_PATH)
    if data.empty:
        raise ValueError(f"Benchmark CSV contains no rows: {CSV_PATH}")

    display = pd.DataFrame(
        {
            "Graph": data["graph_type"].str.title(),
            "Vertices": data["vertex_count"].map(lambda value: f"{int(value):,}"),
            "Edges": data["edge_count"].map(lambda value: f"{int(value):,}"),
            "Density": data["graph_density"].map(lambda value: f"{float(value):.5f}"),
            "Algorithm": data["algorithm_name"],
            "Runs": data["repetitions"].map(str),
            "Mean runtime (s)": data["average_runtime_seconds"].map(lambda value: f"{float(value):.8f}"),
            "Seed": data["random_seed"].map(str),
        }
    )

    figure_height = max(5.5, 0.34 * (len(display) + 2))
    figure, axis = plt.subplots(figsize=(16, figure_height))
    axis.axis("off")
    axis.set_title(
        "Current Benchmark Results CSV",
        fontsize=17,
        fontweight="bold",
        color="#17324D",
        pad=16,
    )
    table = axis.table(
        cellText=display.values.tolist(),
        colLabels=display.columns.tolist(),
        cellLoc="center",
        colLoc="center",
        loc="center",
        colColours=["#245A8D"] * len(display.columns),
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.35)
    for (row, _column), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(color="white", weight="bold")
            cell.set_edgecolor("white")
        else:
            cell.set_facecolor("#F4F7FA" if row % 2 == 0 else "white")
            cell.set_edgecolor("#CBD5E0")
    table.auto_set_column_width(col=list(range(len(display.columns))))
    figure.text(
        0.5,
        0.015,
        "Source: results/benchmark_results.csv. Runtime values are means in seconds.",
        ha="center",
        fontsize=9,
        color="#4A5568",
    )
    figure.tight_layout(rect=(0.01, 0.035, 0.99, 0.98))
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT_PATH, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(f"Generated: {OUTPUT_PATH}")
    return OUTPUT_PATH


if __name__ == "__main__":
    main()
