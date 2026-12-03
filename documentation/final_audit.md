# Final Audit — Campus Shuttle Route Planner

**Audit date:** 4 December 2026  
**Project:** Case Study No. 30 — Campus Shuttle Route Planner  
**Topic:** Dijkstra's Algorithm  
**Student:** Yuvraj Amit Mishra · Roll No. 150096725036 · Cohort Jeff Bezos · BTech CSE

## Audit summary

| Area | Status | Evidence |
|---|---|---|
| Graph and shortest-path source | PASS | Graph validation and both implementations reviewed; all required edge cases behaved as documented. |
| Test suite | PASS | Pytest reported **19 passed, 0 failed**. |
| Benchmark | PASS | Fresh run generated 20 CSV rows covering 10 graph configurations and both algorithms. |
| Analytical graphs | PASS | Four PNGs regenerated from the saved CSV and opened successfully. |
| Documentation and report PDF | PASS | Design, analysis, and final report checked against source and results; PDF has 7 readable pages. |
| Presentation | PASS | PowerPoint contains exactly 4 slides; its PDF has 4 readable pages. Student identity and current measurements verified. |
| Project structure and application | PASS | Imports, required paths, README image paths, benchmark help, and documented console workflow checked. |
| Dependency installation in local `.venv` | PARTIAL | Existing plotting, testing, and PDF packages are installed. `python-pptx` could not be installed because this environment could not resolve PyPI. The deck was rebuilt using the available bundled Python environment. |

## 1. Source code

The graph uses a Python dictionary of adjacency lists. Stops are checked before adjacency-list access, and roads are represented with floating-point kilometer distances. The graph supports directed and undirected modes. Re-adding a road updates its existing neighbor entry instead of creating a parallel duplicate. Boolean and string weights are rejected; negative, NaN, and infinite weights are rejected; zero is accepted.

Both Dijkstra functions validate their source and destination names, initialize all distances to infinity and the source to zero, use strict-shorter relaxation, and reconstruct a reachable path by following parent pointers. Unreachable destinations return an empty path, an infinite total distance, and a false reachability flag. The array implementation uses a linear scan and does not import `heapq`. The heap version uses `heapq` and skips stale entries. Its insertion-order tie break matches the array version's parent choice on equal-cost routes.

No incorrect result was found in the inspected graph, algorithm, or console source. Floating-point distances are normalized to `float`. Extremely large finite edge values can still overflow when added along a route; this is outside the realistic kilometer range used by the project and is noted as a numerical limitation in the results analysis.

## 2. Tests

Command executed:

```text
.venv/bin/python -m pytest -vv -s -ra tests/test_dijkstra.py
```

Actual result: **19 passed in 0.02 seconds; 0 failed**. The suite checks each algorithm against manually specified expected distances and paths, compares all computed distances between implementations, and checks reachability. Coverage includes the campus network, direct and multi-stop routes, disconnection, zero weights, alternatives and ties, a single vertex, invalid source and destination, negative/non-finite/nonnumeric weights, duplicate roads, directed roads, cycles, and a larger graph. Floating-point expectations use `pytest.approx`.

## 3. Benchmark and CSV

The benchmark was executed with its defaults. It generated connected, undirected sparse and dense graphs for 50, 100, 250, 500, and 1,000 vertices, using a fixed seed and three timed repetitions. For each configuration, both algorithms receive the same graph and source. The implementation checks shortest-distance agreement before timing; graph construction is outside the timed interval, and `time.perf_counter()` measures algorithm runs.

The saved CSV was checked for its eight expected columns, 20 records, 10 graph-size/type pairs with one row per algorithm, three repetitions per row, and positive finite mean runtimes. The recorded values are actual measurements from this environment, not generated example values. At 1,000 vertices:

| Graph | Edges | Array-based mean | Heap mean | Array / heap |
|---|---:|---:|---:|---:|
| Sparse | 2,964 | 20.664 ms | 0.937 ms | 22.05× |
| Dense | 100,677 | 23.241 ms | 7.678 ms | 3.03× |

