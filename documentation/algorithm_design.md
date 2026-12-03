# Algorithm Design: Campus Shuttle Route Planner

## 1. Introduction

The Campus Shuttle Route Planner models campus stops and the roads between
them as a weighted graph. It uses Dijkstra's algorithm to find a route with the
smallest total road distance from a chosen source stop to a destination stop.

The project includes two implementations of the same algorithm:

1. **Array-Based Dijkstra**, which repeatedly scans all stops to find the
   unvisited stop with the smallest tentative distance.
2. **Priority Queue Dijkstra**, which uses Python's `heapq` min-heap to select
   the next stop.

Both implementations use the same `Graph` class, accept the same graph and
source/destination inputs, and return the same result fields.

## 2. Problem Definition

Let a campus road network be a weighted graph

\[
G = (V, E),
\]

where \(V\) is the set of campus stops and \(E\) is the set of roads. Each
road has a non-negative distance \(w(u,v)\), measured in kilometers. Given a
source stop \(s\) and a destination stop \(t\), the task is to find a path
from \(s\) to \(t\) whose summed road distances are minimum.

If no path connects the two stops, the destination is reported as unreachable.
The algorithm also computes the shortest distance from the source to every
reachable stop, not only to the selected destination.

## 3. Project Objectives

- Represent campus stops and road distances in a clear graph structure.
- Find shortest routes with two versions of Dijkstra's algorithm.
- Reconstruct a route from parent pointers.
- Report unreachable destinations and reject invalid stop selections.
- Compare the two implementations on the same inputs.

## 4. Assumptions

- Each vertex represents one uniquely named campus stop.
- Each edge represents a road and has a finite, non-negative distance in
  kilometers.
- The sample campus graph is undirected: a road can be traveled in both
  directions. The `Graph` class can also represent directed graphs.
- All stops used by an edge, source, or destination must already exist in the
  graph.
- Road distances are fixed while a shortest-route calculation is running.
- The graph is stored in memory as an adjacency list.

## 5. Graph Representation: Adjacency Lists

The `Graph` class stores the network in a Python dictionary of lists:

```text
adjacency_list[stop] = [(neighbor, distance), ...]
```

For example, part of the sample network is represented as:

```text
Main Gate: [(Library, 0.6), (Academic Block, 0.8), (Parking Area, 0.4)]
Library:   [(Main Gate, 0.6), (Academic Block, 0.3), (Cafeteria, 0.5)]
```

The sample graph is undirected by default, so each road is stored in both
stops' neighbor lists. A directed graph stores only the specified direction.
Adding the same road again updates its distance rather than adding a duplicate.

For \(V\) vertices and \(E\) roads, the adjacency list uses \(O(V+E)\) space.
For an undirected graph, each road appears in two neighbor lists; this changes
the storage by a constant factor, not the asymptotic bound.

## 6. Array-Based Dijkstra

The array-based implementation keeps a distance dictionary, a parent
dictionary, and a set of visited stops. It initializes every distance to
`float("inf")` and sets the source distance to `0.0`.

On each iteration, it scans the distance dictionary to select the unvisited
stop with the smallest tentative distance. If no finite-distance stop remains,
the scan stops; any remaining vertices are unreachable from the source. After
selecting a stop, the algorithm examines its outgoing roads and relaxes each
edge: if the route through the selected stop is strictly shorter, it updates
the neighbor's distance and parent.

The implementation uses strict comparison (`<`). An equal-length alternative
does not replace an existing parent. Dictionary insertion order determines
which stop is selected first when tentative distances tie.

## 7. Priority Queue Dijkstra

The priority-queue implementation uses Python's `heapq`, a binary min-heap.
The smallest tuple is removed first, so the stop with the smallest tentative
distance is available at the top of the heap. A push or pop takes
\(O(\log H)\), where \(H\) is the current heap size.

When a shorter route to a stop is found, the implementation updates its
distance and parent and pushes a new heap entry. It does not remove the older
entry for that stop. Such an older entry is **stale**: when it is later popped,
its distance is greater than the current best distance, so it is skipped.

The heap entries have the form `(distance, stop_order, stop_name)`. The
`stop_order` value preserves the graph's insertion order when distances tie,
which makes the heap implementation's equal-cost parent choices consistent
with the array-based implementation. It also uses strict-shorter updates.

The heap version continues until the heap is empty. It does not stop as soon
as the requested destination is popped, because the returned distance
dictionary is intended to contain shortest distances for every reachable stop.

## 8. Pseudocode

### Array-Based Dijkstra

