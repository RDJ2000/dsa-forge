# Pattern: Linked List Patterns

## Problem

**Merge Two Sorted Lists.** Given two sorted sequences, splice them into one sorted sequence.

## The naive approach

Concatenate both and sort the result.

**Complexity:** O((n+m) log(n+m)). It works, and it throws away the single most useful fact about the input — that both halves are *already sorted*. Sorting rediscovers order that was handed to you.

## The key insight

At every moment, the smallest element not yet placed is one of exactly **two** candidates: the head of list A, or the head of list B. Nothing deeper in either list can beat its own head, because each list is sorted.

So you never search. You compare two values, commit the smaller, and advance only that list. Each element is examined once and placed once.

When one list runs dry, the other's remainder is already sorted and already larger than everything placed — so it can be appended wholesale without further comparison. That tail-copy is not a special case bolted on; it's the same invariant, just with one candidate instead of two.

## The optimal approach

```python
def solve(a, b):
    merged = Array()
    i = 0
    j = 0
    while i < len(a) and j < len(b):
        if a.get(i) <= b.get(j):     # <= keeps equal elements stable
            merged.append(a.get(i))
            i += 1
        else:
            merged.append(b.get(j))
            j += 1
    # exactly one of these runs; the survivor is already sorted
    while i < len(a):
        merged.append(a.get(i))
        i += 1
    while j < len(b):
        merged.append(b.get(j))
        j += 1
    return merged
```

**Complexity:** O(n + m) time — every element is appended exactly once. O(n + m) space for the output. On a real linked list you'd rewire `next` pointers instead and use O(1) extra space, since no new nodes are needed.

## Where else this pattern shows up

- **Merge Sort** — this merge *is* the algorithm's core; the recursion just decides what to merge.
- **Merge K Sorted Lists** — same idea with k candidates instead of 2, so a heap picks the minimum: see [`top-k-heap`](../top-k-heap/PATTERN.md).
- **Add Two Numbers** — walk both lists in lockstep carrying a digit, same dual-cursor shape.
- **Reverse a Linked List** (and reverse-in-k-groups) — the other half of this category: pointer rewiring where `prev`, `curr`, `next` advance together.
- **Copy List with Random Pointer** — build the copy while a hash map remembers original → clone.

## Trade-offs / when NOT to use this

This depends entirely on **both inputs being sorted**. If either isn't, the two-candidate invariant collapses and you're back to sorting.

The broader caution for this category: on real linked lists the appeal is O(1)-space pointer surgery, but that surgery is where bugs live. Losing a `next` before you've stored it, or forgetting to null-terminate the new tail, produces a list that looks right at the head and is corrupt or cyclic further down. Use a **dummy head node** to avoid special-casing the first insertion, and draw the pointers before writing the code — this is one of the few places where sketching genuinely beats thinking it through in your head.
