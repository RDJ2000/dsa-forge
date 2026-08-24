# Pattern: DP — Bitmask

## Problem

**Assignment counting.** Given `n` people and `n` tasks with a compatibility matrix, how many ways can every person be assigned a distinct task they're able to do?

## The naive approach

Backtracking: try every permutation of tasks, skipping incompatible pairs.

**Complexity:** O(n!) in the worst case. For n = 12 that's 479 million — already impractical, and n = 15 is hopeless.

## The key insight

**A set of ≤ ~20 elements fits in a single integer, and that integer can be a DP state.**

Bit `k` of the mask means "task `k` is taken." So `mask = 0b1011` means tasks 0, 1 and 3 are assigned. There are only `2ⁿ` such masks — for n = 12 that's 4096, versus 479 million permutations.

The reason this beats backtracking is the collapse it performs: **many different orderings reach the same set.** Assigning task A then task B leaves the same state as B then A. Backtracking explores both; bitmask DP recognises them as one state and solves it once. Permutations become subsets — `n!` becomes `2ⁿ`.

The second trick removes a whole dimension. You might expect state `(person, mask)`, but **`popcount(mask)` already tells you how many people are placed** — so the person index is implied. Fewer dimensions, less memory, and one fewer thing to get wrong.

Standard bit operations worth having at your fingertips:

| Operation | Meaning |
|---|---|
| `mask & (1 << k)` | is element `k` in the set? |
| `mask \| (1 << k)` | add `k` |
| `mask & ~(1 << k)` | remove `k` |
| `bin(mask).count("1")` | size of the set (popcount) |
| `mask & (-mask)` | lowest set bit |
| `mask == (1 << n) - 1` | the full set |

## The optimal approach

```python
def solve(compatible, n):
    size = 1 << n
    ways = Array()
    ways.append(1)                       # empty set: one way to assign nobody
    for _ in range(size - 1):
        ways.append(0)

    for mask in range(size):
        count = ways.get(mask)
        if count == 0:
            continue                     # unreachable state, skip
        person = bin(mask).count("1")    # ← the person index is implied
        if person == n:
            continue
        for task in range(n):
            bit = 1 << task
            if mask & bit:
                continue                 # already assigned
            if compatible.get(person * n + task) == 1:
                ways.set(mask | bit, ways.get(mask | bit) + count)
    return ways.get(size - 1)            # the full set
```

Iterating `mask` in increasing order is safe because `mask | bit > mask` — every state is final before it's read.

**Complexity:** O(2ⁿ · n) time, O(2ⁿ) space. Still exponential — but 2ⁿ·n at n=12 is ~49,000 operations against 479 million. The measured curve here is genuinely O(2ⁿ), which is why the scaling sizes stop at 12.

## Where else this pattern shows up

- **Travelling Salesman** — state `(mask of visited cities, current city)`; the canonical bitmask DP at O(2ⁿ · n²).
- **Partition to K Equal Sum Subsets** — mask of used elements plus the running bucket total.
- **Shortest Path Visiting All Nodes** — BFS where the state is `(node, mask)`.
- **Beautiful Arrangement / Number of Ways to Wear Different Hats** — direct assignment counting.
- **Subset enumeration** — `sub = (sub - 1) & mask` walks every submask of `mask` in O(3ⁿ) total across all masks.

## Trade-offs / when NOT to use this

**`n ≤ 20` or it doesn't work.** 2²⁰ ≈ 1M is fine; 2³⁰ ≈ 1B is not. If `n` is larger, this is the wrong technique — no amount of tuning fixes an exponential state space.

Seeing `n ≤ 20` in the constraints is itself the tell. Most problems don't bound `n` that tightly; when they do, it is very often an invitation to enumerate subsets.

Readability is a genuine cost. Bit manipulation is dense and error-prone — an off-by-one in a shift produces silently wrong answers. Comment what the mask *means* in domain terms, not just what the operation does.

If the state doesn't naturally decompose into "which subset have I used", forcing a mask onto it gains nothing. And when you need the enumeration itself rather than a count or an optimum, [`backtracking`](../backtracking/PATTERN.md) with good pruning is clearer and often fast enough.
