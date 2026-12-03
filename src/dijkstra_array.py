"""Dijkstra's shortest-path algorithm with repeated minimum selection.

The next stop is selected by scanning every unvisited stop. Each selection
takes O(V), so selecting up to V stops takes O(V^2). Relaxing all adjacency
lists takes O(E), giving O(V^2 + E), commonly simplified to O(V^2).
The distance, parent, visited, and reconstructed-path data use O(V)
auxiliary space. This implementation does not use a priority queue.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.graph import Graph


@dataclass
class DijkstraResult:
    """Shortest-path details for one source and requested destination."""

    distances: dict[str, float]
    parent: dict[str, str | None]
    shortest_path: list[str]
    destination_reachable: bool
    total_distance: float


def dijkstra_array(
    graph: Graph, source: str, destination: str
) -> DijkstraResult:
    """Find shortest paths from ``source`` and report the route to destination.

    ``Graph.get_neighbors`` validates both stop names before the algorithm
    accesses graph data, so an unknown source or destination raises a clear
    ``KeyError``.
    """
    # Validate names before using them as keys in the adjacency list.
    graph.get_neighbors(source)
    graph.get_neighbors(destination)

    # Every stop starts at infinity until a route from the source is found.
    distances: dict[str, float] = {
        stop_name: float("inf") for stop_name in graph.adjacency_list
    }
    parent: dict[str, str | None] = {
        stop_name: None for stop_name in graph.adjacency_list
    }
    visited: set[str] = set()
    distances[source] = 0.0

    while True:
        # A linear scan finds the unvisited stop with the smallest distance.
        selected_stop: str | None = None
        smallest_distance = float("inf")
        for stop_name, tentative_distance in distances.items():
            if stop_name not in visited and tentative_distance < smallest_distance:
                selected_stop = stop_name
                smallest_distance = tentative_distance

        # If the smallest remaining distance is infinity, no unvisited stop
        # can be reached from the source.
        if selected_stop is None:
            break

        visited.add(selected_stop)

        # Relax each outgoing road: keep a route only when it is strictly shorter.
        for neighbor, road_distance in graph.get_neighbors(selected_stop):
            if neighbor in visited:
                continue

            new_distance = distances[selected_stop] + road_distance
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                parent[neighbor] = selected_stop

    destination_reachable = distances[destination] != float("inf")
    shortest_path: list[str] = []

    if destination_reachable:
        # Walk backward from destination, then reverse to get source-to-target order.
        current_stop: str | None = destination
        while current_stop is not None:
            shortest_path.append(current_stop)
            current_stop = parent[current_stop]
        shortest_path.reverse()

    return DijkstraResult(
        distances=distances,
        parent=parent,
        shortest_path=shortest_path,
        destination_reachable=destination_reachable,
        total_distance=distances[destination],
    )
