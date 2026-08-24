# Pattern: DP — 1D

## Problem

**House Robber.** You cannot rob two adjacent houses. Given the amount in each, what's the maximum you can take?

## The naive approach

At each house, branch: rob it (and skip the next) or skip it. Recurse both ways and take the better.

```python
def best(i):
    if i >= n: return 0
    return max(nums[i] + best(i + 2), best(i + 1))
```

**Complexity:** O(2ⁿ). The naive version in this folder measures exactly that — compare its curve against the real solution's.

The waste is specific: `best(5)` gets recomputed by `best(3)` and by `best(4)`, and each of *those* is recomputed by their own callers. The recursion tree is exponential, but the number of **distinct** questions being asked is only `n`.

## The key insight

**Overlapping subproblems + a fixed-size dependency = DP.**

Once you notice the recursion asks the same `best(i)` many times, you can compute each `i` once. But the sharper observation is the second half: `best(i)` depends only on `best(i+1)` and `best(i+2)` — never on anything further away.

That bound means you don't need a table at all. Two rolling variables suffice, and the O(n) array collapses to O(1) space:

- `take` — best total for houses `0..i` **including** house `i`
- `skip` — best total for houses `0..i` **excluding** house `i`

The transitions fall straight out of the constraint. Robbing house `i` forbids house `i-1`, so it builds on the previous `skip`. Skipping house `i` leaves the previous house free either way, so it takes the better of the two.

Carrying **two** states rather than one running maximum is the part worth internalising. A single "best so far" loses the information needed to decide the next step — you'd know the best total but not whether the last house was used, which is exactly what the adjacency rule turns on.

## The optimal approach

```python
def solve(nums):
    take = 0    # best up to here, house i robbed
    skip = 0    # best up to here, house i skipped
    for i in range(len(nums)):
        value = nums.get(i)
        new_take = skip + value          # rob i ⇒ i-1 must have been skipped
        new_skip = max(take, skip)       # skip i ⇒ i-1 was free to do either
        take, skip = new_take, new_skip
    return max(take, skip)
```

**Complexity:** O(n) time, **O(1) space**. Against the naive O(2ⁿ), this is the single most dramatic contrast in the whole catalog.

## The recipe

1. **State** — what does the answer at position `i` depend on? Name it precisely.
2. **Transition** — write `f(i)` in terms of smaller `i`. This is the hard part; everything else is mechanical.
3. **Base case** — the smallest input, handled without recursion.
4. **Order** — bottom-up iteration, or top-down recursion plus memoisation.
5. **Compress** — if the transition reaches back only `k` steps, keep `k` variables instead of a table.

## Where else this pattern shows up

- **Climbing Stairs** — `f(i) = f(i-1) + f(i-2)`; the same two-variable compression (it's Fibonacci).
- **Longest Increasing Subsequence** — O(n²) DP naturally, or O(n log n) with a patience-sorting trick and binary search.
- **Maximum Subarray (Kadane's)** — `best_ending_here = max(x, best_ending_here + x)`; classic O(1) space.
- **Decode Ways / Word Break** — same linear scan, with the transition testing a small window backwards.
- **Coin Change** — the transition reaches back by each coin value, so compression doesn't apply; see [`dp-knapsack`](../dp-knapsack/PATTERN.md).

## Trade-offs / when NOT to use this

If the subproblems don't overlap, DP buys nothing over plain recursion — divide and conquer is the right frame instead.

If a locally optimal choice is provably safe, [`greedy`](../greedy/PATTERN.md) gets the same answer in O(1) space with far less code. DP is the fallback when you *can't* make that argument.

And space compression is only valid when the transition's reach is bounded and you no longer need the table. If the problem asks you to **reconstruct** the choices — which houses were robbed, not just the total — you must keep the full table to walk back through.