```text
ARRAY-DIJKSTRA(graph, source, destination)
    for each stop v in graph:
        distance[v] = infinity
        parent[v] = None
    distance[source] = 0
    visited = empty set

    repeat:
        selected = None
        smallest = infinity
        for each stop v in graph order:
            if v is not visited and distance[v] < smallest:
                selected = v
                smallest = distance[v]

        if selected is None:
            stop

        add selected to visited
        for each (neighbor, road_distance) of selected:
            if neighbor is not visited:
                candidate = distance[selected] + road_distance
                if candidate < distance[neighbor]:
                    distance[neighbor] = candidate
                    parent[neighbor] = selected

    reconstruct destination path by following parent pointers backward
    return distances, parents, path, reachability, destination distance
```

### Priority Queue Dijkstra

```text
HEAP-DIJKSTRA(graph, source, destination)
    for each stop v in graph:
        distance[v] = infinity
        parent[v] = None
    distance[source] = 0
    min_heap = [(0, insertion_order[source], source)]

    while min_heap is not empty:
        (current_distance, order, current) = pop minimum from min_heap
        if current_distance > distance[current]:
            continue                         // stale entry

        for each (neighbor, road_distance) of current:
            candidate = current_distance + road_distance
            if candidate < distance[neighbor]:
                distance[neighbor] = candidate
                parent[neighbor] = current
                push (candidate, insertion_order[neighbor], neighbor)

    reconstruct destination path by following parent pointers backward
    return distances, parents, path, reachability, destination distance
```

## 9. Step-by-Step Campus Example

Find a route from **Main Gate** to **Sports Complex**. Relevant road lengths
include:

- Main Gate–Library: 0.6 km
- Main Gate–Academic Block: 0.8 km
- Main Gate–Parking Area: 0.4 km
- Library–Academic Block: 0.3 km
- Library–Cafeteria: 0.5 km
- Academic Block–Hostel: 1.0 km
- Hostel–Cafeteria: 0.4 km
- Hostel–Sports Complex: 0.9 km
- Cafeteria–Sports Complex: 0.7 km
- Parking Area–Sports Complex: 1.1 km

The table shows the important updates made by both implementations. Any stop
not yet reached has distance infinity (`∞`). Parent values are shown when they
are first set or changed.

| Step | Selected stop | Distance at selection | Important updates |
|---:|---|---:|---|
| Start | — | — | Main Gate = 0; all other stops = ∞ |
| 1 | Main Gate | 0.0 | Library = 0.6; Academic Block = 0.8; Parking Area = 0.4 |
| 2 | Parking Area | 0.4 | Sports Complex = 1.5 via Parking Area |
| 3 | Library | 0.6 | Cafeteria = 1.1 via Library; Academic remains 0.8 |
| 4 | Academic Block | 0.8 | Hostel = 1.8 via Academic Block |
| 5 | Cafeteria | 1.1 | Hostel improves to 1.5 via Cafeteria; Sports candidate 1.8 is longer |
| 6 | Hostel | 1.5 | Sports candidate 2.4 is longer than 1.5 |
| 7 | Sports Complex | 1.5 | Destination has its minimum distance |

The shortest route is:

```text
Main Gate -> Parking Area -> Sports Complex
```

Its total length is \(0.4 + 1.1 = 1.5\) km. For comparison, the route through
Library and Cafeteria has length \(0.6 + 0.5 + 0.7 = 1.8\) km. The final
distance dictionary is:

| Stop | Shortest distance from Main Gate |
|---|---:|
| Main Gate | 0.0 km |
| Library | 0.6 km |
| Academic Block | 0.8 km |
| Hostel | 1.5 km |
| Cafeteria | 1.1 km |
| Sports Complex | 1.5 km |
| Parking Area | 0.4 km |

## 10. Correctness Reasoning

### Initialization

Before processing roads, every stop has tentative distance infinity and no
parent. The source is assigned distance zero because the path from the source
to itself has length zero. Therefore, all distances begin as valid upper
bounds: the source distance is exact, while other stops are not yet known to
be reachable.

### Greedy Vertex Selection

At each step, the array version chooses the unvisited stop with the smallest
finite tentative distance. The heap version removes the smallest-distance
entry; stale entries are skipped until the entry matches the current best
distance. Both approaches therefore process the next available stop with the
smallest tentative distance.

### Edge Relaxation

For an edge from selected stop \(u\) to neighbor \(v\) with distance
\(w(u,v)\), the candidate route length is

\[
\operatorname{distance}[u] + w(u,v).
\]

If this value is strictly smaller than the current value for \(v\), the
algorithm records the new distance and sets `parent[v] = u`. Repeating this
step ensures that a shorter route found through the current stop is not lost.

### Finalization of Shortest Distances

