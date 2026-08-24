# Pattern: Fast & Slow Pointers (Floyd's Cycle Detection)

## Problem

**Find the Duplicate Number.** An array holds `n + 1` integers, each in the range `1..n`. By the pigeonhole principle at least one value repeats. Find it **without modifying the array** and using only O(1) extra space.

## The naive approach

Compare every pair — O(n²). Or use a hash set of seen values — O(n) time but **O(n) space**. Or sort and look for neighbours — O(n log n), and it modifies the array.

Each violates one of the two constraints. The constraints are the puzzle.

## The key insight

The array *is* a linked list, and you're being asked to find where it loops.

Read index `i` as a node whose `next` pointer is `nums[i]`. Since every value lies in `1..n`, following pointers from index `0` never walks off the array — so the walk must eventually revisit a node, forming a cycle. And because two different indices hold the same value, they both point at the same node: **that node is the cycle's entrance, and its value is the duplicate.**

Now the problem is "find the start of a cycle in a linked list," which Floyd's algorithm solves in O(1) space:

- **Phase 1** — move `slow` one step and `fast` two steps until they meet. They must, because once both are inside the cycle the gap closes by exactly one each step.
- **Phase 2** — the meeting point isn't the entrance, but there's a clean fact: the distance from the *list head* to the entrance equals the distance from the *meeting point* to the entrance (going around). So reset one pointer to the head, advance both one step at a time, and they meet exactly at the entrance.

Phase 2 is the part worth actually deriving once rather than memorising — do it in your journal and it stops feeling like magic.

## The optimal approach

```python
def solve(nums):
    slow = nums.get(0)
    fast = nums.get(nums.get(0))
    while slow != fast:                 # phase 1: guaranteed to meet
        slow = nums.get(slow)
        fast = nums.get(nums.get(fast))

    finder = 0
    while finder != slow:               # phase 2: equal speed from the head
        finder = nums.get(finder)
        slow = nums.get(slow)
    return finder                       # the cycle entrance = the duplicate
```

**Complexity:** O(n) time — both phases are linear in the list length. O(1) space — four integers, and the array is never written to.

## Where else this pattern shows up

- **Linked List Cycle / Cycle II** — the original form; the array framing here is a disguise over the same algorithm.
- **Middle of the Linked List** — when `fast` reaches the end, `slow` is at the midpoint. One pass, no length count.
- **Palindrome Linked List** — find the middle with fast/slow, reverse the second half, compare.
- **Happy Number** — the "list" is `n → digitSquareSum(n)`; a cycle means it never reaches 1.

## Trade-offs / when NOT to use this

The array framing needs values to be **valid indices** — the `1..n` bound isn't decoration, it's what guarantees the walk stays in bounds and a cycle exists. Values outside that range break the construction immediately.

Floyd's also tells you *that* there's a cycle and *where* it starts, but it's genuinely hard to read: nothing about the code explains why phase 2 lands on the entrance. If you only need to *detect* a duplicate and O(n) space is acceptable, a hash set is far more obvious and just as fast — reach for this only when the space constraint forces you to.
