"""Dijkstra's shortest-path algorithm using ``heapq`` as a min-heap.

``heapq`` keeps the smallest priority at the top, so the next stop with the
lowest tentative distance can be removed efficiently. Improved distances are
added as new entries; older entries become stale and are ignored when popped.
For this simple graph representation the running time is
O((V + E) log V). The distance and parent dictionaries use O(V) space, while
the heap and graph can use O(E) and O(V + E) space respectively; total space,
including the graph, is O(V + E).
"""

from __future__ import annotations

import heapq

from src.dijkstra_array import DijkstraResult
from src.graph import Graph


def dijkstra_heap(
    graph: Graph, source: str, destination: str
) -> DijkstraResult:
    """Find shortest paths with a min-heap and report the requested route.

    The heap stores ``(distance, stop_order, stop_name)``. ``stop_order``
    preserves the graph's insertion order when distances tie, matching the
    array-based version's repeated-minimum selection and parent choices.
    Unknown source or destination names raise a clear ``KeyError``.
    """
    # Validate both names before using them to look up graph data.
    graph.get_neighbors(source)
    graph.get_neighbors(destination)

    distances: dict[str, float] = {
        stop_name: float("inf") for stop_name in graph.adjacency_list
    }
    parent: dict[str, str | None] = {
        stop_name: None for stop_name in graph.adjacency_list
    }

    # The order number gives deterministic tie-breaking like the array version.
    stop_order = {
        stop_name: index
        for index, stop_name in enumerate(graph.adjacency_list)
    }
    distances[source] = 0.0
    min_heap: list[tuple[float, int, str]] = [
        (0.0, stop_order[source], source)
    ]

    while min_heap:
        current_distance, _, current_stop = heapq.heappop(min_heap)

        # A better route may have been found after this older entry was queued.
        if current_distance > distances[current_stop]:
            continue

        # Relax each outgoing road; equal-distance alternatives do not replace
        # the parent, matching the array implementation's strict comparison.
        for neighbor, road_distance in graph.get_neighbors(current_stop):
            new_distance = current_distance + road_distance
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                parent[neighbor] = current_stop
                heapq.heappush(
                    min_heap,
                    (new_distance, stop_order[neighbor], neighbor),
                )

    destination_reachable = distances[destination] != float("inf")
    shortest_path: list[str] = []

    if destination_reachable:
        # Follow parent pointers backward and reverse to get source-to-target order.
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
