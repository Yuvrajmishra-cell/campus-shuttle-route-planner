![ITM Skills University logo](report_assets/itm_skills_university_logo.png)

### School of Future Tech

## CASE STUDY REPORT

### on

# CASE STUDY NO. 30: CAMPUS SHUTTLE ROUTE PLANNER

### Dijkstra's Algorithm

**by**

**Yuvraj Amit Mishra**

**Roll No.:** 150096725036

**Cohort:** Jeff Bezos

**Course:** BTech CSE

<!-- PAGEBREAK -->

## Index

1. Introduction to the Case Study
2. Problem Statement / Case Background (Abstract)
3. Problem Statement / Case Study Design
4. Methods & Algorithms Technology Applied
5. Implementation Details and Snapshots
6. Results and Conclusion
7. References

## 1. Introduction to the Case Study

A campus shuttle network connects stops such as the main gate, library,
academic buildings, hostels, dining areas, sports facilities, and parking. A
route planner can compare road lengths and find the shortest-distance path
between a selected source and destination. This case study implements that
planner in Python 3 using two versions of Dijkstra's algorithm.

The project includes a graph data structure, an array-based implementation,
a `heapq` priority-queue implementation, and a menu-driven console app. Both
algorithms return a distance dictionary, parent dictionary, reconstructed
path, reachability, and total distance.

## 2. Problem Statement / Case Background (Abstract)

Represent each campus stop as a vertex and each road as a weighted edge. Given
a source stop `s` and destination stop `t`, find a route minimizing the sum of
road distances. If `t` cannot be reached, report it as unreachable. Road
distances are in kilometers.

The project compares repeated minimum selection with a linear scan against
minimum selection with Python's `heapq` min-heap. The implementations use the
same graph and distance rules so their output and runtime can be compared.

## 3. Problem Statement / Case Study Design

### Objectives and Assumptions

- Store campus stops and roads in an adjacency list.
- Implement both array-based and priority-queue Dijkstra.
- Reconstruct paths and report distance and reachability.
- Validate stop names and reject negative or non-finite weights.
- Test both algorithms and benchmark them on identical generated inputs.

The graph must fit in memory. Source and destination stops must exist. Road
lengths remain fixed during a calculation and must be non-negative. The sample
network is undirected; the `Graph` class also supports directed edges. The
model minimizes distance, not travel time, and does not include traffic,
schedules, or road closures.

### Graph Representation and Sample Network

The graph is stored as a dictionary from each stop to a list of
`(neighbor, distance)` pairs. The sample has seven stops and ten illustrative
roads. Main Gate connects to Library (0.6 km), Academic Block (0.8 km), and
Parking Area (0.4 km). Adding a duplicate road updates its distance.

![Campus network with stop and road labels](../graphs/campus_network.png)

**Figure 1.** The seven sample stops and ten undirected roads. Edge labels show
the sample distances in kilometers.

The manually checked Main Gate to Sports Complex route is Main Gate -> Parking
Area -> Sports Complex: `0.4 + 1.1 = 1.5 km`.

<!-- PAGEBREAK -->

## 4. Methods & Algorithms Technology Applied

### Array-Based Dijkstra

Initialize every distance to `float("inf")`, set the source to `0.0`, and
create parent and visited collections. Repeatedly scan all stops to select
the unvisited stop with the smallest finite tentative distance. Relax each
adjacent edge. If a path is strictly shorter, update the distance and parent.
Stop when no reachable unvisited stop remains.

### Priority Queue Dijkstra

Use `heapq` as a min-heap. Push the source first, then repeatedly pop the
smallest tentative-distance entry. When a shorter route is found, update the
parent and push a new entry. Older entries are left in the heap; skip an entry
when its distance is greater than the stop's current best distance. The heap
is processed until empty. A stop insertion-order field breaks distance ties
consistently with the array version.

### Pseudocode

