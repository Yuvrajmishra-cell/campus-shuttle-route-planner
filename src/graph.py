"""Adjacency-list graph model for campus stops and road distances."""

from __future__ import annotations

import math
from typing import TypeAlias


Neighbor: TypeAlias = tuple[str, float]


class Graph:
    """Store campus stops and weighted roads using an adjacency list.

    Each dictionary key is a stop, and its list contains neighboring stops
    together with the road distance in kilometers. Set ``directed`` to
    ``True`` when roads should lead in only one direction.
    """

    def __init__(self, directed: bool = False) -> None:
        if not isinstance(directed, bool):
            raise TypeError("directed must be a boolean value")

        self.directed = directed
        self.adjacency_list: dict[str, list[Neighbor]] = {}

    def add_vertex(self, stop_name: str) -> None:
        """Add a campus stop; adding an existing stop has no effect."""
        self._validate_stop_name(stop_name)
        self.adjacency_list.setdefault(stop_name, [])

    def add_stop(self, stop_name: str) -> None:
        """Add a campus stop using campus-specific naming."""
        self.add_vertex(stop_name)

    def add_edge(self, start: str, end: str, distance: float) -> None:
        """Add or update a road with a finite, non-negative distance.

        Both stops must already exist. In an undirected graph, the road is
        stored in both stops' neighbor lists. Adding the same road again
        updates its distance instead of creating a duplicate entry.
        """
        self._validate_existing_stop(start)
        self._validate_existing_stop(end)
        normalized_distance = self._validate_distance(distance)

        # Updating in place keeps only one entry for each neighboring stop.
        self._set_neighbor_distance(start, end, normalized_distance)
        if not self.directed and start != end:
            self._set_neighbor_distance(end, start, normalized_distance)

    def get_neighbors(self, stop_name: str) -> list[Neighbor]:
        """Return a copy of a stop's neighbors and their distances."""
        self._validate_existing_stop(stop_name)
        return self.adjacency_list[stop_name].copy()

    def display(self) -> None:
        """Print each stop and its neighboring stops in insertion order."""
        print(self)

    def __str__(self) -> str:
        """Create a readable, one-line-per-stop graph description."""
        lines: list[str] = []
        for stop_name, neighbors in self.adjacency_list.items():
            if neighbors:
                roads = ", ".join(
                    f"{neighbor} ({distance:g} km)"
                    for neighbor, distance in neighbors
                )
            else:
                roads = "no connected stops"
            lines.append(f"{stop_name}: {roads}")
        return "\n".join(lines)

    @staticmethod
    def _validate_stop_name(stop_name: str) -> None:
        """Reject stop names that cannot be used as graph keys."""
        if not isinstance(stop_name, str):
            raise TypeError("stop name must be a string")
        if not stop_name.strip():
            raise ValueError("stop name cannot be empty or whitespace only")

    def _validate_existing_stop(self, stop_name: str) -> None:
        """Validate a name before looking it up in the adjacency list."""
        self._validate_stop_name(stop_name)
        if stop_name not in self.adjacency_list:
            raise KeyError(f"unknown campus stop: {stop_name!r}")

    @staticmethod
    def _validate_distance(distance: float) -> float:
        """Convert a numeric distance to float and enforce valid road lengths."""
        if isinstance(distance, bool) or not isinstance(distance, (int, float)):
            raise TypeError("road distance must be a number")

        try:
            distance_as_float = float(distance)
        except OverflowError as error:
            raise ValueError("road distance must be finite") from error

        if not math.isfinite(distance_as_float):
            raise ValueError("road distance must be finite")
        if distance_as_float < 0:
            raise ValueError("road distance cannot be negative")
        return distance_as_float

    def _set_neighbor_distance(
        self, start: str, end: str, distance: float
    ) -> None:
        """Add a neighbor, or replace its current distance if already present."""
        neighbors = self.adjacency_list[start]
        for index, (neighbor_name, _) in enumerate(neighbors):
            if neighbor_name == end:
                neighbors[index] = (end, distance)
                return
        neighbors.append((end, distance))


def create_sample_campus_graph() -> Graph:
    """Build the seven-stop sample campus network with undirected roads."""
    campus_graph = Graph(directed=False)

    campus_stops = [
        "Main Gate",
        "Library",
        "Academic Block",
        "Hostel",
        "Cafeteria",
        "Sports Complex",
        "Parking Area",
    ]
    for stop_name in campus_stops:
        campus_graph.add_vertex(stop_name)

    # Distances are illustrative road lengths in kilometers.
    campus_roads: list[tuple[str, str, float]] = [
        ("Main Gate", "Library", 0.6),
        ("Main Gate", "Academic Block", 0.8),
        ("Main Gate", "Parking Area", 0.4),
        ("Library", "Academic Block", 0.3),
        ("Library", "Cafeteria", 0.5),
        ("Academic Block", "Hostel", 1.0),
        ("Hostel", "Cafeteria", 0.4),
        ("Hostel", "Sports Complex", 0.9),
        ("Cafeteria", "Sports Complex", 0.7),
        ("Parking Area", "Sports Complex", 1.1),
    ]
    for start, end, distance in campus_roads:
        campus_graph.add_edge(start, end, distance)

    return campus_graph
