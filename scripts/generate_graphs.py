"""Generate academic plots from measured Dijkstra benchmarks and campus roads.

Run from any directory with ``python scripts/generate_graphs.py`` or run this
file by its absolute path. Benchmark charts use the actual CSV measurements;
the campus map is drawn from the sample Graph data model.
"""

from __future__ import annotations

import sys
import os
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
matplotlib_cache = Path(tempfile.gettempdir()) / "campus-shuttle-matplotlib"
matplotlib_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_cache))

import matplotlib

matplotlib.use("Agg")  # Save figures without requiring a desktop display.

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.graph import Graph, create_sample_campus_graph


CSV_PATH = PROJECT_ROOT / "results" / "benchmark_results.csv"
OUTPUT_DIRECTORY = PROJECT_ROOT / "graphs"
EXPECTED_OUTPUTS = (
    "runtime_comparison.png",
    "sparse_comparison.png",
    "dense_comparison.png",
    "campus_network.png",
)

ALGORITHM_ORDER = ("Array-Based Dijkstra", "Priority Queue Dijkstra")
COLORS = {
    "Array-Based Dijkstra": "#0072B2",
    "Priority Queue Dijkstra": "#D55E00",
}
MARKERS = {"Array-Based Dijkstra": "o", "Priority Queue Dijkstra": "s"}
GRAPH_TYPES = ("sparse", "dense")