```text
ARRAY-DIJKSTRA(graph, source)
    distance[v] = infinity; parent[v] = None for every stop v
    distance[source] = 0; visited = empty set
    repeat:
        u = unvisited finite-distance stop with minimum distance, found by scan
        if u does not exist: stop
        add u to visited
        for (v, weight) in neighbors(u):
            if v is unvisited and distance[u] + weight < distance[v]:
                distance[v] = distance[u] + weight
                parent[v] = u
    reconstruct destination path from parent pointers
```

```text
HEAP-DIJKSTRA(graph, source)
    distance[v] = infinity; parent[v] = None for every stop v
    distance[source] = 0; heap = [(0, source_order, source)]
    while heap is not empty:
        (d, order, u) = remove the minimum entry
        if d > distance[u]: continue       // stale entry
        for (v, weight) in neighbors(u):
            if d + weight < distance[v]:
                distance[v] = d + weight; parent[v] = u
                push (distance[v], v_order, v)
    reconstruct destination path from parent pointers
```

### Correctness and Complexity

Both algorithms begin with the correct source distance of zero and infinity
for other stops. Each selects the smallest current tentative distance and
relaxes adjacent roads. With non-negative weights, a later route through an
unprocessed stop cannot improve a distance already finalized: its prefix
would have been no longer than that route and would contradict the minimum
selection. Heap entries that no longer match a current distance are skipped.
Following updated parent pointers reconstructs the path.

Negative weights would invalidate this reasoning, so the graph rejects them.
NaN and infinite weights are rejected; zero-weight roads are supported.

| Method | Time complexity | Auxiliary space |
|---|---|---|
| Array-based | `O(V^2 + E)`, commonly simplified to `O(V^2)` | `O(V)` |
| Priority queue | `O((V + E) log V)` for lazy deletion | `O(V + E)` including heap entries |

The array version scans up to `V` stops for each of up to `V` selections and
then relaxes the adjacency lists. The heap version uses logarithmic insert
and remove operations; its lazy heap can retain up to `O(E)` entries. Graph
storage is `O(V + E)`.

### Technology Stack

Python 3; `heapq`; pytest; Pandas and Matplotlib for measured data and charts;
ReportLab for PDF generation.

<!-- PAGEBREAK -->

## 5. Implementation Details and Snapshots

| File | Purpose |
|---|---|
| `src/graph.py` | Graph class, validation, sample campus network |
| `src/dijkstra_array.py` | Repeated linear-scan Dijkstra |
| `src/dijkstra_heap.py` | `heapq` Dijkstra |
| `src/main.py` | Menu-driven console application |
| `tests/test_dijkstra.py` | Pytest suite for both implementations |
| `benchmarks/benchmark.py` | Reproducible sparse/dense benchmark |

| Menu and campus road output | Evidence |
|---|---|
| ![Menu and road network](screenshots/menu_and_campus_network.png) | **Figure 2.** The screenshot shows the menu, seven stops, and the road network with distances. |

| Array/heap route output — Main Gate to Hostel, 1.50 km | Comparison output — matching paths and distances |
|---|---|
| ![Array and heap route output](screenshots/array_and_heap_route_output.png) | ![Both-algorithm comparison](screenshots/algorithm_comparison_output.png) |

<!-- PAGEBREAK -->

## 6. Results and Conclusion

### Test Results

Pytest collected **19 cases and reported 19 passed, 0 failed in 0.02 seconds**
in the audited run (`.venv/bin/python -m pytest -vv -s -ra tests/test_dijkstra.py`).

| Cases covered | Result |
|---|---|
| Connected campus, direct route, multiple intermediate stops | Passed |
| Disconnected destination and zero-weight road | Passed |
| Alternative routes, equal-cost paths, cycles | Passed |
| Single vertex and larger graph | Passed |
| Invalid source and destination | Passed |
| Negative edge rejection | Passed |
| NaN, positive/negative infinity, and nonnumeric weights | Passed |
| Duplicate-road updates and directed edges | Passed |

