# Results Analysis: Campus Shuttle Route Planner

## 1. Evidence and Method

This audit uses the current source, the results of the test run, and the refreshed `results/benchmark_results.csv`. The test command was `.venv/bin/python -m pytest -vv -s -ra tests/test_dijkstra.py`. It collected 19 cases and reported 19 passed, 0 failed in 0.02 seconds using Python 3.14.0 and pytest 9.2.0.

The benchmark command was `.venv/bin/python -m benchmarks.benchmark`. It wrote 20 CSV records: two algorithms for each of five vertex counts and two graph types. Every record uses three timed repetitions. For each configuration, both algorithms receive the same generated graph and source (`Stop 0`). The benchmark checks the full distance results before timing and checks each timed result after the timer stops. Graph generation and correctness checks are excluded from the measured interval. The CSV stores the mean runtime in seconds; the tables below convert means to milliseconds and round to three decimals. Ratios use unrounded CSV values.

## 2. Test Results

| Coverage | Result |
|---|---|
| Connected campus graph, direct route, and multi-stop route | Passed |
| Disconnected destination, zero-weight road, and single vertex | Passed |
| Alternative routes, equal-cost paths, and cycles | Passed |
| Invalid source and destination names | Passed |
| Negative, NaN, positive-infinity, and negative-infinity road weights | Passed |
| Boolean and string road weights | Passed |
| Duplicate-road update and directed-road behavior | Passed |
| Larger graph | Passed |

Every shortest-path case checks the expected route and distance for both implementations, reachability, per-stop distance agreement, and parent agreement. Floating-point comparisons use `pytest.approx`. The added validation cases confirm that non-finite and non-numeric weights do not enter the adjacency list. The duplicate-road case confirms that an edge is updated without adding another neighbor, and the directed-road case confirms that a one-way road remains one-way.

## 3. Correctness Validation

Both implementations return the manually expected routes on the unit-test graphs. The campus case checks Main Gate to Sports Complex via Parking Area at 1.5 km. The equal-cost test confirms that strictly shorter updates preserve the first discovered parent consistently. The disconnected case returns an empty path and infinite total distance. Zero weights remain valid. Invalid source and destination names raise `KeyError`, and invalid edge weights raise the documented `ValueError` or `TypeError`.

The benchmark independently compares every source-to-vertex distance for both algorithms on each generated graph before collecting timings. It also checks each measured run against the reference result after timing. The output therefore records times only after the current generated graph passes those checks.

## 4. Runtime Comparison

### Sparse graphs

| Vertices | Edges | Density | Array (ms) | Heap (ms) | Array / heap |
|---:|---:|---:|---:|---:|---:|
| 50 | 128 | 0.10449 | 0.061 | 0.032 | 1.91× |
| 100 | 341 | 0.06889 | 0.202 | 0.074 | 2.74× |
| 250 | 734 | 0.02358 | 1.046 | 0.201 | 5.21× |
| 500 | 1,469 | 0.01178 | 3.928 | 0.424 | 9.27× |
| 1,000 | 2,964 | 0.00593 | 20.664 | 0.937 | 22.05× |

### Dense graphs

| Vertices | Edges | Density | Array (ms) | Heap (ms) | Array / heap |
|---:|---:|---:|---:|---:|---:|
| 50 | 294 | 0.24000 | 0.094 | 0.059 | 1.58× |
| 100 | 1,064 | 0.21495 | 0.248 | 0.126 | 1.97× |
| 250 | 6,314 | 0.20286 | 1.472 | 0.620 | 2.38× |
| 500 | 25,251 | 0.20241 | 5.477 | 2.010 | 2.73× |
| 1,000 | 100,677 | 0.20156 | 23.241 | 7.678 | 3.03× |

The priority-queue algorithm had the lower mean in all ten measured configurations. This finding describes this run and graph generator, not every machine or graph.

## 5. Sparse Graph Observations

Sparse graphs target about three times as many total edges as vertices (about six incident edges per vertex on average in a large graph), so density falls as the graph grows. In the refreshed run, the heap advantage rose from 1.91× at 50 vertices to 22.05× at 1,000 vertices. The result is consistent with the heap avoiding repeated full-vertex scans when the number of roads is relatively small. The array implementation still performs a linear selection scan for each reachable vertex.

At 1,000 vertices, the sparse graph has 2,964 edges. The measured averages were 20.664 ms for the array implementation and 0.937 ms for the heap implementation.

## 6. Dense Graph Observations

The dense graphs have density close to 0.20. The heap remained faster in all five measured dense configurations, with ratios from 1.58× to 3.03×. At 1,000 vertices, the graph has 100,677 roads, and measured means were 23.241 ms for array-based Dijkstra and 7.678 ms for the heap version.

The dense graph requires many edge relaxations for both algorithms. That work narrows the relative benefit of heap selection compared with sparse graphs, even though the heap was still faster in this run.

## 7. Theoretical Versus Experimental Complexity

| Implementation | Complexity supported by this code | Experimental observation |
|---|---|---|
| Array-based | `O(V² + E)`, commonly simplified to `O(V²)` | Runtime grew with vertex count and edge relaxations. Sparse graphs still paid for linear minimum-selection scans. |
| Priority queue | `O((V + E) log V)` for lazy deletion | Lower mean in all ten measured configurations. The largest measured relative advantage occurred on the 1,000-vertex sparse graph. |

