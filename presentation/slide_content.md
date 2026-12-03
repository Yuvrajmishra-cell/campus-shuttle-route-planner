# Campus Shuttle Route Planner

## Slide 1 — Problem Statement and Scenario

**Case Study No. 30: Dijkstra's Algorithm**  
Yuvraj Amit Mishra · Roll No. 150096725036 · Cohort Jeff Bezos · BTech CSE

Campus stops are vertices. Roads are weighted edges in an adjacency list, with distances measured in kilometers. Find the route from a selected source to destination that minimizes the sum of road distances. The sample network contains seven stops and ten undirected roads.

## Slide 2 — Algorithm Implementations

**Array-based Dijkstra:** linearly scan unvisited stops to find the smallest finite tentative distance, then relax its adjacent roads. Stop when no reachable stop remains.

```text
dist[*] = infinity; dist[s] = 0
repeat:
  u = unvisited stop with min dist[u] (linear scan)
  if no finite u: stop
  mark u visited
  for each edge (u, v, w):
    if dist[u] + w < dist[v]:
      update dist[v], parent[v]
```

Time: `O(V² + E)`, commonly `O(V²)`. Auxiliary space: `O(V)`.

**Priority-queue Dijkstra:** use `heapq` to pop the smallest tentative distance. Push each improvement and ignore stale entries.

```text
dist[*] = infinity; dist[s] = 0
heap = [(0, s)]
while heap is not empty:
  (d, u) = pop minimum
  if d > dist[u]: continue
  relax each edge (u, v, w)
```

Time: `O((V + E) log V)`. Auxiliary space: `O(V + E)`, including lazy heap entries. Dijkstra accepts non-negative weights, including zero, and rejects negative, NaN and infinite weights.

## Slide 3 — Testing and Experimental Results

Pytest: 19 of 19 cases passed. Coverage includes connected and disconnected graphs, direct and multi-stop routes, zero weights, alternative and equal-cost paths, cycles, invalid and non-finite/nonnumeric inputs, duplicate roads, directed edges, and a larger graph.

Actual saved averages at 1,000 vertices, with three repetitions per configuration:

| Graph | Edges | Array | Heap | Array / heap |
|---|---:|---:|---:|---:|
| Sparse | 2,964 | 20.664 ms | 0.937 ms | 22.05x |
| Dense | 100,677 | 23.241 ms | 7.678 ms | 3.03x |

The heap mean was lower in all ten saved graph-size configurations. The presentation uses the actual generated runtime, sparse and dense graphs plus a CSV preview rendered from the current saved data. Benchmarks used identical graphs and source vertices. Correctness was checked before recording timings.

## Slide 4 — Findings and Conclusion

Use the priority-queue implementation for a growing campus graph. It has the stronger sparse-graph time bound and was faster in every saved benchmark case. The array version remains simpler to explain and adequate for the seven-stop sample.

The benchmark uses synthetic connected graphs from 50 to 1,000 vertices, three repetitions, and one machine. It does not measure memory. Future work can include travel time, shuttle schedules, traffic and temporary road closures.

The sample journey from Main Gate to Hostel uses Library and Cafeteria and totals 1.50 km. Both implementations report the same shortest distance.
