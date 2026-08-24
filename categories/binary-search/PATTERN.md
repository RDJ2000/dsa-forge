# Pattern: Binary Search

## Problem

**Search in a Sorted Array.** Given a sorted array and a `target`, return its index, or `-1` if absent.

## The naive approach

Scan left to right until you find it.

**Complexity:** O(n). Correct, and it treats the array as an unordered bag — checking element 500 tells it nothing about elements 501 through 1000, even though sortedness makes that inference free.

## The key insight

**One comparison eliminates half the remaining candidates.**

Look at the middle element. If it's smaller than the target, then it and everything to its left are all smaller — the entire left half is disqualified in a single comparison. Symmetrically if it's larger. Each step halves the search space, so `n` candidates collapse to 1 in `log₂ n` steps. For a million elements, that's 20 comparisons.

The deeper framing — and the one that matters for hard interviews — is that binary search doesn't really require a *sorted array*. It requires a **monotonic predicate**: some yes/no question that is false, false, false, then true, true, true, with a single flip point. Sortedness is just the most common way to get that. Once you see it this way, you can binary-search over things that aren't arrays at all: over an *answer space*.

"What's the smallest ship capacity that lets me ship everything in D days?" is monotonic — if capacity `c` works, every larger capacity works too. So binary search the capacity, using a feasibility check as the predicate. That's the technique's real range.

## The optimal approach

```python
def solve(nums, target):
    low = 0
    high = len(nums) - 1
    while low <= high:                 # <= : a one-element range is still live
        mid = (low + high) // 2
        value = nums.get(mid)
        if value == target:
            return mid
        if value < target:
            low = mid + 1              # discard mid and everything left of it
        else:
            high = mid - 1             # discard mid and everything right of it
    return -1
```

Two details that cause most bugs: `low <= high` (not `<`), or a range of size one is skipped; and `mid ± 1` (not `mid`), or the range stops shrinking and the loop spins forever.

**Complexity:** O(log n) time, O(1) space. The measured curve here is visibly flat next to the naive scan's straight line.

## Where else this pattern shows up

- **First/Last Position of an Element** — the same loop, but instead of returning at a match you keep narrowing toward the boundary.
- **Search in Rotated Sorted Array** — one half is always still sorted; decide which, then apply the usual test.
- **Koko Eating Bananas / Ship Packages in D Days / Split Array Largest Sum** — binary search on the *answer*, with a feasibility function as the predicate. This is the high-value variant.
- **Median of Two Sorted Arrays** — binary search on the partition point.
- **`sqrt(x)`, and any monotonic numeric inversion.**

## Trade-offs / when NOT to use this

It needs **monotonicity**, and it needs **random access**. On a linked list, jumping to the middle is O(n), which destroys the entire benefit.

If the data changes often, keeping it sorted costs O(n) per insertion — a hash map (O(1) lookup) or a balanced tree (O(log n) with cheap inserts) will beat re-sorting.

And for a single lookup on unsorted data, sorting first to enable binary search is a losing trade: O(n log n) to set up so you can save on one O(n) scan. It only pays off when you'll search many times, or when the predicate — not the data — is what you're searching over.