The array implementation scans up to `V` stops during each of up to `V` selections, then relaxes adjacency lists. The heap implementation pushes updated distances and later removes stale entries. The bounds describe operation growth, while the table reports a finite experiment on one environment. The measurements do not establish asymptotic behavior.

## 8. Memory and Implementation Trade-offs

- Array-based Dijkstra uses `O(V)` auxiliary structures for distances, parents, visited stops, and the returned path. Its minimum-selection logic is easy to trace by hand.
- The heap implementation uses `O(V)` distance and parent dictionaries and can store `O(E)` lazy heap entries, for `O(V + E)` auxiliary space.
- The adjacency-list graph itself uses `O(V + E)` space.
- The benchmark measures runtime only. It does not measure peak memory or allocation counts.

## 9. Edge-Case Behavior

| Case | Behavior | Test evidence |
|---|---|---|
| Disconnected destination | Infinite distance, empty path, unreachable flag | Disconnected graph test |
| Zero-weight road | Accepted and considered during relaxation | Zero-weight test |
| Negative weight | Rejected before insertion | Negative-weight test |
| NaN or either infinity | Rejected as non-finite | Three parametrized cases |
| Boolean or string weight | Rejected as non-numeric | Two parametrized cases |
| Duplicate undirected road | Updates the existing pair in both neighbor lists | Duplicate-road test |
| Directed road | Only the declared direction is stored | Directed-road test |
| Equal-cost paths and cycles | Strict-shorter updates and tie order keep parent behavior consistent | Equal-path and cycle tests |
| Invalid source or destination | Raises `KeyError` | Invalid-name tests |

The graph converts accepted integer or float weights to Python `float`. The Dijkstra tests use `pytest.approx` where floating-point results are compared. Extremely large finite edge lengths can still make a sum exceed the representable float range; such application-scale inputs are outside the campus-distance model and are not separately handled.

## 10. Limitations of the Experiment

- Each graph and algorithm combination has three timed runs. The CSV stores means, not individual samples, variance, or confidence intervals.
- The benchmark ran on one local macOS/Python environment. Hardware and background load affect short timings; a CPU model was not recorded.
- The benchmark uses generated, connected, undirected graphs with positive random weights and only one source per graph. It does not time the seven-stop sample, disconnected graphs, or zero-weight graphs.
- The generated sizes range from 50 to 1,000 vertices. The sample campus network has seven stops.
- The benchmark does not measure memory, traffic, shuttle schedules, or actual travel time.
- The earlier user-provided CSV screenshot contained measurements from a prior run. It is retained at `documentation/screenshots/archive/benchmark_csv_initial_run.png` for provenance. Current report tables and the generated CSV preview use the refreshed `results/benchmark_results.csv` instead.

## 11. Recommendation

For a planner that may grow, the priority-queue version is the stronger default. It has the `O((V + E) log V)` bound for this lazy-deletion implementation and had a lower mean in every measured configuration. At 1,000 vertices, the refreshed CSV shows 22.05× lower mean runtime on the sparse graph and 3.03× lower mean on the dense graph. For the current seven-stop example, array-based Dijkstra remains useful for teaching and is adequate for the demonstrated network. The benchmark does not measure performance on seven vertices.

## 12. Scenario Questions

### A. Which campus requirements influence algorithm choice?

The number of stops `V`, number of roads `E`, and network density matter most. A small fixed graph can use the array version for its straightforward scan. A larger sparse network suits the heap version's efficient minimum selection. Both require non-negative road distances. Whether roads are directed changes the graph model, not the choice of minimum-selection strategy.

### B. What assumptions are necessary before implementation?

The stop set and road connections must be known, source and destination names must exist, edge weights must be finite and non-negative, and road direction must be defined. Distances stay fixed during a route calculation, and the full graph fits in memory. The sample campus treats roads as undirected and measures distance rather than travel time.

### C. Which inputs or edge cases could cause incorrect results or poor performance?

Negative weights invalidate Dijkstra's greedy finalization, so the graph rejects them. Unknown names are errors, while disconnected stops are valid but unreachable. Zero weights and cycles are supported. Equal-cost routes can have more than one valid path, so strict updates and insertion-order tie handling make parent results consistent. Large `V` raises the array scan cost, and large `E` raises relaxation and heap-operation costs. Float overflow is a limitation for sums far outside realistic road distances.

### D. How does the testing strategy expose these problems?

The 19 collected pytest cases check manually specified paths and distances and compare both algorithms' per-stop distances and parents. They include disconnected and zero-weight cases, cycles and equal-cost routes, invalid names, negative/non-finite/nonnumeric weights, duplicate roads, directed edges, and a larger graph. The benchmark also compares full distance results before timing each generated graph.

### E. Which implementation fits this campus scenario?

For future campus growth, use the priority queue. It has the better bound for sparse graphs and was faster in all ten current benchmark configurations. For the seven-stop demonstration, the array version remains easy to explain and adequate; that conclusion is based on the small graph size, not a seven-vertex benchmark measurement.