Each valid case runs both algorithms and checks expected paths and distances,
reachability, all per-stop distances, and algorithm agreement. Floating-point
comparisons use `pytest.approx`.

### Benchmark Method and Results

The benchmark generated connected undirected sparse and dense graphs with
50, 100, 250, 500, and 1,000 vertices. A fixed seed is recorded for each
graph. Both algorithms use the same graph and source (`Stop 0`); equivalent
distances are verified before timing. `time.perf_counter()` measures three
runs per algorithm and graph. Graph generation and validation are excluded
from the timed interval.

The table reports the current CSV averages converted to milliseconds and
rounded to three decimals. Speedup is array runtime divided by heap runtime.

| Graph | V | E | Density | Array (ms) | Heap (ms) | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| Sparse | 50 | 128 | 0.10449 | 0.061 | 0.032 | 1.91x |
| Sparse | 100 | 341 | 0.06889 | 0.202 | 0.074 | 2.74x |
| Sparse | 250 | 734 | 0.02358 | 1.046 | 0.201 | 5.21x |
| Sparse | 500 | 1,469 | 0.01178 | 3.928 | 0.424 | 9.27x |
| Sparse | 1,000 | 2,964 | 0.00593 | 20.664 | 0.937 | 22.05x |
| Dense | 50 | 294 | 0.24000 | 0.094 | 0.059 | 1.58x |
| Dense | 100 | 1,064 | 0.21495 | 0.248 | 0.126 | 1.97x |
| Dense | 250 | 6,314 | 0.20286 | 1.472 | 0.620 | 2.38x |
| Dense | 500 | 25,251 | 0.20241 | 5.477 | 2.010 | 2.73x |
| Dense | 1,000 | 100,677 | 0.20156 | 23.241 | 7.678 | 3.03x |

![Preview rendered from the current benchmark CSV](screenshots/benchmark_results_preview.png)

**Figure 5.** A readable table preview rendered directly from the current CSV.
The original user-provided screenshot from an earlier run is retained in the
screenshots archive and is not used as current measurement evidence.

<!-- PAGEBREAK -->

### Analytical Graphs

![Runtime comparison](../graphs/runtime_comparison.png)

**Figure 6.** Average runtime against vertex count for sparse and dense graphs;
the vertical axis is logarithmic and the unit is milliseconds.

| Sparse graph comparison | Dense graph comparison |
|---|---|
| ![Sparse graph runtimes](../graphs/sparse_comparison.png) | ![Dense graph runtimes](../graphs/dense_comparison.png) |
| **Figure 7.** The heap advantage grows on larger sparse graphs. | **Figure 8.** The heap is faster in the measured dense graphs, with a smaller gap. |

### Findings, Limitations, and Recommendation

The heap implementation had a lower mean in all ten refreshed cases. Its
measured advantage grew from 1.91x to 22.05x across sparse sizes and ranged
from 1.58x to 3.03x on dense graphs. These measurements describe one local
run, not a universal speed guarantee.

The experiment uses three repetitions per configuration and synthetic
connected graphs; it does not measure memory. Benchmarks start at 50 vertices,
while the campus sample has seven stops. Individual timings are not stored, so
the average cannot show run-to-run variation.

For a growing campus network, use the priority-queue version: its
`O((V + E) log V)` bound suits sparse graphs, and it was faster in every saved
case. The array version remains clear for teaching and adequate for seven
stops. Both passed all 19 tests and agreed on tested routes.

## 7. References

1. Project source and tests: `src/` and `tests/test_dijkstra.py`.
2. Benchmark method and data: `benchmarks/benchmark.py` and `results/benchmark_results.csv`.
3. Visualizations and software documentation: `scripts/generate_graphs.py`, `graphs/`, Python 3, pytest, Pandas, Matplotlib, and ReportLab.
