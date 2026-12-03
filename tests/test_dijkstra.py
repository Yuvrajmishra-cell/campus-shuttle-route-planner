"""Pytest coverage for both Dijkstra implementations."""

from __future__ import annotations

import math

import pytest

from src.dijkstra_array import DijkstraResult, dijkstra_array
from src.dijkstra_heap import dijkstra_heap
from src.graph import Graph, create_sample_campus_graph


def make_graph(
    stop_names: list[str], roads: list[tuple[str, str, float]]
) -> Graph:
    """Build a graph from an explicit list of stops and weighted roads."""
    graph = Graph()
    for stop_name in stop_names:
        graph.add_vertex(stop_name)
    for start, end, distance in roads:
        graph.add_edge(start, end, distance)
    return graph


def assert_both_algorithms(
    graph: Graph,
    source: str,
    destination: str,
    expected_distance: float,
    expected_path: list[str],
    description: str,
) -> tuple[DijkstraResult, DijkstraResult]:
    """Check expected route details and agreement between both algorithms."""
    print(f"Checking: {description}")
    array_result = dijkstra_array(graph, source, destination)
    heap_result = dijkstra_heap(graph, source, destination)

    is_reachable = not math.isinf(expected_distance)
    assert array_result.destination_reachable is is_reachable
    assert heap_result.destination_reachable is is_reachable
    assert array_result.shortest_path == expected_path
    assert heap_result.shortest_path == expected_path

    if is_reachable:
        assert array_result.total_distance == pytest.approx(expected_distance)
        assert heap_result.total_distance == pytest.approx(expected_distance)
    else:
        assert math.isinf(array_result.total_distance)
        assert math.isinf(heap_result.total_distance)

    # Confirm every computed distance, not just the requested destination.
    assert array_result.distances.keys() == heap_result.distances.keys()
    for stop_name in array_result.distances:
        array_distance = array_result.distances[stop_name]
        heap_distance = heap_result.distances[stop_name]
        if math.isinf(array_distance):
            assert math.isinf(heap_distance)
        else:
            assert array_distance == pytest.approx(heap_distance)

    # Strict-shorter updates and insertion-order tie-breaking should agree too.
    assert array_result.parent == heap_result.parent
    return array_result, heap_result


def test_normal_connected_campus_graph() -> None:
    """The sample campus route from Main Gate to Sports Complex is 1.5 km."""
    graph = create_sample_campus_graph()
    source = "Main Gate"
    destination = "Sports Complex"
    # Manual route: Main Gate -> Parking Area -> Sports Complex = 0.4 + 1.1.
    expected_distance = 1.5
    expected_path = ["Main Gate", "Parking Area", "Sports Complex"]
    assert_both_algorithms(
        graph, source, destination, expected_distance, expected_path,
        "connected sample campus network",
    )


def test_direct_edge_is_the_shortest_route() -> None:
    """A direct road beats the longer two-road alternative."""
    graph = make_graph(
        ["A", "B", "C"],
        [("A", "C", 0.8), ("A", "B", 0.2), ("B", "C", 0.9)],
    )
    # Direct A -> C is 0.8 km; A -> B -> C is 1.1 km.
    assert_both_algorithms(
        graph, "A", "C", 0.8, ["A", "C"], "direct shortest route",
    )


def test_shortest_route_uses_multiple_intermediate_stops() -> None:
    """The cheapest route can pass through more than one intermediate stop."""
    graph = make_graph(
        ["Start", "North", "Central", "End"],
        [
            ("Start", "North", 0.5),
            ("North", "Central", 0.75),
            ("Central", "End", 0.25),
            ("Start", "End", 2.2),
        ],
    )
    # 0.5 + 0.75 + 0.25 = 1.5 km.
    assert_both_algorithms(
        graph, "Start", "End", 1.5,
        ["Start", "North", "Central", "End"],
        "route through two intermediate stops",
    )


