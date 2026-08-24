# Pattern: Tree BFS & DFS

## Problem

**Maximum Depth of a Binary Tree.** Return the number of nodes along the longest path from the root down to a leaf.

> The runnable solution here stores the tree in **level-order array layout**: node `i` has children at `2i+1` and `2i+2`, and `null` marks an absent node. Same traversal, no pointer plumbing — and it's exactly how a binary heap is laid out.

## The naive approach

There isn't a meaningfully wrong way to do this one — you must visit every node, so O(n) is the floor. The real choice is **which traversal**, and that choice matters far more than it first appears.

## The key insight

Trees have two fundamentally different visiting orders, and picking the wrong one turns an easy problem into a hard one.

**DFS (depth-first)** — go as deep as possible, then back up. Recursion gives it to you for free, because the call stack *is* the path from the root to where you are. Natural when a node's answer is built from its children's answers:

```python
def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node.left), depth(node.right))
```

**BFS (breadth-first)** — visit level by level using a queue. Natural when the answer depends on *distance from the root*, or when you need nodes grouped by level.

The technique that makes BFS worth knowing is the **level-size snapshot**. Record `len(queue)` before draining it: at that instant the queue holds exactly one complete level, so popping that many nodes processes precisely that level and enqueues the next.

```python
while queue:
    level_size = len(queue)      # snapshot: the queue IS one level right now
    for _ in range(level_size):  # drain exactly this level
        ...
    depth += 1
```

Without the snapshot the loop bleeds across levels and the boundary is lost.

## The optimal approach

```python
def solve(tree):
    n = len(tree)
    if n == 0 or tree.get(0) is None:
        return 0
    queue = Deque()
    queue.push_back(0)
    depth = 0
    while not queue.empty():
        level_size = len(queue)      # one full level
        depth += 1
        for _ in range(level_size):
            node = queue.pop_front()
            for child in (2 * node + 1, 2 * node + 2):
                if child < n and tree.get(child) is not None:
                    queue.push_back(child)
    return depth
```

**Complexity:** O(n) time — every node enters and leaves the queue once. O(w) space where `w` is the widest level; for a balanced tree that's O(n/2) = O(n).

## Choosing between them

| Use DFS when | Use BFS when |
|---|---|
| The answer composes from subtree answers | You need level-by-level grouping |
| You're validating a path or a range (BST checks) | You want the *shortest* path in an unweighted graph |
| Memory is bounded by tree **height** | Memory is bounded by tree **width** |

For a **skewed** tree, DFS recursion is O(n) deep and can blow the stack while BFS holds one node per level. For a **balanced, bushy** tree the reverse holds: DFS is O(log n) deep, BFS holds ~n/2 nodes at the bottom. Neither dominates.

## Where else this pattern shows up

- **Level Order Traversal / Right Side View / Zigzag** — all the level-size snapshot.
- **Validate BST** — DFS carrying a `(min, max)` range down; the classic trap is checking only parent-vs-child instead of the whole ancestral range.
- **Lowest Common Ancestor** — DFS returning "found" signals up.
- **Diameter of a Binary Tree** — DFS returning height while updating a running best; see [`dp-tree`](../dp-tree/PATTERN.md).
- **Serialize / Deserialize** — either order works, provided nulls are recorded.

## Trade-offs / when NOT to use this

Recursive DFS is the clearer code but risks **stack overflow** on deep trees; an explicit stack is uglier and safe. In-order traversal is special-cased to BSTs — it emits sorted order, which is often the whole trick.

If the structure has cycles it isn't a tree, and unguarded traversal loops forever: you need a visited set, which is [`graph-bfs-dfs`](../graph-bfs-dfs/PATTERN.md).