The heap mean was lower in each of the 10 measured configurations. These timings are machine- and run-dependent and do not measure memory or characterize run-to-run variance; only three repetitions were recorded.

## 4. Graph generation

Executed `python scripts/generate_graphs.py` after validating the benchmark CSV and then regenerated the CSV preview for documentation. All four expected images exist and were decoded successfully:

- `graphs/runtime_comparison.png`
- `graphs/sparse_comparison.png`
- `graphs/dense_comparison.png`
- `graphs/campus_network.png`

The runtime plots identify the algorithms in legends, label vertex count and runtime in milliseconds, and use readable axes; the overview uses a logarithmic runtime scale. The campus image shows the seven campus stops, connecting roads, and distance labels. The current CSV preview is `documentation/screenshots/benchmark_results_preview.png`. The previously supplied CSV screenshot is retained under `documentation/screenshots/archive/` and is identified as an earlier run.

## 5. Documentation and report

- `documentation/algorithm_design.md`: explanations, pseudocode, correctness reasoning, and complexities match the source. Array-based Dijkstra is `O(V² + E)`, commonly simplified to `O(V²)`; heap Dijkstra is documented as `O((V + E) log V)` for this lazy-deletion implementation.
- `documentation/results_analysis.md`: test counts, CSV values, observations, recommendation, and experiment limitations match the audited results.
- `documentation/final_report.md`: refreshed with the 19-case test result, current CSV measurements, current graph images, and current benchmark preview.
- `documentation/final_report.pdf`: rebuilt from the report and verified to contain readable extracted text across **7 pages**.
- `README.md`: setup, commands, project tree, current results, generated graphs, screenshots, report, and presentation paths were checked. All local Markdown image references resolve.
- `requirements.txt` and `.gitignore`: reviewed. Requirements cover pytest, Pandas, Matplotlib, ReportLab, and python-pptx. Ignore rules cover bytecode, test caches, virtual environments, and common editor/OS files.

## 6. Presentation

`presentation/presentation.pptx` was regenerated and inspected. It has exactly **4 slides**, carries the correct student name, roll number, and cohort, includes actual graph images and console screenshots, and displays refreshed test and benchmark results. Its embedded image assets loaded successfully. The rendered slides were inspected for visible clipping or overlap. `presentation/presentation.pdf` contains exactly **4 pages** and readable text.

The presentation builder works with the bundled Python runtime available in this workspace. The project `.venv` currently lacks `python-pptx`; installing all requirements was attempted with `.venv/bin/python -m pip install -r requirements.txt`, but fetching `python-pptx` failed because this environment could not resolve PyPI. This does not affect running the route planner or tests, but a user rebuilding the deck must successfully install the declared requirements first.

## 7. Project execution and cleanup

The documented console entry point `python -m src.main` was run through options 1–5 and exit. It displayed stops and roads, returned the Main Gate → Library → Cafeteria → Hostel route at **1.50 km** in both implementations, and reported that the distances match. `python -m benchmarks.benchmark --help` also ran and displayed the supported options. The README commands correspond to project files and module entry points.

Generated pytest and Python bytecode caches were removed after verification. The virtual environment, actual screenshots, generated graphs, report assets, and archived benchmark screenshot were preserved. The benchmark CSV and current deliverables remain in their expected folders.

## Remaining limitations

- Sample campus distances are illustrative and fixed; the planner minimizes distance rather than time, and does not model timetables, traffic, accessibility, or closures.
- Benchmarks use synthetic connected undirected graphs from 50 to 1,000 vertices, three runs per configuration, one source per graph, and one local machine. The campus-sized seven-vertex graph was not benchmarked; memory usage and timing variance were not measured.
- Sums of extremely large finite float weights can overflow, though realistic campus distances are far below that range.
- To rebuild the PowerPoint from the local `.venv`, install the requirements successfully; `python-pptx` installation could not complete in this network-restricted environment.
