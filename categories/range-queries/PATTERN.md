# Pattern: Range Queries (Fenwick / Segment Trees)

## Problem

**Range sum with updates.** Support `sum(l, r)` over an array *and* point updates, both efficiently.

## The naive approach

Two obvious options, each fast at one operation and hopeless at the other:

| Approach | Query | Update |
|---|---|---|
| Loop over the range | O(n) | O(1) |
| Prefix-sum array | O(1) | **O(n)** — every later prefix shifts |

Prefix sums are the right instinct for a *static* array. The moment values change, rebuilding makes them useless. The tension between these two is the problem.

## The key insight

**Store partial aggregates over blocks, so both operations touch only O(log n) of them.**

A **Fenwick tree** (binary indexed tree) does this with a beautiful trick: index `i` is responsible for a block whose length is `i & (-i)` — the lowest set bit of `i`. That single rule makes both operations walks over the binary representation of the index:

- **Prefix sum to `i`** — repeatedly add `tree[i]` and strip the lowest set bit (`i -= i & (-i)`). Each step jumps to the block covering the remaining prefix. At most `log n` set bits, so at most `log n` steps.
- **Update index `i`** — repeatedly add the delta and *advance* to the next block that covers `i` (`i += i & (-i)`). Also at most `log n` steps.

Range sum is then `prefix(r) - prefix(l-1)`, which is why this needs the aggregate to be **invertible**.

```
i    binary   covers
1    0001     [1..1]
2    0010     [1..2]
4    0100     [1..4]
6    0110     [5..6]
8    1000     [1..8]
```

The general principle is the one to carry: **when neither "recompute per query" nor "precompute everything" works, store hierarchical partial results.** A segment tree is the same idea made explicit — a binary tree where each node holds the aggregate of its range.

## The optimal approach

```python
def add(i, delta):          # point update
    i += 1                              # Fenwick is 1-indexed internally
    while i <= n:
        tree[i] += delta
        i += i & (-i)                   # next block covering i

def prefix(i):              # sum of [0..i]
    total = 0
    i += 1
    while i > 0:
        total += tree[i]
        i -= i & (-i)                   # strip lowest set bit
    return total

range_sum = prefix(r) - (prefix(l - 1) if l > 0 else 0)
```

**Complexity:** O(log n) per update and per query; O(n) space; O(n log n) to build naively (or O(n) with a smarter construction).

## Fenwick vs. segment tree

| | Fenwick | Segment tree |
|---|---|---|
| Code size | ~10 lines | ~50 lines |
| Memory | `n` | `4n` |
| Operations | Invertible only (sum, xor) | **Any** associative op (min, max, gcd) |
| Range updates | Needs a second tree | Natural with lazy propagation |

**Fenwick can't do range-min.** Its subtraction trick requires an inverse, and minimum has none — you can't "subtract" a prefix minimum. That's the deciding question: if the aggregate isn't invertible, you need a segment tree.

**Sparse table** is the third option: O(1) queries for idempotent operations like min/max, O(n log n) to build, but **no updates at all**. Perfect for static data.

## Where else this pattern shows up

- **Range Sum Query — Mutable** — the canonical Fenwick problem.
- **Count of Smaller Numbers After Self / Count Inversions** — sweep right-to-left, using a Fenwick over *values* to count how many smaller values were already seen.
- **Range Minimum Query** — segment tree, or sparse table if static.
- **Range Update, Range Query** — segment tree with lazy propagation, deferring updates until a query forces them down.
- **Skyline / interval stabbing** — sweep line plus a range structure.

## Trade-offs / when NOT to use this

If the array is **static**, a plain prefix-sum array gives O(1) queries and beats everything here — don't build a tree for data that never changes.

If updates are rare and queries are rare, O(n) per operation is genuinely fine; these structures earn their complexity only when both are frequent.

Fenwick's index arithmetic is famously opaque — `i & (-i)` conveys nothing to a reader, and the 1-indexing requirement causes off-by-one bugs that produce plausible wrong sums rather than crashes. Comment the intent, and test against a brute-force implementation on small inputs.

**This category is marked advanced** in the catalog: it's toughest-bar territory rather than standard interview material, and it's fine to defer until the core patterns are solid.
