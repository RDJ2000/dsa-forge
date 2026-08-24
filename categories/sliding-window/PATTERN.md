# Pattern: Sliding Window

## Problem

**Longest Substring Without Repeating Characters** — given a string `s`, find the length of the longest substring with no repeated characters.

## The naive approach

For every starting index `i`, walk forward from `i` re-checking a fresh set for duplicates until one is found. It's tempting because it's the literal translation of "substring" (all start/end pairs) into code.

**Complexity:** O(n²) time — for each of n starting points, the inner scan can walk up to n characters. O(n) space for the set.

## The key insight

The window's left edge never needs to move backward. Once a duplicate is found, the left edge only ever needs to jump *past* the previous occurrence of the repeated character — it never re-visits ground it already covered. That means each character enters the window exactly once and leaves it at most once, across the *entire* run, not per starting index.

## The optimal approach

```python
def length_of_longest_substring(s: str) -> int:
    last_seen = {}       # char -> most recent index
    left = 0              # left edge of current window
    best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            # duplicate is INSIDE the current window - jump left past it
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
```

- `last_seen[ch] >= left` is the guard that makes this correct: a duplicate *outside* the current window is irrelevant and must not move `left` backward.
- `left` only ever increases — that's what makes the amortized argument work.

**Complexity:** O(n) time — `right` advances n times total, and `left` also advances at most n times total across the whole run (never resets), so the total work across both pointers is bounded by 2n, not n². O(n) space for the hash map (bounded by alphabet size in practice).

This is the trap worth internalizing: reading the code cold, the `while`/conditional-left-advance *looks* like it could be O(n²) — nothing in the code itself proves the bound. The proof is the invariant (`left` never decreases, each index visited by `left` and `right` at most once each), not the shape of the loop.

## Where else this pattern shows up

- **Minimum Window Substring** — same two-pointer skeleton, but the window needs to *contain* a target multiset rather than avoid duplicates; shrink-while-valid instead of shrink-on-violation.
- **Longest Substring with At Most K Distinct Characters** — same shape, the violation condition is `len(window_counts) > k` instead of a duplicate.
- **Max Consecutive Ones III** (flip at most k zeros) — the "window" is over an array of 0/1, not characters, but the invariant (shrink left when the budget is exceeded) is identical.

## Trade-offs / when NOT to use this

Requires the notion of a contiguous window and a violation condition that's monotonic — once the window is invalid, shrinking `left` can only help, never hurt. If validity isn't monotonic in the window's endpoints (e.g. you need the window to satisfy some condition that can flip back and forth as you shrink it), sliding window doesn't apply and you likely need a different technique (e.g. prefix sums + hashing).
