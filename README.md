# Campus Shuttle Route Planner

**Case Study No. 30 — Dijkstra's Algorithm**  
**Course:** BTech CSE  
**Student:** Yuvraj Amit Mishra  
**Roll No.:** 150096725036  
**Cohort:** Jeff Bezos

This Python project models a campus road network and finds shortest-distance routes between campus stops. It implements Dijkstra's algorithm twice: once with repeated minimum selection by linear scan, and once with Python's `heapq` min-heap. The console application can display the network, find a route, and compare both implementations.

## Problem statement

Represent each campus stop as a vertex and each road as a weighted edge. Given a source and destination, find a route whose total road distance is as small as possible. Distances are measured in kilometers. The sample campus network has seven stops and ten undirected roads.

Dijkstra's algorithm requires non-negative edge weights. This project accepts zero-weight roads and rejects negative, NaN, and infinite weights. The graph class also supports directed graphs, though the default campus network is undirected.

## Objectives

- Store campus stops and roads in an adjacency list.
- Implement and compare array-based and min-heap Dijkstra algorithms.
- Return shortest distances, parent pointers, a route, reachability, and total distance.
- Validate input and handle disconnected destinations and other edge cases.
- Test both algorithms and measure their runtimes on identical generated graphs.

## Features

- Menu-driven console interface with six options.
- Stop selection by list number or stop name.
- Full route and total distance in kilometers.
- Clear handling for unreachable destinations and invalid selections.
- Consistent results between the two Dijkstra implementations.
- Reproducible sparse and dense benchmarks with a fixed random seed.
- Graph images based on the actual benchmark CSV and campus graph.
- Academic report, test results, screenshots, and a four-slide presentation.

## Technologies

- Python 3.10 or newer
- Python standard library: `heapq`, `math`, `random`, `time`, `csv`, and `pathlib`
- pytest for automated tests
- Pandas and Matplotlib for analytical graphs
- ReportLab for building the report PDF
- python-pptx for building the editable PowerPoint

## Project structure

```text
Campus-Shuttle-Route-Planner/
├── src/
│   ├── __init__.py
│   ├── graph.py
│   ├── dijkstra_array.py
│   ├── dijkstra_heap.py
│   └── main.py
├── tests/
│   └── test_dijkstra.py
├── benchmarks/
│   └── benchmark.py
├── scripts/
│   ├── generate_graphs.py
│   ├── generate_benchmark_preview.py
│   └── build_final_report_pdf.py
├── results/
│   └── benchmark_results.csv
├── graphs/
│   ├── campus_network.png
│   ├── runtime_comparison.png
│   ├── sparse_comparison.png
│   └── dense_comparison.png
├── documentation/
│   ├── algorithm_design.md
│   ├── results_analysis.md
│   ├── final_report.md
│   ├── final_report.pdf
│   ├── screenshots/
│   │   ├── menu_and_campus_network.png
│   │   ├── array_and_heap_route_output.png
│   │   ├── algorithm_comparison_output.png
│   │   ├── benchmark_results_preview.png
│   │   └── archive/
│   │       └── benchmark_csv_initial_run.png
│   └── report_assets/
│       └── itm_skills_university_logo.png
├── presentation/
│   ├── presentation.pptx
│   ├── presentation.pdf
│   ├── slide_content.md
│   ├── build_presentation.py
│   └── assets/
│       └── itm_university_round_mark.png
├── requirements.txt
└── README.md
```

## Graph class

`src/graph.py` defines `Graph`, which stores a dictionary from stop names to lists of `(neighbor, distance)` pairs. It provides methods to add stops, add or update roads, retrieve a stop's neighbors, and display the network. Roads are stored in both directions when `directed=False`, the default. Re-adding a road updates its distance rather than creating a duplicate. Stop names are checked before use.

`create_sample_campus_graph()` creates these stops: Main Gate, Library, Academic Block, Hostel, Cafeteria, Sports Complex, and Parking Area. The campus network and its distances are shown in `graphs/campus_network.png`.