def load_benchmark_data(csv_path: Path = CSV_PATH) -> pd.DataFrame:
    """Load measured benchmark rows and check the columns needed for plots."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"Benchmark CSV was not found: {csv_path}")

    benchmark_data = pd.read_csv(csv_path)
    required_columns = {
        "graph_type",
        "vertex_count",
        "edge_count",
        "graph_density",
        "algorithm_name",
        "repetitions",
        "average_runtime_seconds",
    }
    missing_columns = required_columns.difference(benchmark_data.columns)
    if missing_columns:
        missing_text = ", ".join(sorted(missing_columns))
        raise ValueError(f"Benchmark CSV is missing columns: {missing_text}")
    if benchmark_data.empty:
        raise ValueError(f"Benchmark CSV contains no data: {csv_path}")

    expected_algorithms = set(ALGORITHM_ORDER)
    if not expected_algorithms.issubset(set(benchmark_data["algorithm_name"])):
        raise ValueError("Benchmark CSV does not contain both Dijkstra algorithms")
    if not set(GRAPH_TYPES).issubset(set(benchmark_data["graph_type"])):
        raise ValueError("Benchmark CSV must contain sparse and dense graph data")

    # Convert seconds to milliseconds for readable plotting scales.
    benchmark_data = benchmark_data.copy()
    benchmark_data["runtime_milliseconds"] = (
        benchmark_data["average_runtime_seconds"] * 1000.0
    )
    return benchmark_data


def style_runtime_axis(axis: plt.Axes) -> None:
    """Apply consistent units, readable ticks, and light academic grid lines."""
    axis.set_xlabel("Number of vertices")
    axis.set_ylabel("Average runtime (milliseconds, log scale)")
    axis.set_yscale("log")
    axis.grid(True, which="both", linestyle="--", linewidth=0.6, alpha=0.45)
    axis.set_axisbelow(True)
    axis.tick_params(axis="x", labelrotation=45)
    for tick_label in axis.get_xticklabels():
        tick_label.set_horizontalalignment("right")


def plot_density_lines(axis: plt.Axes, data: pd.DataFrame) -> None:
    """Draw one line per algorithm for a single graph-density category."""
    for algorithm_name in ALGORITHM_ORDER:
        algorithm_data = data[
            data["algorithm_name"] == algorithm_name
        ].sort_values("vertex_count")
        axis.plot(
            algorithm_data["vertex_count"],
            algorithm_data["runtime_milliseconds"],
            label=algorithm_name,
            color=COLORS[algorithm_name],
            marker=MARKERS[algorithm_name],
            linewidth=2.0,
            markersize=6,
        )
    style_runtime_axis(axis)


def generate_runtime_comparison(benchmark_data: pd.DataFrame) -> Path:
    """Save the algorithm runtime comparison with separate sparse/dense panels."""
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.4), sharey=True)
    for axis, graph_type in zip(axes, GRAPH_TYPES):
        selected_data = benchmark_data[benchmark_data["graph_type"] == graph_type]
        plot_density_lines(axis, selected_data)
        axis.set_title(f"{graph_type.title()} graphs")
        axis.set_xticks(sorted(selected_data["vertex_count"].unique()))
        axis.legend(frameon=False, loc="best")

    figure.suptitle(
        "Dijkstra Runtime Comparison by Vertex Count",
        fontsize=15,
        fontweight="bold",
    )
    figure.tight_layout(rect=(0, 0, 1, 0.93))
    output_path = OUTPUT_DIRECTORY / "runtime_comparison.png"
    figure.savefig(output_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    return output_path


def generate_density_comparison(
    benchmark_data: pd.DataFrame, graph_type: str
) -> Path:
    """Save a focused runtime chart for sparse or dense benchmark graphs."""
    selected_data = benchmark_data[benchmark_data["graph_type"] == graph_type]
    figure, axis = plt.subplots(figsize=(8.2, 5.5))
    plot_density_lines(axis, selected_data)
    axis.set_title(
        f"Dijkstra Runtime Comparison — {graph_type.title()} Graphs",
        fontsize=14,
        fontweight="bold",
    )
    axis.set_xticks(sorted(selected_data["vertex_count"].unique()))
    axis.legend(frameon=False, loc="best")
    figure.tight_layout()

    output_path = OUTPUT_DIRECTORY / f"{graph_type}_comparison.png"
    figure.savefig(output_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    return output_path


def draw_campus_network(graph: Graph) -> Path:
    """Draw campus stops and actual graph roads with their distance labels."""
    # Positions are schematic, chosen to keep stop names and road labels readable.
    positions = {
        "Main Gate": (0.0, 1.0),
        "Library": (1.0, 3.0),
        "Academic Block": (2.0, 1.0),
        "Hostel": (3.2, 1.0),
        "Cafeteria": (2.0, 3.0),
        "Sports Complex": (4.8, 3.0),
        "Parking Area": (4.8, 0.0),
    }

    figure, axis = plt.subplots(figsize=(11, 6.8))
    drawn_edges: list[tuple[str, str, float]] = []
    stop_order = {stop_name: index for index, stop_name in enumerate(positions)}

    for start, neighbors in graph.adjacency_list.items():
        for end, distance in neighbors:
            # The graph is undirected, so draw each road only once.
            if stop_order[start] < stop_order[end]:
                drawn_edges.append((start, end, distance))

    for edge_index, (start, end, distance) in enumerate(drawn_edges):
        start_x, start_y = positions[start]
        end_x, end_y = positions[end]
        axis.plot(
            [start_x, end_x],
            [start_y, end_y],
            color="#718096",
            linewidth=2.0,
            zorder=1,
            solid_capstyle="round",
        )

        # Offset each distance label slightly from its road for contrast.
        middle_x = (start_x + end_x) / 2
        middle_y = (start_y + end_y) / 2
        delta_x = end_x - start_x
        delta_y = end_y - start_y
        length = (delta_x**2 + delta_y**2) ** 0.5 or 1.0
        side = 1 if edge_index % 2 == 0 else -1
        offset = 0.10 * side
        axis.text(
            middle_x - (delta_y / length) * offset,
            middle_y + (delta_x / length) * offset,
            f"{distance:.1f} km",
            fontsize=8.5,
            color="#27364B",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "alpha": 0.92,
                  "edgecolor": "#CBD5E0", "linewidth": 0.5},
            zorder=3,
        )

    for stop_name, (x_value, y_value) in positions.items():
        axis.text(
            x_value,
            y_value,
            stop_name,
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#17324D",
            bbox={
                "boxstyle": "round,pad=0.42",
                "facecolor": "#DCEBFA",
                "edgecolor": "#245A8D",
                "linewidth": 1.5,
            },
            zorder=5,
        )

    legend_items = [
        Line2D([0], [0], color="#718096", linewidth=2.0, label="Road (distance in km)"),
        Line2D(
            [0], [0], marker="s", color="none", markerfacecolor="#DCEBFA",
            markeredgecolor="#245A8D", markersize=10, label="Campus stop",
        ),
    ]
    axis.legend(
        handles=legend_items,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.08),
        ncol=2,
        frameon=False,
        fontsize=9,
    )

    axis.set_title(
        "Campus Shuttle Road Network",
        fontsize=15,
        fontweight="bold",
        pad=16,
    )
    axis.text(
        0.5,
        1.01,
        "Stops and road distances (kilometers)",
        transform=axis.transAxes,
        ha="center",
        fontsize=10,
        color="#4A5568",
    )
    axis.set_xlim(-0.8, 5.55)
    axis.set_ylim(-0.8, 3.55)
    axis.set_aspect("equal", adjustable="box")
    axis.axis("off")
    figure.tight_layout()

    output_path = OUTPUT_DIRECTORY / "campus_network.png"
    figure.savefig(output_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    return output_path


def generate_all_graphs() -> list[Path]:
    """Read measured results and create all four requested PNG visualizations."""
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    benchmark_data = load_benchmark_data()

    campus_graph = create_sample_campus_graph()
    output_paths = [
        generate_runtime_comparison(benchmark_data),
        generate_density_comparison(benchmark_data, "sparse"),
        generate_density_comparison(benchmark_data, "dense"),
        draw_campus_network(campus_graph),
    ]

    for output_path in output_paths:
        print(f"Generated: {output_path}")
    return output_paths


if __name__ == "__main__":
    generate_all_graphs()