Once the minimum tentative stop is selected, its distance is final. To see
why, suppose a shorter route to it existed. That route would have to pass
through a not-yet-selected stop before reaching it. Because roads have
non-negative lengths, the route's distance at that earlier stop could not be
greater than the shorter route's final length. That would contradict the
selection of the current stop as the smallest tentative distance. The same
reasoning applies to a non-stale minimum heap entry.

When no finite-distance unvisited stop remains in the array version, or the
heap becomes empty in the heap version, no additional stop is reachable from
the source. Such stops retain distance infinity, have no parent, and produce
an empty destination path when selected as the destination.

### Importance of Non-Negative Edge Weights

The finalization argument depends on every road length being non-negative. A
negative road could make a later route shorter even after a stop had been
selected, invalidating Dijkstra's greedy step. The `Graph` class rejects
negative, NaN, and infinite road distances. Zero-weight roads are allowed and
do not violate the correctness argument.

## 11. Time Complexity Comparison

Let \(V\) be the number of stops and \(E\) the number of roads. The graph is
represented with adjacency lists. For an undirected graph, each road appears
twice in those lists; this constant factor does not change the bounds below.

### Array-Based

The minimum-selection scan examines up to \(V\) stops for each of up to
\(V\) selections, giving \(O(V^2)\). Relaxing all adjacency entries takes
\(O(E)\). Thus the implementation takes

\[
O(V^2 + E),
\]

commonly simplified to \(O(V^2)\), since for a simple graph \(E = O(V^2)\).

### Priority Queue

The heap makes the minimum-distance selection efficient. Successful
relaxations can add new entries while older entries remain in the heap. Each
road is examined a constant number of times, and heap insertions/removals take
logarithmic time. For this simple adjacency-list graph with lazy deletion, the
implementation has time complexity

\[
O((V + E)\log V).
\]

This bound reflects the code's duplicate heap entries; stale entries are
discarded when removed. It is not a decrease-key heap implementation.

## 12. Auxiliary Space Complexity

- **Array-Based:** \(O(V)\) auxiliary space for the distance dictionary,
  parent dictionary, visited set, and returned path/result. The graph itself
  is excluded from this auxiliary-space count.
- **Priority Queue:** The distance and parent dictionaries use \(O(V)\), and
  the lazy heap can hold up to \(O(E)\) entries. Its auxiliary working space
  is therefore \(O(V + E)\). Including the adjacency-list graph also gives
  total storage of \(O(V + E)\).

## 13. Comparison Table

| Feature | Array-Based Dijkstra | Priority Queue Dijkstra |
|---|---|---|
| Minimum selection | Linear scan of unvisited stops | `heapq` min-heap pop |
| Edge relaxation | Adjacency list | Adjacency list |
| Runtime | \(O(V^2 + E)\), commonly \(O(V^2)\) | \(O((V+E)\log V)\) |
| Auxiliary space | \(O(V)\) | \(O(V+E)\) for dictionaries and lazy heap |
| Equal-distance route behavior | Strictly shorter paths replace a parent; ties keep the earlier parent | Same strict rule; heap insertion-order tie-breaking matches the array version |
| Unreachable stops | Remain at infinity | Remain at infinity after the heap empties |
| Best use in this project | Simple version that is easy to trace by hand | More scalable minimum selection for sparse graphs |

## 14. Edge Cases and Error Handling

- **Disconnected destination:** The result has `destination_reachable = False`,
  an empty `shortest_path`, and `total_distance = float("inf")`.
- **Zero-weight road:** Accepted and relaxed normally.
- **Single-stop route:** A stop is reachable from itself with distance `0.0`
  and a path containing that stop.
- **Unknown source or destination:** Both algorithms validate names through
  `Graph.get_neighbors` and raise `KeyError` for an unknown stop.
- **Invalid stop name:** Non-string names raise `TypeError`; empty or
  whitespace-only names raise `ValueError`.
- **Invalid road distance:** Negative or non-finite distances are rejected;
  non-numeric distances raise `TypeError`.
- **Duplicate road:** Adding a road between existing endpoints again updates
  its distance instead of storing a duplicate edge.
- **Equal-cost routes:** The parent is changed only for a strictly shorter
  route; insertion-order tie-breaking makes the two implementations consistent.

## 15. Limitations

- The algorithm uses static road distances. It does not model traffic, shuttle
  schedules, closures, or changing travel times.
- Every road distance must be non-negative; graphs with negative road weights
  are outside the supported problem definition.
- The entire graph is held in memory.
- A duplicate road is represented by one edge whose distance is updated; the
  graph does not retain multiple separate roads between the same stops.
- The campus distances in the sample graph are illustrative values, not a
  surveyed campus map.
- The heap version stores stale entries until they are popped, so its heap can
  use more memory than a decrease-key priority queue.
