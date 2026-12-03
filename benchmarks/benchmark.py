"""Reproducible runtime comparison for the two Dijkstra implementations.

Graphs are generated before timing and shared by both implementations. The
script checks every source-to-vertex distance before recording benchmark runs.
Run from the project root with ``python -m benchmarks.benchmark``.

Measured times vary with processor, Python version, operating-system load, and
other background work. Treat results as measurements from the current machine,
not as universal performance guarantees.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import time
from pathlib import Path
from typing import Callable

from src.dijkstra_array import DijkstraResult, dijkstra_array
from src.dijkstra_heap import dijkstra_heap
from src.graph import Graph


VERTEX_COUNTS = (50, 100, 250, 500, 1000)
DENSITIES = ("sparse", "dense")
DEFAULT_SEED = 30
DEFAULT_REPETITIONS = 3
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "results" / "benchmark_results.csv"
CSV_FIELDS = (
    "graph_type",
    "vertex_count",
    "edge_count",
    "graph_density",
    "algorithm_name",
    "repetitions",
    "average_runtime_seconds",
    "random_seed",
)

Algorithm = Callable[[Graph, str, str], DijkstraResult]


def generate_connected_graph(
    vertex_count: int, graph_type: str, rng: random.Random
) -> Graph:
    """Generate one connected, undirected graph with reproducible weights.

    Sparse graphs target about three edges per vertex. Dense graphs include
    about 20 percent of all possible roads. A random spanning tree is added
    first so every generated graph is connected.
    """
    if vertex_count < 2:
        raise ValueError("vertex_count must be at least 2")
    if graph_type not in DENSITIES:
        raise ValueError("graph_type must be 'sparse' or 'dense'")

    possible_edge_count = vertex_count * (vertex_count - 1) // 2
    edges: list[tuple[int, int]] = []
    edge_set: set[tuple[int, int]] = set()

    # Connecting each new vertex to an earlier one creates a spanning tree.
    for vertex in range(1, vertex_count):
        parent = rng.randrange(vertex)
        edge = (parent, vertex)
        edges.append(edge)
        edge_set.add(edge)

    if graph_type == "sparse":
        # A connected graph with about 3V edges has average degree near 6.
        target_edge_count = 3 * vertex_count
        remaining_pairs = possible_edge_count - len(edges)
        extra_edge_probability = (
            min(
                1.0,
                max(0, target_edge_count - len(edges)) / remaining_pairs,
            )
            if remaining_pairs
            else 0.0
        )
    else:
        extra_edge_probability = 0.20

    for first_vertex in range(vertex_count):
        for second_vertex in range(first_vertex + 1, vertex_count):
            edge = (first_vertex, second_vertex)
            if edge not in edge_set and rng.random() < extra_edge_probability:
                edges.append(edge)
                edge_set.add(edge)

    graph = Graph(directed=False)
    stop_names = [f"Stop {number}" for number in range(vertex_count)]
    for stop_name in stop_names:
        graph.add_vertex(stop_name)

    # Use finite positive floating-point road lengths in kilometers.
    for first_vertex, second_vertex in edges:
        distance = rng.uniform(0.1, 10.0)
        graph.add_edge(
            stop_names[first_vertex], stop_names[second_vertex], distance
        )

    return graph


def graph_density(graph: Graph) -> float:
    """Return undirected graph density: E divided by all possible edges."""
    vertex_count = len(graph.adjacency_list)
    possible_edge_count = vertex_count * (vertex_count - 1) // 2
    edge_count = sum(
        len(neighbors) for neighbors in graph.adjacency_list.values()
    ) // 2
    return edge_count / possible_edge_count if possible_edge_count else 0.0


def assert_equivalent_distances(
    expected: DijkstraResult, actual: DijkstraResult, algorithm_name: str
) -> None:
    """Raise an error if the algorithms disagree on any vertex distance."""
    if expected.distances.keys() != actual.distances.keys():
        raise AssertionError(f"{algorithm_name} returned different graph vertices")

    for stop_name, expected_distance in expected.distances.items():
        actual_distance = actual.distances[stop_name]
        if math.isinf(expected_distance) or math.isinf(actual_distance):
            if expected_distance != actual_distance:
                raise AssertionError(
                    f"{algorithm_name} disagrees at {stop_name}: "
                    f"{actual_distance} != {expected_distance}"
                )
        elif not math.isclose(
            expected_distance,
            actual_distance,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ):
            raise AssertionError(
                f"{algorithm_name} disagrees at {stop_name}: "
                f"{actual_distance} != {expected_distance}"
            )


def measure_algorithm(
    algorithm: Algorithm,
    graph: Graph,
    source: str,
    destination: str,
    reference: DijkstraResult,
    algorithm_name: str,
    repetitions: int,
) -> float:
    """Return mean runtime; graph generation and result checking are untimed."""
    elapsed_times: list[float] = []

    for _ in range(repetitions):
        start_time = time.perf_counter()
        result = algorithm(graph, source, destination)
        elapsed_times.append(time.perf_counter() - start_time)

        # Confirm each timed run as well, after stopping the timer.
        assert_equivalent_distances(reference, result, algorithm_name)

    return sum(elapsed_times) / repetitions


def run_benchmarks(
    repetitions: int = DEFAULT_REPETITIONS,
    seed: int = DEFAULT_SEED,
    output_path: Path = DEFAULT_OUTPUT,
) -> list[dict[str, str | int | float]]:
    """Run sparse and dense experiments, save CSV rows, and return the rows."""
    if repetitions < 1:
        raise ValueError("repetitions must be at least 1")

    algorithms: tuple[tuple[str, Algorithm], ...] = (
        ("Array-Based Dijkstra", dijkstra_array),
        ("Priority Queue Dijkstra", dijkstra_heap),
    )
    result_rows: list[dict[str, str | int | float]] = []

    for graph_type_index, graph_type in enumerate(DENSITIES):
        for vertex_count in VERTEX_COUNTS:
            # A separate deterministic random stream makes each graph repeatable.
            graph_seed = seed + graph_type_index * 1_000_003 + vertex_count
            rng = random.Random(graph_seed)
            graph = generate_connected_graph(vertex_count, graph_type, rng)
            source = "Stop 0"
            destination = f"Stop {vertex_count - 1}"

            # Correctness checks happen before any timings are recorded.
            reference = dijkstra_array(graph, source, destination)
            heap_check = dijkstra_heap(graph, source, destination)
            assert_equivalent_distances(
                reference, heap_check, "Priority Queue Dijkstra"
            )

            edge_count = sum(
                len(neighbors) for neighbors in graph.adjacency_list.values()
            ) // 2
            density = graph_density(graph)

            # Alternate which algorithm goes first on each graph and repetition.
            timings: dict[str, list[float]] = {
                algorithm_name: [] for algorithm_name, _ in algorithms
            }
            for repetition_index in range(repetitions):
                ordered_algorithms = (
                    algorithms
                    if repetition_index % 2 == 0
                    else tuple(reversed(algorithms))
                )
                for algorithm_name, algorithm in ordered_algorithms:
                    average_sample = measure_algorithm(
                        algorithm,
                        graph,
                        source,
                        destination,
                        reference,
                        algorithm_name,
                        repetitions=1,
                    )
                    timings[algorithm_name].append(average_sample)

            for algorithm_name, _ in algorithms:
                average_runtime = sum(timings[algorithm_name]) / repetitions
                result_rows.append(
                    {
                        "graph_type": graph_type,
                        "vertex_count": vertex_count,
                        "edge_count": edge_count,
                        "graph_density": density,
                        "algorithm_name": algorithm_name,
                        "repetitions": repetitions,
                        "average_runtime_seconds": average_runtime,
                        "random_seed": graph_seed,
                    }
                )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(result_rows)

    print_summary(result_rows, output_path)
    return result_rows


def print_summary(
    result_rows: list[dict[str, str | int | float]], output_path: Path
) -> None:
    """Print readable measured times grouped by graph type and size."""
    print(
        f"\n{'Type':<8} {'Vertices':>8} {'Edges':>8} {'Density':>9} "
        f"{'Array (s)':>13} {'Heap (s)':>13} {'Reps':>6}"
    )
    print("-" * 82)

    for graph_type in DENSITIES:
        for vertex_count in VERTEX_COUNTS:
            rows = [
                row for row in result_rows
                if row["graph_type"] == graph_type
                and row["vertex_count"] == vertex_count
            ]
            array_row = next(
                row for row in rows
                if row["algorithm_name"] == "Array-Based Dijkstra"
            )
            heap_row = next(
                row for row in rows
                if row["algorithm_name"] == "Priority Queue Dijkstra"
            )
            print(
                f"{graph_type:<8} {vertex_count:>8} "
                f"{int(array_row['edge_count']):>8} "
                f"{float(array_row['graph_density']):>9.4f} "
                f"{float(array_row['average_runtime_seconds']):>13.6f} "
                f"{float(heap_row['average_runtime_seconds']):>13.6f} "
                f"{int(array_row['repetitions']):>6}"
            )

    print(f"\nCSV saved to: {output_path}")
    print(
        "Timings exclude graph generation and result comparison. Results vary "
        "with hardware, Python version, and system load."
    )


def parse_arguments() -> argparse.Namespace:
    """Read optional benchmark settings from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repetitions",
        type=int,
        default=DEFAULT_REPETITIONS,
        help=f"timed runs per algorithm and graph (default: {DEFAULT_REPETITIONS})",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help=f"base random seed (default: {DEFAULT_SEED})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"CSV output path (default: {DEFAULT_OUTPUT})",
    )
    return parser.parse_args()


def main() -> None:
    """Run the benchmark using command-line or default settings."""
    arguments = parse_arguments()
    run_benchmarks(
        repetitions=arguments.repetitions,
        seed=arguments.seed,
        output_path=arguments.output,
    )


if __name__ == "__main__":
    main()