def test_disconnected_destination_is_unreachable() -> None:
    """A separate component has infinite distance and no reconstructed path."""
    graph = make_graph(["A", "B", "Island"], [("A", "B", 0.6)])
    assert_both_algorithms(
        graph, "A", "Island", float("inf"), [], "disconnected destination",
    )


def test_zero_weight_edge_is_supported() -> None:
    """A zero-length road is valid and can be part of a shortest route."""
    graph = make_graph(
        ["Start", "Zero Road", "End"],
        [("Start", "Zero Road", 0.0), ("Zero Road", "End", 1.25),
         ("Start", "End", 1.5)],
    )
    # 0.0 + 1.25 = 1.25 km, shorter than the direct 1.5 km road.
    assert_both_algorithms(
        graph, "Start", "End", 1.25,
        ["Start", "Zero Road", "End"], "zero-weight road",
    )


def test_multiple_alternative_routes() -> None:
    """The algorithm chooses the cheapest among several route alternatives."""
    graph = make_graph(
        ["S", "A", "B", "T"],
        [("S", "A", 0.4), ("A", "T", 0.6), ("S", "B", 0.2),
         ("B", "T", 1.1), ("S", "T", 1.5)],
    )
    # S -> A -> T = 1.0 km; the other routes are 1.3 and 1.5 km.
    assert_both_algorithms(
        graph, "S", "T", 1.0, ["S", "A", "T"],
        "several alternative routes",
    )


def test_equal_cost_routes_use_consistent_parent_updates() -> None:
    """Equal-cost alternatives keep the first discovered parent in both versions."""
    graph = make_graph(
        ["Source", "First", "Second", "Target"],
        [("Source", "First", 1.0), ("Source", "Second", 1.0),
         ("First", "Target", 1.0), ("Second", "Target", 1.0)],
    )
    # Both routes total 2.0 km; insertion-order tie-breaking visits First first.
    array_result, _ = assert_both_algorithms(
        graph, "Source", "Target", 2.0, ["Source", "First", "Target"],
        "equal-cost alternative routes",
    )
    assert array_result.parent["Target"] == "First"


def test_single_vertex_graph() -> None:
    """A stop is reachable from itself at distance zero."""
    graph = make_graph(["Solo Stop"], [])
    assert_both_algorithms(
        graph, "Solo Stop", "Solo Stop", 0.0, ["Solo Stop"],
        "single-vertex graph",
    )


def test_invalid_source_vertex_is_rejected_by_both_algorithms() -> None:
    """Both functions raise KeyError when the source is absent from the graph."""
    graph = make_graph(["A", "B"], [("A", "B", 1.0)])
    print("Checking: invalid source vertex")
    with pytest.raises(KeyError, match="unknown campus stop") as array_error:
        dijkstra_array(graph, "Missing", "B")
    with pytest.raises(KeyError, match="unknown campus stop") as heap_error:
        dijkstra_heap(graph, "Missing", "B")
    assert str(array_error.value) == str(heap_error.value)


def test_negative_edge_weight_is_rejected() -> None:
    """Graph rejects a negative road; both algorithms still agree afterward."""
    graph = make_graph(["Start", "Goal"], [])
    print("Checking: negative edge weight rejection")
    with pytest.raises(ValueError, match="cannot be negative"):
        graph.add_edge("Start", "Goal", -0.5)

    # The rejected edge was not stored, so Goal remains unreachable from Start.
    assert_both_algorithms(
        graph, "Start", "Goal", float("inf"), [],
        "algorithms after negative road rejection",
    )


@pytest.mark.parametrize(
    "invalid_distance",
    [float("nan"), float("inf"), float("-inf")],
    ids=["nan", "positive-infinity", "negative-infinity"],
)
def test_non_finite_edge_weights_are_rejected(invalid_distance: float) -> None:
    """NaN and either infinity cannot enter the adjacency list."""
    graph = make_graph(["Start", "Goal"], [])
    print(f"Checking: non-finite road weight {invalid_distance}")
    with pytest.raises(ValueError, match="must be finite"):
        graph.add_edge("Start", "Goal", invalid_distance)
    assert graph.get_neighbors("Start") == []
    assert graph.get_neighbors("Goal") == []


