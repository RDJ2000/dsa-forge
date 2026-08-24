# Pattern: DP on Graphs

## Problem

**Longest Path in a DAG.** Given a directed acyclic graph, find the number of edges on the longest path.

Note this is only tractable *because* the graph is acyclic — longest path in a general graph is NP-hard.

## The naive approach

DFS from every node, exploring all outgoing paths and keeping the maximum.

**Complexity:** exponential on a dense DAG — the same node is re-explored via every route that reaches it, with the identical answer recomputed each time.

## The key insight

**DP needs an order in which every dependency is already final. On a DAG, topological order *is* that order — for free.**

That's the whole idea. Ordinary DP over an array gets its safe order from the indices (left to right). Interval DP has to construct one (by length). A DAG hands you one directly: process nodes so that every edge points from an already-finished node to an unfinished one, and `longest[v]` is final the moment you reach `v`.

Kahn's algorithm produces that order while doing the DP in the same pass:

1. Count each node's in-degree.
2. Queue every node with in-degree 0 — nothing to wait for.
3. Pop a node; it's now final. Relax each outgoing edge, decrement the neighbour's in-degree, and queue it when it hits 0.

A node enters the queue **exactly when its last predecessor is finalised**, which is precisely the DP guarantee, enforced structurally rather than by careful loop-writing.

This also detects cycles free of charge: if fewer than `n` nodes ever leave the queue, the remainder sit in a cycle, and no valid order exists.

## The optimal approach

```python
def solve(n, edges):
    indegree = Array()
    for _ in range(n):
        indegree.append(0)
    adj = HashMap()
    for e in range(len(edges)):
        a, b = edges.get(e)
        if not adj.has(a):
            adj.set(a, Array())
        adj.get(a).append(b)
        indegree.set(b, indegree.get(b) + 1)

    queue = Deque()
    for i in range(n):
        if indegree.get(i) == 0:
            queue.push_back(i)           # no dependencies

    longest = Array()
    for _ in range(n):
        longest.append(0)

    best = 0
    while not queue.empty():
        node = queue.pop_front()         # every predecessor is already final
        here = longest.get(node)
        best = max(best, here)
        if adj.has(node):
            outs = adj.get(node)
            for k in range(len(outs)):
                nxt = outs.get(k)
                longest.set(nxt, max(longest.get(nxt), here + 1))   # relax
                indegree.set(nxt, indegree.get(nxt) - 1)
                if indegree.get(nxt) == 0:
                    queue.push_back(nxt)  # last predecessor just finished
    return best
```

**Complexity:** O(V + E) time, O(V + E) space — each node and edge is touched once.

## Where else this pattern shows up

- **Course Schedule I / II** — the same traversal; I asks whether an order exists, II asks for it.
- **Longest Increasing Path in a Matrix** — an implicit DAG (edges only go to strictly larger cells), so memoised DFS works directly.
- **Bellman-Ford** — DP over edges, relaxing `V-1` times; handles negative weights and detects negative cycles.
- **Floyd-Warshall** — `dist[i][j][k]`, DP over which intermediates are allowed. All-pairs in O(V³).
- **Cheapest Flights Within K Stops** — a layered DAG where the layer index is the stop count.
- **Counting paths in a DAG** — same skeleton, summing instead of maximising.

## Trade-offs / when NOT to use this

The **acyclicity is load-bearing**. With a cycle there's no valid evaluation order, and longest-path becomes NP-hard (you could pump a cycle forever). Always confirm the DAG property before reaching for this.

For *shortest* paths with non-negative weights on a general graph, Dijkstra is the right tool — but on a DAG this topological relaxation is strictly better: O(V+E) versus O((V+E) log V), and it tolerates negative weights, which Dijkstra does not.

If the graph is dense and you need every pair, Floyd-Warshall's O(V³) may beat running this V times. And if the DAG is implicit — generated on the fly rather than stored — memoised DFS is usually easier to write than materialising in-degrees.
