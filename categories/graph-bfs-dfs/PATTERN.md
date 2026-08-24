# Pattern: Graph BFS & DFS

## Problem

**Number of Islands.** Given a grid of `1` (land) and `0` (water), count the connected landmasses. Cells connect horizontally and vertically.

> The runnable version stores the grid as a **flat array plus a width**, so cell `(r, c)` lives at index `r * width + c`. Same graph, no nested arrays.

## The naive approach

There's no useful brute force here — the real difficulty is *seeing that this is a graph problem at all*. A grid doesn't look like a graph, but it is one: each cell is a node, and adjacency supplies the edges. Once you see that, "count the islands" is just "count the connected components," which is a standard traversal.

Recognising the graph underneath a non-graph-looking input is most of the skill in this category.

## The key insight

**Traversal from an unvisited node drains exactly one connected component.**

So the algorithm is: sweep every cell; when you find land that hasn't been visited, that's a new island — increment the count, then flood-fill from it to mark everything reachable. The flood is what makes the sweep correct, because every other cell of that island gets consumed before the sweep reaches it.

The `visited` set is not optional bookkeeping — it's what separates graphs from trees. A tree can be walked blindly because there's exactly one path to each node. A graph has cycles, so without `visited` you loop forever.

**Mark visited at enqueue time, not at dequeue time.** If you mark on dequeue, a cell can be pushed several times before it's first processed, and the queue bloats. This is a genuinely common bug that doesn't produce wrong answers — only quiet slowness.

BFS and DFS both work here since you only need reachability, not distance. BFS wins when you need *shortest* path in an unweighted graph, because the first time it reaches a node it does so along a shortest route.

## The optimal approach

```python
def solve(grid, width):
    n = len(grid)
    height = n // width if width else 0
    visited = HashSet()
    islands = 0

    for start in range(n):
        if grid.get(start) != 1 or visited.has(start):
            continue
        islands += 1                        # unvisited land ⇒ a new component
        queue = Deque()
        queue.push_back(start)
        visited.add(start)                  # mark on ENQUEUE
        while not queue.empty():
            cell = queue.pop_front()
            row, col = cell // width, cell % width
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r, c = row + dr, col + dc
                if 0 <= r < height and 0 <= c < width:
                    nxt = r * width + c
                    if grid.get(nxt) == 1 and not visited.has(nxt):
                        visited.add(nxt)
                        queue.push_back(nxt)
    return islands
```

**Complexity:** O(n) time — every cell is enqueued at most once, and each checks four neighbours (a constant). O(n) space for `visited` and, worst case, the queue.

## Where else this pattern shows up

- **Clone Graph / Course Schedule** — cycle detection via DFS colouring, or Kahn's algorithm for topological order.
- **Rotting Oranges / Word Ladder** — **multi-source BFS**: seed the queue with every start, and levels become elapsed time.
- **Shortest Path in Binary Matrix** — BFS, because unweighted shortest path is exactly what BFS computes.
- **Dijkstra** — BFS with a priority queue once edges carry weights.
- **Surrounded Regions / Pacific Atlantic** — flood *inward from the borders*, inverting the question.

## Trade-offs / when NOT to use this

BFS needs a queue that can hold an entire frontier — on a wide graph that's a lot of memory. Recursive DFS is more compact but risks **stack overflow** on a long path; on a 10⁶-cell grid that's a real crash, not a hypothetical.

If the question is purely "are these connected?" with edges arriving over time, [`union-find`](../union-find/PATTERN.md) is the better structure — near-constant per query, with no traversal at all. Use traversal when you need the *path* or the *structure*; use union-find when you only need the *grouping*.

Once edges have weights, plain BFS silently gives wrong answers — fewest edges is not shortest distance. That's the moment to switch to Dijkstra or Bellman-Ford.
