# Pattern: Union-Find (Disjoint Set Union)

## Problem

**Number of Connected Components.** Given `n` nodes and a list of edges, how many connected groups are there?

## The naive approach

Build an adjacency list and run BFS/DFS from every unvisited node — O(V + E), and perfectly good *when all edges are known upfront*.

It falls apart when edges **arrive over time**. If you must answer "are these two connected?" after each new edge, re-running traversal per query costs O(V + E) every time. That's the case union-find is built for.

## The key insight

Don't store the graph. Store, for each node, **who it reports to** — and let each group be identified by the single root at the top of its chain.

- `find(x)` — walk up the parent chain to the root. Two nodes are connected exactly when they share a root.
- `union(a, b)` — find both roots; if they differ, point one at the other. Two groups become one.

Then "count components" needs no traversal at all: start at `n` (everyone alone) and decrement once per *successful* union. An edge whose endpoints already share a root merges nothing — it closes a cycle, which is exactly how union-find detects cycles for free.

Naively the chains degrade into a linked list and `find` becomes O(n). Two optimisations fix that, and they matter:

**Path compression** — after finding the root, re-point every node touched on the way directly at it. The next `find` on any of them is one hop. The walk is paid for once, not repeatedly.

**Union by rank** — always hang the shorter tree beneath the taller one. Attaching tall under short is what grows depth; this refuses to.

Together they give an amortised cost of **O(α(n))**, where α is the inverse Ackermann function. For every `n` that fits in the universe, α(n) < 5 — effectively constant.

## The optimal approach

```python
def solve(n, edges):
    parent = Array()
    rank = Array()
    for i in range(n):
        parent.append(i)                 # everyone starts as their own root
        rank.append(0)

    def find(x):
        root = x
        while parent.get(root) != root:
            root = parent.get(root)
        while parent.get(x) != root:     # path compression, second pass
            nxt = parent.get(x)
            parent.set(x, root)
            x = nxt
        return root

    components = n
    for e in range(len(edges)):
        a, b = edges.get(e)
        ra, rb = find(a), find(b)
        if ra == rb:
            continue                     # already together — this edge is a cycle
        if rank.get(ra) < rank.get(rb):  # union by rank
            ra, rb = rb, ra
        parent.set(rb, ra)
        if rank.get(ra) == rank.get(rb):
            rank.set(ra, rank.get(ra) + 1)
        components -= 1
    return components
```

**Complexity:** O(V + E·α(n)) ≈ **O(V + E)**. O(V) space for the two arrays.

## Where else this pattern shows up

- **Redundant Connection** — the first edge whose endpoints already share a root is the one creating the cycle.
- **Kruskal's MST** — sort edges by weight, add any that doesn't form a cycle. Union-find *is* the cycle test.
- **Accounts Merge / Number of Islands II** — grouping under streaming merges; islands-II is the strongest case, since land appears over time and traversal would restart each round.
- **Satisfiability of Equality Equations** — union all the `==`, then check no `!=` pair shares a root.

## Trade-offs / when NOT to use this

Union-find only answers **"are these in the same group?"** It cannot give you the path between two nodes, the distance, or the group's internal shape. If you need any of those, traverse.

It also has **no undo**. Merges are one-way; you cannot delete an edge and split a component back apart (that needs a much heavier structure). If edges are removed as well as added, this is the wrong tool.

And for a one-shot component count on a static graph, plain DFS is simpler, equally fast, and easier to get right — the advantage here is *incremental* connectivity, so don't reach for it when there's nothing incremental about the problem.
