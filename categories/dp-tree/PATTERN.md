# Pattern: DP — Tree

## Problem

**House Robber III.** Houses form a binary tree. You cannot rob a node and its direct child on the same night. Maximise the take.

> The runnable version uses **level-order array layout**: node `i` has children at `2i+1` and `2i+2`, `null` marks absence — same tree, no pointer plumbing.

## The naive approach

Recurse: for each node, either rob it (skip children, recurse on grandchildren) or skip it (recurse on children), and take the better.

**Complexity:** exponential, because grandchildren get solved once via the "rob" branch and again via each child's "skip" branch. The same node is recomputed along different paths — the classic overlapping-subproblems signal.

## The key insight

**Tree DP is DP where the recurrence runs over children instead of indices**, and the evaluation order is post-order: a node can only be solved once all its children are final.

The move that makes this pattern click is what each node **returns**. Returning a single number — "the best obtainable in this subtree" — is not enough. The parent needs to know something the number hides: *was the root of that subtree used?* Because if it was, the parent can't rob itself.

So each node returns a **pair**:

- `rob` — best for this subtree **with** this node robbed
- `skip` — best for this subtree **without** it

and the transitions become mechanical:

```
rob(node)  = value + skip(left) + skip(right)          # robbing forbids both children
skip(node) = max(rob(left),  skip(left))
           + max(rob(right), skip(right))              # each child chooses freely
```

That asymmetry is the whole lesson. `rob` forces the children's hands; `skip` lets each child independently take its own better option. Carrying *both* values up is what collapses the exponential recursion to a single pass — it's exactly the same two-state idea as [`dp-1d`](../dp-1d/PATTERN.md), lifted onto a tree.

**Post-order without recursion:** in level-order layout a child's index is always greater than its parent's, so iterating indices **backwards** visits every child before its parent. That gives a post-order traversal with no call stack at all — handy when depth would be a problem.

## The optimal approach

```python
def solve(tree):
    n = len(tree)
    rob_at, skip_at = HashMap(), HashMap()

    for node in range(n - 1, -1, -1):        # backwards ⇒ children first
        if tree.get(node) is None:
            continue
        value = tree.get(node)
        left, right = 2 * node + 1, 2 * node + 2
        lr, ls = rob_at.get(left, 0) or 0,  skip_at.get(left, 0) or 0
        rr, rs = rob_at.get(right, 0) or 0, skip_at.get(right, 0) or 0

        rob_at.set(node, value + ls + rs)                 # children forced to skip
        skip_at.set(node, max(lr, ls) + max(rr, rs))      # children choose freely

    if n == 0 or tree.get(0) is None:
        return 0
    return max(rob_at.get(0, 0), skip_at.get(0, 0))
```

**Complexity:** O(n) time — each node solved once. O(n) space for the two tables (O(h) if written recursively).

## Where else this pattern shows up

- **Diameter of a Binary Tree** — return the height, update a global best with `left + right` at each node. Same trick: the returned value and the tracked answer are different quantities.
- **Binary Tree Maximum Path Sum** — return the best *downward* path, but consider the through-node path when updating the answer.
- **Longest Univalue Path / Count Good Nodes** — post-order accumulation.
- **Rerooting DP** — the advanced form: compute answers for every node as root in O(n) by combining a downward pass with an upward one.
- **Tree Distances / subtree sizes** — the same post-order shape.

## Trade-offs / when NOT to use this

Recursive tree DP is O(h) stack deep; a degenerate (linked-list-shaped) tree makes that O(n) and can overflow. The index-walk above sidesteps it, but only because of the array layout.

If the structure has cycles it isn't a tree, and post-order is undefined — you need [`graph-bfs-dfs`](../graph-bfs-dfs/PATTERN.md), or a DAG topological order as in [`dp-graphs`](../dp-graphs/PATTERN.md).

The array layout used here is convenient for teaching but wasteful for sparse trees: a tree of depth `d` reserves 2^d slots regardless of how few nodes exist. Real code should use nodes and pointers.
