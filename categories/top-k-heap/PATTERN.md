# Pattern: Top-K / Heap

## Problem

**Kth Largest Element in an Array.** Given an unsorted array and an integer `k`, return the k-th largest element.

## The naive approach

Sort descending and take index `k-1`.

**Complexity:** O(n log n) time, and it does far more work than asked. Sorting establishes the full ordering of all n elements when you only ever needed to know about `k` of them. If `k` is 5 and `n` is a million, you've ordered 999,995 elements you'll never look at.

## The key insight

Keep a **min-heap capped at size k** holding the best `k` seen so far.

The trick is what the root means. In a min-heap, the root is the *smallest* element — so in a heap of the top `k`, the root is the **weakest survivor**. That gives you an instant admission test:

- Heap not yet full → push.
- New value ≤ root → it can't be in the top `k`. **Reject without storing it.**
- New value > root → it displaces the weakest: pop the root, push the newcomer.

When the pass ends, the heap holds exactly the top `k`, and its root — the weakest of them — is the k-th largest.

Two things follow, and both are the point:

1. **Time** — each push/pop costs O(log k), not O(log n), because the heap never exceeds `k`. Total O(n log k). When `k` is small and fixed, `log k` is a constant and this is effectively **O(n)** — which is what the growth curve here actually measures.
2. **Space** — O(k) instead of O(n). With a fixed `k`, that's O(1).

Capping the structure is the whole lesson. Compare against the naive version in this folder: it heaps all n elements, and its curve bends to O(n log n).

## The optimal approach

```python
def solve(nums, k):
    top = Heap()                       # min-heap of the best k so far
    for i in range(len(nums)):
        value = nums.get(i)
        if len(top) < k:
            top.push(value)
        elif value > top.peek():       # beats the weakest survivor
            top.pop()
            top.push(value)
        # else: too small to ever matter — never stored
    return top.peek()                  # weakest of the top k = k-th largest
```

**Complexity:** O(n log k) time, O(k) space.

## Where else this pattern shows up

- **Top K Frequent Elements** — count with a hash map, then run this same capped heap over the counts.
- **K Closest Points to Origin** — identical, with distance as the key.
- **Find Median from Data Stream** — the *two heaps* variant: a max-heap of the lower half and a min-heap of the upper half, kept balanced so the median sits at the roots.
- **Merge K Sorted Lists** — a heap of the k list heads; pop the smallest, push its successor.
- **Task Scheduler / meeting rooms** — a heap tracks which resource frees up next.

## Trade-offs / when NOT to use this

If `k` approaches `n`, `log k` approaches `log n` and the advantage evaporates — just sort, it's simpler and cache-friendlier.

A heap gives you the extremes cheaply and **nothing else**: you cannot ask it for the median, a range, or the sorted order without dismantling it. If you need repeated order statistics, a balanced BST or an order-statistic tree is the right structure.

For a *one-shot* k-th largest with no streaming requirement, **Quickselect** averages O(n) and beats this — though it degrades to O(n²) on adversarial input and, unlike the heap, needs the whole array in memory at once. The heap's real edge is that it works on a **stream**: it never needs to see all of `n`.
