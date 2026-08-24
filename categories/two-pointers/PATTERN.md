# Pattern: Two Pointers

## Problem

**Two Sum II — sorted input.** Given an array `nums` sorted in ascending order and a `target`, return the indices of the two numbers that add up to `target`. Exactly one answer exists.

## The naive approach

Try every pair: for each `i`, scan every `j > i` and check whether `nums[i] + nums[j] == target`. It's tempting because it's the literal reading of "two numbers that add up" — and it works on unsorted input too.

**Complexity:** O(n²) time, O(1) extra space. It never once uses the fact that the array is sorted.

## The key insight

Start with the widest possible pair — the smallest and largest elements — and let the sum tell you which end to move.

- If the sum is **too small**, the only way to grow it is to move `left` right. The current `left` can be discarded entirely: paired with the *largest* remaining number it was already too small, so it will be too small with every other number too.
- If the sum is **too large**, symmetrically, `right` must move left.

Each comparison eliminates an entire row or column of the pair matrix, not a single pair. That's what turns n² into n.

## The optimal approach

```python
def solve(nums, target):
    left = 0
    right = len(nums) - 1
    while left < right:
        total = nums.get(left) + nums.get(right)
        if total == target:
            return [left, right]
        if total < target:
            left += 1     # discard nums[left] — too small even with the largest
        else:
            right -= 1    # discard nums[right] — too big even with the smallest
    return [-1, -1]
```

**Complexity:** O(n) time — each iteration moves one pointer, and they only ever move toward each other, so there are at most n steps total. O(1) extra space — two integers, regardless of input size.

## Where else this pattern shows up

- **3Sum** — fix one element, then run this exact two-pointer scan on the rest. O(n²) overall instead of O(n³).
- **Container With Most Water** — same converging shape, but the move rule comes from "the shorter wall limits the area, so moving the taller one can't help."
- **Valid Palindrome** — pointers converge from both ends comparing characters.
- **Remove Duplicates from Sorted Array** — the *same-direction* variant: a slow write pointer and a fast read pointer.

## Trade-offs / when NOT to use this

The whole method rests on **sorted order**. On unsorted input you'd have to sort first, which costs O(n log n) — at which point a hash map solving it in O(n) time and O(n) space is strictly better. The trade is explicit: two pointers buys O(1) space but demands sorted input; hashing buys order-independence but spends O(n) space.

It also only finds *a* pair. If you need every pair summing to the target, or counts, the early `return` has to become bookkeeping and duplicate-skipping.