## Dijkstra implementations

### Array-based Dijkstra

`src/dijkstra_array.py` initializes all distances to infinity and the source to zero. It repeatedly scans all unvisited stops to select the one with the smallest finite tentative distance. It then relaxes that stop's adjacent roads, updating the distance and parent only if it finds a strictly shorter route. It stops when no reachable unvisited stop remains. It does not use a heap.

### Priority-queue Dijkstra

`src/dijkstra_heap.py` uses the standard-library `heapq` module as a min-heap. Each time a shorter route is found, it updates the distance and parent and pushes a new heap entry. Since older entries can remain in the heap, the algorithm skips an entry when its distance is greater than the current best distance. Insertion order resolves ties consistently with the array version.

Both functions accept a `Graph`, source stop, and destination stop. They return a result containing the full distance dictionary, parent dictionary, reconstructed shortest path, destination reachability, and total distance. An unknown source or destination raises a clear `KeyError`.

## Complexity comparison

Let `V` be the number of stops and `E` the number of roads. With adjacency lists, the array version scans up to `V` vertices for each selection and relaxes the edges. The heap implementation uses lazy deletion, so multiple heap entries can exist for the same stop.

| Implementation | Time complexity | Auxiliary space |
|---|---|---|
| Array-based | `O(V² + E)`, commonly simplified to `O(V²)` | `O(V)` |
| Priority queue | `O((V + E) log V)` | `O(V + E)`, including lazy heap entries |

The graph itself uses `O(V + E)` space with an adjacency list.

## Setup

### Install Python

