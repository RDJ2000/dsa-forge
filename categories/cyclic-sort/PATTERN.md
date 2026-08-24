# Pattern: Cyclic Sort

## Problem

**Missing Number.** An array holds `n` distinct numbers drawn from the range `0..n` — so exactly one number in that range is absent. Find it, using O(1) extra space.

## The naive approach

Put everything in a hash set, then test `0, 1, 2, …` until one is missing. Or sort the array and look for the gap.

**Complexity:** O(n) time but **O(n) space** for the set, or O(n log n) for the sort. Both work — but both ignore something the input is handing you for free.

## The key insight

The values *are* indices.

When your data is a permutation of `0..n-1` (or `1..n`), each value has a **natural home**: value `v` belongs at index `v`. So the array can sort itself in place by repeatedly picking up whatever is at the current index and swapping it to where it belongs. No comparisons, no extra structure — the value tells you its own destination.

Once every value sits at its own index, the answer falls out: the one index whose value doesn't match is the missing number.

The counter-intuitive part is the cost. There's a `while` loop containing a swap inside an outer walk, which *looks* quadratic. It isn't: **every swap places at least one value permanently at its correct index.** A value that's home never moves again. So across the entire run there are at most `n` swaps, and the pointer advances at most `n` times — O(n) total.

## The optimal approach

```python
def solve(nums):
    n = len(nums)
    i = 0
    while i < n:
        value = nums.get(i)
        # Values 0..n-1 have a home. The out-of-range value (n) has none —
        # leave it and move on, and the gap it occupies reveals the answer.
        if value < n and value != i:
            other = nums.get(value)
            nums.set(value, value)   # send `value` home
            nums.set(i, other)       # whatever lived there comes back here
        else:
            i += 1                   # home, or homeless — either way, advance
    for i in range(n):
        if nums.get(i) != i:
            return i                 # this index never got its value
    return n                         # everything matched: n itself is missing
```

Note `i` is **not** incremented after a swap — the value that just arrived at `i` hasn't been examined yet.

**Complexity:** O(n) time (amortized, per the argument above), O(1) extra space — the array is rearranged in place.

## Where else this pattern shows up

- **Find All Numbers Disappeared in an Array** — same sort, then collect *every* mismatched index instead of the first.
- **Find the Duplicate Number** — mismatches reveal duplicates just as readily as gaps.
- **First Missing Positive** — the hard variant: same idea, but ignore non-positives and values beyond `n`.
- **Set Mismatch** — find the duplicated and the missing value together in one pass.

## Trade-offs / when NOT to use this

The precondition is strict and rare: values must form a **bounded, near-permutation range tied to the indices**. Arbitrary integers, values much larger than `n`, or a range you don't know in advance all break it immediately — reach for [`hashing-patterns`](../hashing-patterns/PATTERN.md) instead.

It also **mutates the input**. If the caller still needs the original ordering, you'd have to copy first, which forfeits the O(1) space that was the entire reason to use this.
