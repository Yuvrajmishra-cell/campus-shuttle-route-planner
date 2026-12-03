"""Menu-driven console application for the campus shuttle route planner."""

from __future__ import annotations

import math

from src.dijkstra_array import DijkstraResult, dijkstra_array
from src.dijkstra_heap import dijkstra_heap
from src.graph import Graph, create_sample_campus_graph


def display_stops(stop_names: list[str]) -> None:
    """Print all campus stops with the numbers used by the menu prompts."""
    print("\nCampus stops:")
    for stop_number, stop_name in enumerate(stop_names, start=1):
        print(f"  {stop_number}. {stop_name}")


def select_stop(stop_names: list[str], prompt: str) -> str | None:
    """Ask for a stop number or name, retrying until a valid stop is entered."""
    names_by_lowercase = {stop_name.casefold(): stop_name for stop_name in stop_names}

    while True:
        try:
            selection = input(
                f"Select {prompt} by number or name: "
            ).strip()
        except EOFError:
            return None

        if selection.isdigit():
            stop_index = int(selection) - 1
            if 0 <= stop_index < len(stop_names):
                return stop_names[stop_index]
        else:
            selected_name = names_by_lowercase.get(selection.casefold())
            if selected_name is not None:
                return selected_name

        print("Invalid stop selection. Enter a listed number or campus stop name.")


def select_journey(stop_names: list[str]) -> tuple[str, str] | None:
    """Collect a source and destination, or return None if input has ended."""
    display_stops(stop_names)
    source = select_stop(stop_names, "source")
    if source is None:
        return None

    destination = select_stop(stop_names, "destination")
    if destination is None:
        return None

    return source, destination


def display_route(result: DijkstraResult, algorithm_name: str) -> None:
    """Print one algorithm's route, distance, or unreachable message."""
    print(f"\n{algorithm_name}")
    if not result.destination_reachable:
        print("  No route exists: the destination is unreachable.")
        return

    print(f"  Shortest route: {' -> '.join(result.shortest_path)}")
    print(f"  Total distance: {result.total_distance:.2f} km")


def display_comparison(
    graph: Graph, source: str, destination: str
) -> None:
    """Run and display both implementations for the same journey."""
    array_result = dijkstra_array(graph, source, destination)
    heap_result = dijkstra_heap(graph, source, destination)

    print(f"\nJourney: {source} -> {destination}")
    display_route(array_result, "Array-Based Dijkstra")
    display_route(heap_result, "Priority Queue Dijkstra")

    distances_match = math.isclose(
        array_result.total_distance,
        heap_result.total_distance,
        rel_tol=1e-9,
        abs_tol=1e-12,
    )
    print(f"\nShortest distances match: {'Yes' if distances_match else 'No'}")


def display_menu() -> None:
    """Print the main menu options."""
    print("\n=== Campus Shuttle Route Planner ===")
    print("1. Display all campus stops")
    print("2. Display the campus road network")
    print("3. Find shortest route using Array-Based Dijkstra")
    print("4. Find shortest route using Priority Queue Dijkstra")
    print("5. Compare both algorithms for a selected journey")
    print("6. Exit")


def main() -> None:
    """Run the menu until the user chooses Exit or closes input."""
    campus_graph = create_sample_campus_graph()
    stop_names = list(campus_graph.adjacency_list)

    while True:
        display_menu()
        try:
            menu_selection = input("Enter your choice (1-6): ").strip()
        except EOFError:
            print("\nInput ended. Goodbye.")
            return

        if menu_selection == "1":
            display_stops(stop_names)
        elif menu_selection == "2":
            print("\nCampus road network (distances in kilometers):")
            campus_graph.display()
        elif menu_selection in {"3", "4", "5"}:
            journey = select_journey(stop_names)
            if journey is None:
                print("\nInput ended. Goodbye.")
                return

            source, destination = journey
            if menu_selection == "3":
                result = dijkstra_array(campus_graph, source, destination)
                print(f"\nJourney: {source} -> {destination}")
                display_route(result, "Array-Based Dijkstra")
            elif menu_selection == "4":
                result = dijkstra_heap(campus_graph, source, destination)
                print(f"\nJourney: {source} -> {destination}")
                display_route(result, "Priority Queue Dijkstra")
            else:
                display_comparison(campus_graph, source, destination)
        elif menu_selection == "6":
            print("Goodbye. Safe travels across campus!")
            return
        else:
            print("Invalid menu selection. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