Install Python 3.10 or newer. Windows and macOS installers are available from [python.org/downloads](https://www.python.org/downloads/). On Windows, select the Python launcher during setup and enable the option to add Python to `PATH`.

On Linux, use the distribution's package manager to install Python 3.10 or newer and its `venv` support. Package commands and available versions differ by distribution. Check the installed version before continuing.

Check your installation from a terminal:

**Windows PowerShell or Command Prompt**

```powershell
py -3 --version
```

**macOS or Linux**

```bash
python3 --version
```

Open a terminal in the downloaded `Campus-Shuttle-Route-Planner` project directory before running the following commands.

### Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

If PowerShell prevents environment activation, use `.venv\Scripts\python.exe` in place of `python` in the remaining commands.

### Install dependencies

With the virtual environment activated, run this on Windows, macOS, or Linux:

```bash
python -m pip install -r requirements.txt
```

The route planner itself uses only the Python standard library. The requirements file also installs the tools used for testing, plotting, PDF generation, and PowerPoint generation.

## Run the console application

From the project root with the virtual environment active:

```bash
python -m src.main
```

Choose a menu option from 1 to 6. For a sample comparison, select option `5`, enter source `1` (Main Gate), and destination `4` (Hostel). You can enter stop names instead of their numbers. Choose option `6` to exit.

## Run the tests

```bash
python -m pytest -vv -s -ra tests/test_dijkstra.py
```

The current suite contains 19 cases. It checks both algorithms against expected distances and paths, compares their full distance results, and covers disconnected graphs, zero weights, cycles, equal-cost alternatives, invalid stops, negative, non-finite and nonnumeric weight rejection, duplicate roads, directed edges, and a larger graph.

## Run the benchmark

```bash
python -m benchmarks.benchmark
```

The benchmark generates connected undirected graphs with 50, 100, 250, 500, and 1,000 vertices. It tests sparse and dense graphs, shares each graph and source between both algorithms, checks distance agreement before timing, and records three repetitions by default. Graph generation and correctness checks are outside the timed interval.

The command writes measured averages to `results/benchmark_results.csv`, replacing that file if it already exists. Optional arguments are available:

```bash
python -m benchmarks.benchmark --repetitions 5 --seed 30 --output results/custom_benchmark.csv
```

Runtime measurements depend on the machine, Python version, and system load. The current CSV records the measurements used in the included report and graphs.

To create a readable image preview of all current CSV rows for documentation or slides:

```bash
python scripts/generate_benchmark_preview.py
```

## Generate analytical graphs

Run this after the benchmark CSV exists. It reads `results/benchmark_results.csv` and writes four PNG files to `graphs/`:

```bash
python scripts/generate_graphs.py
```

Generated files are `runtime_comparison.png`, `sparse_comparison.png`, `dense_comparison.png`, and `campus_network.png`. The first three show measured benchmark results; the campus diagram uses the sample campus graph.

### Campus network

The diagram shows the seven sample stops, connecting roads, and road distances.

![Campus shuttle network with stop and road labels](graphs/campus_network.png)

### Measured runtime graphs

These plots use the saved benchmark CSV. The runtime axis is in milliseconds and uses a logarithmic scale.

![Array-based and priority-queue runtime comparison for sparse and dense graphs](graphs/runtime_comparison.png)

| Sparse graphs | Dense graphs |
|---|---|
| ![Sparse graph runtime comparison](graphs/sparse_comparison.png) | ![Dense graph runtime comparison](graphs/dense_comparison.png) |

## Report and presentation

- Algorithm design: `documentation/algorithm_design.md`
- Results analysis: `documentation/results_analysis.md`
- Academic report: `documentation/final_report.md` and `documentation/final_report.pdf`
- Four-slide presentation: `presentation/presentation.pptx` and `presentation/presentation.pdf`
- Editable slide text and builder: `presentation/slide_content.md` and `presentation/build_presentation.py`

To rebuild the report PDF:

```bash
python scripts/build_final_report_pdf.py
```

To rebuild the PowerPoint after installing requirements:

```bash
python presentation/build_presentation.py
```

## Sample output

For Main Gate to Hostel, both algorithms find this route:

```text
Main Gate -> Library -> Cafeteria -> Hostel
Total distance: 1.50 km
Shortest distances match: Yes
```

The route length is `0.6 + 0.5 + 0.4 = 1.5 km`, using the road weights in the sample campus graph.

The included benchmark CSV has these measured results for 1,000 vertices:

| Graph | Edges | Array-based average | Heap average | Array / heap |
|---|---:|---:|---:|---:|
| Sparse | 2,964 | 20.664 ms | 0.937 ms | 22.05x |
| Dense | 100,677 | 23.241 ms | 7.678 ms | 3.03x |

These are the current saved measurements, not expected runtimes for every machine. Both implementations were faster on smaller inputs than on larger ones, and the heap had the lower average in all ten saved graph-size cases.

## Console and benchmark screenshots

The screenshots below are stored in the repository, so they render in GitHub's README and link to the original image files.

### Menu, campus stops, and road network

![Console menu and displayed campus road network](documentation/screenshots/menu_and_campus_network.png)

### Shortest-route output

| Array-based and priority-queue output | Both-algorithm comparison |
|---|---|
| ![Array-based and priority-queue route results](documentation/screenshots/array_and_heap_route_output.png) | ![Comparison output confirming matching shortest distances](documentation/screenshots/algorithm_comparison_output.png) |

### Benchmark CSV

![Preview of current benchmark CSV data, showing graph sizes, densities, repetitions, runtimes, and seeds](documentation/screenshots/benchmark_results_preview.png)

The original supplied screenshot captured a previous benchmark run; it is archived at `documentation/screenshots/archive/benchmark_csv_initial_run.png` for provenance.

## Limitations

- The campus example has seven stops and uses fixed illustrative distances.
- The planner minimizes distance. It does not model travel time, shuttle timetables, traffic, accessibility, or changing road conditions.
- The benchmarks use synthetic connected graphs, start at 50 vertices, and use three runs per graph configuration.
- Results reflect one machine and do not measure memory use.
- A shortest path by distance may not be the fastest or most convenient shuttle journey.

Future work could add measured campus travel times, timetable-aware routing, temporary closures, and a larger real campus map.