@pytest.mark.parametrize(
    "invalid_distance", [True, "1.25"], ids=["boolean", "numeric-string"]
)
def test_non_numeric_edge_weights_are_rejected(invalid_distance: object) -> None:
    """Boolean and string values are not silently treated as road lengths."""
    graph = make_graph(["Start", "Goal"], [])
    print(f"Checking: invalid road weight type {type(invalid_distance).__name__}")
    with pytest.raises(TypeError, match="must be a number"):
        graph.add_edge("Start", "Goal", invalid_distance)  # type: ignore[arg-type]
    assert graph.get_neighbors("Start") == []


def test_duplicate_edges_update_and_directed_edges_keep_direction() -> None:
    """Duplicate undirected roads update one float edge; directed roads stay one-way."""
    graph = Graph(directed=False)
    graph.add_vertex("A")
    graph.add_vertex("B")
    graph.add_edge("A", "B", 0.125)
    graph.add_edge("A", "B", 0.25)
    assert graph.get_neighbors("A") == [("B", 0.25)]
    assert graph.get_neighbors("B") == [("A", 0.25)]
    assert isinstance(graph.get_neighbors("A")[0][1], float)
    assert_both_algorithms(
        graph, "A", "B", 0.25, ["A", "B"], "updated duplicate road",
    )

    directed_graph = Graph(directed=True)
    directed_graph.add_vertex("A")
    directed_graph.add_vertex("B")
    directed_graph.add_edge("A", "B", 1)
    assert directed_graph.get_neighbors("A") == [("B", 1.0)]
    assert directed_graph.get_neighbors("B") == []
    assert_both_algorithms(
        directed_graph, "B", "A", float("inf"), [], "one-way directed road",
    )


def test_graph_containing_cycles() -> None:
    """Cycles do not cause repeated visits to corrupt the shortest route."""
    graph = make_graph(
        ["S", "A", "B", "T"],
        [("S", "A", 1.0), ("A", "B", 0.4), ("B", "S", 0.2),
         ("B", "T", 0.8), ("A", "T", 3.0)],
    )
    # S -> B -> T = 0.2 + 0.8 = 1.0 km.
    assert_both_algorithms(
        graph, "S", "T", 1.0, ["S", "B", "T"], "cyclic graph",
    )


def test_larger_graph_with_many_vertices_and_edges() -> None:
    """A larger network finds the 7 km route through five roads."""
    graph = make_graph(
        ["S", "A", "B", "C", "D", "E", "T", "X", "Y"],
        [
            ("S", "A", 1.0), ("S", "B", 4.0), ("A", "C", 2.0),
            ("A", "D", 5.0), ("B", "D", 1.0), ("C", "D", 1.0),
            ("C", "E", 3.0), ("D", "E", 1.0), ("E", "T", 2.0),
            ("D", "T", 8.0), ("B", "C", 2.0), ("X", "Y", 0.5),
        ],
    )
    # S -> A -> C -> D -> E -> T = 1 + 2 + 1 + 1 + 2 = 7 km.
    assert_both_algorithms(
        graph, "S", "T", 7.0, ["S", "A", "C", "D", "E", "T"],
        "larger multi-vertex graph",
    )


def test_invalid_destination_vertex_is_rejected_by_both_algorithms() -> None:
    """Both functions raise KeyError when the destination is missing."""
    graph = make_graph(["A", "B"], [("A", "B", 1.0)])
    print("Checking: invalid destination vertex")
    with pytest.raises(KeyError, match="unknown campus stop") as array_error:
        dijkstra_array(graph, "A", "Missing")
    with pytest.raises(KeyError, match="unknown campus stop") as heap_error:
        dijkstra_heap(graph, "A", "Missing")
    assert str(array_error.value) == str(heap_error.value)
